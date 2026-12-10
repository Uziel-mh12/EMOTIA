"""Servicios de dominio de EMOTIA.

Esta capa no sabe si los datos viven en SQLite o en Firestore: delega en
``app.storage`` y añade reglas del juego (XP, niveles, desbloqueos, logros),
el asistente Groq y una guía local que funciona sin clave de IA.
"""
from __future__ import annotations


from typing import Any

import httpx

from app import storage
from app.config import get_settings
from app.content import (
    ACHIEVEMENTS,
    ARCADE,
    EMOTIONS,
    MINIGAMES,
    MISSIONS,
    REGIONS,
    TOOLS,
    unlocked_regions,
)
from app.schemas import JournalInput

LINK_ACTIVITIES = {"asertividad", "empatia", "conflictos", "limites"}
SAFE_PREFIX = "Modo guía local (sin IA conectada). "


def backend() -> str:
    return storage.backend()


# ---------------------------------------------------------------------------
# Cuenta y sesión
# ---------------------------------------------------------------------------
def register_user(email: str, display_name: str, password: str) -> tuple[dict | None, str | None]:
    return storage.store().register_user(email, display_name, password)


def authenticate_user(email: str, password: str) -> dict | None:
    return storage.store().authenticate_user(email, password)


def get_user(user_id: Any) -> dict | None:
    return storage.store().get_user(user_id)


def request_password_reset(email: str) -> tuple[bool, str]:
    from app import firebase_client

    if not firebase_client.enabled():
        return False, "El restablecimiento de contraseña se activa al conectar Firebase Authentication."
    try:
        firebase_client.send_password_reset(email)
        return True, "Si el correo existe, recibirás un enlace para restablecer la contraseña."
    except firebase_client.FirebaseAuthError as exc:
        return False, exc.message


# ---------------------------------------------------------------------------
# Progreso
# ---------------------------------------------------------------------------
def _level(xp: int) -> int:
    return max(1, xp // 100 + 1)


def stats(user_id: Any) -> dict[str, Any]:
    raw = storage.store().stats(user_id)
    xp = int(raw.get("xp") or 0)
    raw["xp"] = xp
    raw["level"] = _level(xp)
    raw["xp_in_level"] = xp % 100
    raw["unlocked"] = unlocked_regions(xp)
    next_region = next((region for region in REGIONS if xp < region["xp_required"]), None)
    raw["next_region"] = next_region["name"] if next_region else None
    raw["next_region_id"] = next_region["id"] if next_region else None
    raw["xp_to_next"] = max(0, next_region["xp_required"] - xp) if next_region else 0
    raw["completed"] = list(raw.get("completed") or [])
    raw["collections"] = list(raw.get("collections") or [])
    raw["achievements"] = list(raw.get("achievements") or [])
    return raw


def _metric(metric: str, data: dict[str, Any]) -> int:
    completed = set(data["completed"])
    if metric == "activities":
        return data["activity_count"]
    if metric == "journal":
        return data["journal_count"]
    if metric == "xp":
        return data["xp"]
    if metric == "links":
        return 1 if completed & LINK_ACTIVITIES else 0
    if metric == "collection":
        return len(data["collections"])
    if metric == "days":
        return data["practice_days"]
    if metric == "regions":
        region_ids = set()
        for mission in MISSIONS:
            if mission["id"] in completed:
                region_ids.add(mission["region"])
        for game in MINIGAMES:
            if game["id"] in completed:
                region_ids.add(game["region"])
        return len(region_ids)
    return 0


def _evaluate_achievements(data: dict[str, Any]) -> list[str]:
    return [item["id"] for item in ACHIEVEMENTS if _metric(item["metric"], data) >= item["goal"]]


def _sync_achievements(user_id: Any, data: dict[str, Any]) -> tuple[dict[str, Any], list[dict]]:
    unlocked = _evaluate_achievements(data)
    already = set(data.get("achievements") or [])
    new_ids = [item_id for item_id in unlocked if item_id not in already]
    if new_ids:
        storage.store().set_achievements(user_id, unlocked)
        data["achievements"] = unlocked
    by_id = {item["id"]: item for item in ACHIEVEMENTS}
    return data, [by_id[item_id] for item_id in new_ids]


def complete_activity(
    user_id: Any, activity_id: str, activity_type: str, xp: int, score: int = 0
) -> tuple[dict[str, Any], bool, list[dict]]:
    """Registra una práctica. Devuelve (progreso, es_nueva, logros_nuevos)."""
    _, newly = storage.store().complete_activity(user_id, activity_id, activity_type, xp, score)
    data = stats(user_id)
    data, new_achievements = _sync_achievements(user_id, data)
    return data, newly, new_achievements


def achievements_for(user_id: Any) -> list[dict[str, Any]]:
    data = stats(user_id)
    results = []
    for item in ACHIEVEMENTS:
        value = min(_metric(item["metric"], data), item["goal"])
        results.append(
            {
                **item,
                "progress": value,
                "unlocked": item["id"] in data["achievements"] or value >= item["goal"],
            }
        )
    return results


def update_preferences(user_id: Any, avatar_theme: str, notifications_enabled: bool) -> None:
    storage.store().update_preferences(user_id, avatar_theme, notifications_enabled)


# ---------------------------------------------------------------------------
# Diario
# ---------------------------------------------------------------------------
def save_journal(user_id: Any, data: JournalInput) -> tuple[dict[str, Any], list[dict]]:
    storage.store().save_journal(user_id, data)
    progress = stats(user_id)
    _, new_achievements = _sync_achievements(user_id, progress)
    return progress, new_achievements


def list_journal(user_id: Any, limit: int = 30) -> list[dict[str, Any]]:
    return storage.store().list_journal(user_id, limit)


def delete_journal(user_id: Any, entry_id: str) -> bool:
    return storage.store().delete_journal(user_id, entry_id)


# ---------------------------------------------------------------------------
# Historial y datos
# ---------------------------------------------------------------------------
def activity_history(user_id: Any, limit: int = 60) -> list[dict[str, Any]]:
    return storage.store().activity_history(user_id, limit)


def export_user_data(user_id: Any) -> dict[str, Any]:
    return storage.store().export_user_data(user_id)


def delete_user(user_id: Any) -> None:
    storage.store().delete_user(user_id)


# ---------------------------------------------------------------------------
# Asistente
# ---------------------------------------------------------------------------
class GroqService:
    system_prompt = (
        "Eres el asistente educativo de EMOTIA conectado mediante Groq. Ayudas a comprender emociones y "
        "practicar habilidades socioemocionales. No eres terapeuta, no diagnosticas, no sustituyes ayuda "
        "profesional y no das instrucciones peligrosas. Si aparece riesgo inmediato, autolesión, violencia "
        "o abuso, valida sin alarmar, recomienda contactar servicios de emergencia o una persona adulta de "
        "confianza y pregunta si la persona está a salvo. No inventes fuentes. No uses ni solicites el diario "
        "privado salvo que la persona pegue voluntariamente un fragmento. Mantén tus respuestas breves, "
        "claras y centradas en educación emocional."
    )
    sensitive_terms = (
        "suicid",
        "autoles",
        "hacerme daño",
        "matarme",
        "violencia",
        "abuso",
        "no quiero vivir",
    )

    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def api_key(self) -> str:
        return self.settings.groq_api_key or self.settings.grok_api_key

    @property
    def api_url(self) -> str:
        return self.settings.groq_api_url or self.settings.grok_api_url or "https://api.groq.com/openai/v1"

    @property
    def model(self) -> str:
        return self.settings.groq_model or self.settings.grok_model or "llama-3.3-70b-versatile"

    @property
    def daily_limit(self) -> int:
        return self.settings.groq_daily_limit or self.settings.grok_daily_limit

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def mode(self) -> str:
        return "groq" if self.is_configured() else "local"

    def safety_notice(self, message: str) -> str | None:
        lowered = message.lower()
        if any(term in lowered for term in self.sensitive_terms):
            return (
                "Siento que estés atravesando algo tan intenso. EMOTIA no puede atender una emergencia. "
                "Si hay peligro inmediato, llama a emergencias de tu localidad; si puedes, acércate ahora "
                "a una persona adulta de confianza y dile claramente que necesitas compañía. ¿Estás a salvo "
                "en este momento?"
            )
        return None

    async def reply(self, user_id: Any, message: str) -> str:
        store = storage.store()
        notice = self.safety_notice(message)
        store.add_chat_message(user_id, "user", message)
        if notice:
            store.add_chat_message(user_id, "assistant", notice)
            return notice
        if not self.is_configured():
            answer = LocalGuide().reply(message)
            store.add_chat_message(user_id, "assistant", answer)
            return answer
        if store.count_chat_today(user_id) > self.daily_limit:
            answer = (
                "Has alcanzado el límite diario de conversaciones con IA. Puedes seguir usando la guía local, "
                "la biblioteca y las herramientas prácticas."
            )
            store.add_chat_message(user_id, "assistant", answer)
            return answer
        history = store.list_chat(user_id, limit=8)
        messages = [{"role": "system", "content": self.system_prompt}]
        messages += [{"role": item["role"], "content": item["content"]} for item in history[:-1]]
        messages.append({"role": "user", "content": message})
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                response = await client.post(
                    f"{self.api_url.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                    json={"model": self.model, "messages": messages, "temperature": 0.4, "max_tokens": 500},
                )
                response.raise_for_status()
                payload = response.json()
                answer = payload["choices"][0]["message"]["content"].strip()
                if len(answer) > 3000:
                    answer = answer[:3000] + "…"
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
            answer = (
                "No pude conectar con Groq en este momento. Mientras tanto, puedo orientarte con la guía local "
                "o puedes usar la biblioteca y las herramientas prácticas, que funcionan sin IA."
            )
        store.add_chat_message(user_id, "assistant", answer)
        return answer

    def history(self, user_id: Any, limit: int = 40) -> list[dict[str, Any]]:
        return storage.store().list_chat(user_id, limit)

    def clear_conversation(self, user_id: Any) -> None:
        storage.store().clear_chat(user_id)


class LocalGuide:
    """Respuestas educativas sin IA: usa la biblioteca de emociones y herramientas."""

    def reply(self, message: str) -> str:
        text = message.lower()
        emotion = next((item for item in EMOTIONS if item["name"].lower() in text), None)
        tool = next((item for item in TOOLS if item["title"].lower() in text), None)
        if emotion:
            body = (
                f"Puede que haya algo de {emotion['name'].lower()}. {emotion['definition']} "
                f"Señales frecuentes: {emotion['signals'].lower()} "
                f"Una pregunta para orientarte: {emotion['exercise']} "
                f"Herramienta sugerida: {emotion['tool']}."
            )
        elif tool:
            body = (
                f"«{tool['title']}» es una buena opción: {tool['summary']} "
                f"Puedes abrirla en Herramientas y seguirla paso a paso ({tool['time']})."
            )
        else:
            body = (
                "Gracias por contarlo. Para empezar, separa el hecho de la historia: ¿qué ocurrió exactamente "
                "y qué concluyó tu mente? Después nombra la emoción y su intensidad. "
                "Si quieres una práctica inmediata, prueba «Pausa consciente» (60 segundos) o «Hecho, emoción, "
                "historia» (3 minutos)."
            )
        return SAFE_PREFIX + body


# Alias para no romper instalaciones, pruebas o integraciones anteriores.
GrokService = GroqService
