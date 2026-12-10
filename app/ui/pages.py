"""Páginas de EMOTIA."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from typing import Any

from nicegui import app, ui
from pydantic import ValidationError

from app import firebase_client, services
from app.config import get_settings
from app.content import (
    ARCADE,
    ACHIEVEMENTS,
    COLLECTIBLES,
    DAILY_TIPS,
    EMOTIONS,
    MINIGAMES,
    MISSIONS,
    REGIONS,
    THEMES,
    TOOLS,
    activity_title,
    game_by_id,
    mission_by_id,
    region_by_id,
    tool_by_id,
)
from app.schemas import ChatInput, JournalInput, LoginInput, RegisterInput
from app.ui import theme
from app.ui.games import arcade_dialog, open_game
from app.ui.theme import (
    go,
    progress_bar,
    region_card,
    require_user,
    ring,
    section_heading,
    shell,
    stat_card,
)
from app.ui.tools import open_tool

GROQ = services.GroqService()


def _fmt_date(value: str | None, with_time: bool = False) -> str:
    if not value:
        return "Ahora"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return value[:16]
    return parsed.strftime("%d/%m/%Y · %H:%M" if with_time else "%d/%m/%Y")


def _week_labels() -> list[str]:
    labels = ["L", "M", "X", "J", "V", "S", "D"]
    today = date.today()
    return [labels[(today - timedelta(days=6 - i)).weekday()] for i in range(7)]


# ---------------------------------------------------------------------------
# Portada
# ---------------------------------------------------------------------------
def render_landing() -> None:
    with ui.element("div").classes("hero reveal"):
        ui.html('<div class="hero-orbit"></div><div class="hero-glow"></div>')
        with ui.element("div").classes("hero-copy"):
            ui.label("UN ATLAS JUGABLE PARA LO QUE SIENTES").classes("eyebrow")
            ui.label("Ponle nombre a lo que pasa. Elige qué hacer después.").classes("text-white").style(
                "font-family:Manrope;font-size:clamp(30px,4.4vw,54px);font-weight:800;line-height:1.03;margin:14px 0 16px"
            )
            ui.label(
                "EMOTIA convierte la educación socioemocional en una aventura amable: seis regiones, ocho minijuegos "
                "con mecánicas reales y herramientas que puedes usar hoy."
            ).classes("muted").style("font-size:15px;color:#c3cdea")
            with ui.row().classes("gap-3 mt-5"):
                ui.button("Comenzar el viaje", on_click=lambda: go("/registro"), icon="north_east").classes("btn-primary")
                ui.button("Ver el mapa", on_click=lambda: go("/mapa"), icon="map").classes("btn-ghost")
            with ui.element("div").classes("hero-stats"):
                for value, label in [("6", "regiones"), ("8", "minijuegos"), ("100%", "sin IA obligatoria")]:
                    with ui.element("div").classes("hero-stat"):
                        ui.label(value).classes("text-white")
                        ui.label(label)

    section_heading("Una experiencia para practicar", "No tienes que sentirte de una forma específica para empezar.")
    with ui.element("div").classes("grid grid-3"):
        for title, copy, path, color in [
            ("Explora tu clima", "Distingue emociones, señales, pensamientos y necesidades con la biblioteca emocional.", "/biblioteca", "#71e5d0"),
            ("Practica en pequeño", "Ocho minijuegos con reglas reales: identificación, empatía, límites, conflictos y regulación.", "/minijuegos", "#a78bfa"),
            ("Guarda lo que descubres", "Tu diario es privado, se guarda en tu cuenta y no se comparte automáticamente con la IA.", "/diario", "#f6b86a"),
        ]:
            with ui.card().classes("card reveal"):
                ui.html(f'<div style="width:10px;height:10px;border-radius:50%;background:{color};box-shadow:0 0 18px {color}"></div>')
                ui.label(title).classes("text-h6 mt-4")
                ui.label(copy).classes("muted mt-2")
                ui.link("Explorar", target=path).classes("pill mt-4")

    section_heading("Seis regiones, una brújula", "Cada región trabaja una habilidad y te deja algo aplicable fuera de la pantalla.", "Abrir mapa", "/mapa")
    with ui.element("div").classes("grid grid-3"):
        for region in REGIONS[:3]:
            region_card(region, None)

    section_heading("Pensado para cuidarte", "Sin rachas obligatorias, sin castigos y sin diagnósticos.")
    with ui.element("div").classes("grid grid-3"):
        for title, copy in [
            ("Progreso sin presión", "Las misiones son opcionales y las pausas no rompen nada."),
            ("Privacidad primero", "El diario solo lo ves tú; el asistente no lo lee automáticamente."),
            ("Ayuda humana", "Si hay riesgo, EMOTIA orienta hacia servicios de emergencia y personas de confianza."),
        ]:
            with ui.card().classes("card flat"):
                ui.label(title).classes("text-h6")
                ui.label(copy).classes("muted mt-2")


def render_intro() -> None:
    with ui.card().classes("card form-card"):
        ui.label("ANTES DE ENTRAR").classes("eyebrow")
        ui.label("Aquí no se gana por sentir “bien”.").classes("text-h4 mt-2")
        ui.label(
            "Las emociones no son exámenes. EMOTIA te ayuda a observarlas, entender qué podrían señalar y ensayar "
            "respuestas cuidadosas. Puedes avanzar a tu ritmo; no castigamos la pausa ni las emociones difíciles."
        ).classes("muted mt-3")
        with ui.element("div").classes("quote mt-5"):
            ui.label("Una emoción es información. Tú decides cómo responder con apoyo, tiempo y contexto.")
        with ui.row().classes("gap-2 mt-6"):
            ui.button("Crear mi cuenta", on_click=lambda: go("/registro")).classes("btn-primary")
            ui.button("Ya tengo cuenta", on_click=lambda: go("/acceso")).classes("btn-ghost")


# ---------------------------------------------------------------------------
# Cuenta
# ---------------------------------------------------------------------------
def render_auth(register: bool) -> None:
    if theme.signed_in():
        go("/inicio")
        return
    firebase = services.backend() == "firebase"
    with ui.card().classes("card form-card"):
        ui.label("REGISTRO" if register else "ACCESO").classes("eyebrow")
        ui.label("Crea tu brújula emocional" if register else "Continúa tu viaje").classes("text-h4 mt-2")
        ui.label(
            "Tu cuenta se guarda en Firebase Authentication." if firebase else "Tu cuenta se guarda en este servidor local."
        ).classes("muted mt-2")
        name = ui.input(label="Nombre para mostrar").props("outlined").classes("w-full mt-4") if register else None
        email = ui.input(label="Correo electrónico").props("type=email outlined").classes("w-full mt-4")
        password = ui.input(label="Contraseña").props("type=password outlined").classes("w-full mt-2")
        if register:
            ui.label("Mínimo 8 caracteres. La contraseña la gestiona Firebase." if firebase else "Mínimo 8 caracteres.").classes("field-hint")
        feedback = ui.label("").classes("text-negative mt-3")

        def submit() -> None:
            feedback.text = ""
            try:
                if register:
                    payload = RegisterInput(
                        email=email.value or "",
                        display_name=(name.value if name else "") or "",
                        password=password.value or "",
                    )
                    user, error = services.register_user(payload.email, payload.display_name, payload.password)
                else:
                    payload = LoginInput(email=email.value or "", password=password.value or "")
                    user = services.authenticate_user(payload.email, payload.password)
                    error = None if user else "Correo o contraseña no válidos."
                if error or not user:
                    feedback.text = error or "No se pudo completar la acción."
                    return
                theme.sign_in_session(user)
                ui.notify(f"Hola, {user['display_name']}", type="positive")
                go("/inicio")
            except ValidationError as exc:
                feedback.text = exc.errors()[0].get("msg", "Revisa los campos.")

        ui.button("Crear cuenta" if register else "Entrar", on_click=submit, icon="arrow_forward").classes("btn-primary w-full mt-5")
        with ui.row().classes("items-center justify-between w-full mt-4"):
            ui.link("Ya tengo cuenta" if register else "Crear una cuenta", target="/acceso" if register else "/registro").classes("pill")
            if not register and firebase:
                ui.link("Olvidé mi contraseña", target="#").on("click", lambda: _reset_password(email.value or ""))
        ui.label(
            "EMOTIA no es terapia ni un servicio de emergencia. Si estás en peligro, contacta a los servicios de tu localidad."
        ).classes("footer-note")


def _reset_password(email: str) -> None:
    if not email:
        ui.notify("Escribe primero tu correo", type="info")
        return
    ok, message = services.request_password_reset(email)
    ui.notify(message, type="positive" if ok else "warning")


# ---------------------------------------------------------------------------
# Inicio
# ---------------------------------------------------------------------------
def render_home() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    mission = MISSIONS[date.today().timetuple().tm_yday % len(MISSIONS)]
    with ui.element("div").classes("hero"):
        with ui.element("div").classes("hero-copy"):
            ui.label(f"HOLA, {user['display_name'].upper()}").classes("eyebrow")
            ui.label("¿Qué quieres explorar hoy?").classes("text-white").style(
                "font-family:Manrope;font-size:clamp(28px,4vw,48px);font-weight:800;line-height:1.05;margin:12px 0"
            )
            ui.label(
                "Puedes comenzar por una misión, una herramienta o una emoción. No hay una ruta correcta: hay una siguiente acción posible."
            ).classes("muted")
            with ui.row().classes("gap-3 mt-5"):
                ui.button("Ir a misiones", on_click=lambda: go("/misiones"), icon="flag").classes("btn-primary")
                ui.button("Abrir una pausa", on_click=lambda: go("/herramientas"), icon="self_improvement").classes("btn-ghost")

    with ui.element("div").classes("grid grid-4 mt-5"):
        stat_card("Nivel", data["level"], f"{data['xp_in_level']}/100 XP")
        stat_card("XP reunida", data["xp"])
        stat_card("Prácticas", data["activity_count"])
        stat_card("Días con práctica", data["practice_days"])

    with ui.element("div").classes("grid grid-3 mt-5"):
        with ui.card().classes("card"):
            with ui.row().classes("items-center gap-4 w-full"):
                ring(data["xp_in_level"], str(data["level"]))
                with ui.column().classes("gap-0"):
                    ui.label("TU SIGUIENTE UMBRAL").classes("eyebrow")
                    if data["next_region"]:
                        ui.label(f"Faltan {data['xp_to_next']} XP").classes("text-h6 mt-1")
                        ui.label(f"para abrir {data['next_region']}").classes("muted mt-1")
                    else:
                        ui.label("Mapa completo").classes("text-h6 mt-1")
                        ui.label("Puedes repasar cualquier región.").classes("muted mt-1")
            progress_bar(data["xp_in_level"])
        with ui.card().classes("card"):
            ui.label("SUGERENCIA DE BRUMA").classes("eyebrow")
            ui.label(DAILY_TIPS[date.today().timetuple().tm_yday % len(DAILY_TIPS)]).classes("text-h6 mt-2")
            ui.label("La claridad suele empezar con una palabra y una señal corporal.").classes("muted mt-2")
            ui.button("Abrir biblioteca", on_click=lambda: go("/biblioteca"), icon="auto_stories").props("flat").classes("text-white mt-2")
        with ui.card().classes("card"):
            ui.label("MISIÓN DIARIA · OPCIONAL").classes("eyebrow")
            ui.label(mission["title"]).classes("text-h6 mt-2")
            ui.label(mission["description"]).classes("muted mt-2")
            done = f"daily-{date.today().isoformat()}-{mission['id']}" in data["completed"]
            ui.label("Practicada hoy" if done else f"+{max(15, mission['xp'] // 2)} XP").classes("tag teal mt-3" if done else "tag mt-3")
            ui.button(
                "Repasar" if done else "Practicar ahora",
                on_click=lambda: mission_dialog(mission, user["id"], f"daily-{date.today().isoformat()}-{mission['id']}", max(15, mission["xp"] // 2)),
                icon="today",
            ).props("flat").classes("text-white mt-3")

    section_heading("Tu mapa", "Las regiones se abren con práctica, no con obligación.", "Ver mapa completo", "/mapa")
    with ui.element("div").classes("grid grid-3"):
        for region in REGIONS[:3]:
            region_card(region, data, compact=True)


# ---------------------------------------------------------------------------
# Mapa y regiones
# ---------------------------------------------------------------------------
def _map_board(data: dict | None) -> None:
    with ui.element("div").classes("map-board"):
        points = " ".join(f"{r['map']['x']},{r['map']['y']}" for r in REGIONS)
        dots = "".join(
            f'<circle cx="{r["map"]["x"]}" cy="{r["map"]["y"]}" r=".55" fill="{r["color"]}" opacity=".55"/>'
            for r in REGIONS
        )
        ui.html(
            f'<svg class="map-lines" viewBox="0 0 100 100" preserveAspectRatio="none">'
            f'<polyline points="{points}" fill="none" stroke="rgba(113,229,208,.32)" stroke-width=".4" stroke-dasharray="1.6 1.4"/>'
            f'{dots}'
            f'</svg>'
        )
        for region in REGIONS:
            unlocked, done = theme.region_status(region, data)
            style = f"left:{region['map']['x']}%;top:{region['map']['y']}%;--node:{region['color']}"
            classes = "map-node" + ("" if unlocked else " locked") + (" done" if done else "")
            node = ui.element("button").classes(classes).style(style)
            with node:
                ui.html(f'<div class="orb">{region["icon"]}</div>')
                ui.label(region["name"]).classes("name")
                ui.label("Explorada" if done else "Disponible" if unlocked else f"{region['xp_required']} XP").classes("state")
            if unlocked:
                node.on("click", lambda r=region: go(f"/region/{r['id']}"))
            else:
                node.on("click", lambda r=region: ui.notify(f"{r['name']} se abre con {r['xp_required']} XP", type="info"))


def render_map() -> None:
    user = theme.current_user() if theme.signed_in() else None
    data = services.stats(user["id"]) if user else None
    if data:
        ui.label(
            f"Tienes {data['xp']} XP. Elige una región por lo que necesitas hoy, no por lo que deberías sentir."
        ).classes("muted mb-4")
    else:
        ui.label("Explora el mapa libremente. Inicia sesión para guardar tu progreso y desbloquear regiones.").classes("muted mb-4")
    _map_board(data)
    with ui.row().classes("gap-3 mt-4"):
        ui.label("◉ Disponible").classes("small")
        ui.label("✓ Explorada").classes("small")
        ui.label("◌ Bloqueada hasta alcanzar XP").classes("small")
    section_heading("Las seis regiones", "Cada una combina historia, misión, minijuego y una pieza de colección.")
    with ui.element("div").classes("grid grid-3"):
        for region in REGIONS:
            region_card(region, data)


def render_region_page(region_id: str) -> None:
    region = region_by_id(region_id)
    title = region["name"] if region else "Región desconocida"
    subtitle = region["eyebrow"] if region else "Esa región no existe."

    def view() -> None:
        if not region:
            ui.label("No encontramos esa región. Vuelve al mapa.").classes("muted")
            ui.button("Volver al mapa", on_click=lambda: go("/mapa")).classes("btn-primary mt-4")
            return
        user = theme.current_user() if theme.signed_in() else None
        data = services.stats(user["id"]) if user else None
        unlocked, done = theme.region_status(region, data)
        mission = mission_by_id(region["mission_id"])
        game = game_by_id(region["game_id"])
        collectible = next((c for c in COLLECTIBLES if c["id"] == region["collectible_id"]), None)
        with ui.element("div").classes("grid grid-3"):
            with ui.card().classes("card").style("grid-column: span 2"):
                ui.label("HISTORIA DE LA REGIÓN").classes("eyebrow")
                ui.label(region["story"]).classes("text-h6 mt-2").style("font-weight:700;line-height:1.4")
                for chapter in region["chapters"]:
                    ui.label(chapter["title"]).classes("eyebrow mt-5")
                    ui.label(chapter["text"]).classes("muted mt-2")
            with ui.card().classes("card"):
                ui.label(region["focus"].upper()).classes("eyebrow")
                ui.label(region["guide"]).classes("text-h5 mt-2")
                ui.label(region["character"]).classes("muted")
                ui.label("Recompensa").classes("stat-label mt-5")
                ui.label(region["reward"]).classes("tag gold mt-2")
                ui.label("Pieza de colección").classes("stat-label mt-5")
                ui.label(collectible["name"] if collectible else "—").classes("tag mt-2")
                if not unlocked:
                    ui.label(f"Se abre con {region['xp_required']} XP").classes("pill ghost mt-5")
                elif done:
                    ui.label("Región explorada").classes("tag teal mt-5")
        with ui.element("div").classes("grid grid-3 mt-5"):
            if mission:
                with ui.card().classes("card"):
                    ui.label("MISIÓN").classes("eyebrow")
                    ui.label(mission["title"]).classes("text-h6 mt-2")
                    ui.label(mission["description"]).classes("muted mt-2")
                    completed = bool(data and mission["id"] in data["completed"])
                    ui.label("Completada" if completed else f"+{mission['xp']} XP").classes("tag teal mt-3" if completed else "tag mt-3")
                    if user and unlocked:
                        ui.button(
                            "Repasar" if completed else "Comenzar práctica",
                            on_click=lambda: mission_dialog(mission, user["id"], mission["id"], mission["xp"]),
                            icon="flag",
                        ).classes("btn-primary mt-4")
                    elif not user:
                        ui.button("Inicia sesión para practicar", on_click=lambda: go("/acceso")).props("flat").classes("text-white mt-4")
            if game:
                with ui.card().classes("card"):
                    ui.label("MINIJUEGO").classes("eyebrow")
                    ui.label(game["title"]).classes("text-h6 mt-2")
                    ui.label(game["description"]).classes("muted mt-2")
                    best = data["best_scores"].get(game["id"], 0) if data else 0
                    ui.label(f"Mejor marca: {best}" if best else f"+{game['xp']} XP").classes("tag mt-3")
                    if user and unlocked:
                        ui.button("Jugar ahora", on_click=lambda: open_game(game, user["id"]), icon="sports_esports").classes("btn-primary mt-4")
            with ui.card().classes("card"):
                ui.label("HERRAMIENTAS").classes("eyebrow")
                for tool in TOOLS[:3]:
                    ui.button(tool["title"], on_click=lambda t=tool: open_tool(t, user["id"]) if user else go("/acceso"), icon="play_circle").props("flat").classes("text-white w-full").style("justify-content:flex-start")
                ui.link("Ver todas", target="/herramientas").classes("pill mt-3")

    shell("/mapa", title, subtitle, view)


def render_regions_list() -> None:
    user = theme.current_user() if theme.signed_in() else None
    data = services.stats(user["id"]) if user else None

    def view() -> None:
        with ui.element("div").classes("grid grid-2"):
            for region in REGIONS:
                region_card(region, data)

    shell("/mapa", "Regiones", "Historias y prácticas de cada territorio emocional.", view)


# ---------------------------------------------------------------------------
# Misiones
# ---------------------------------------------------------------------------
def mission_dialog(mission: dict, user_id: Any, activity_id: str, xp: int) -> None:
    dialog = ui.dialog()
    quiz = mission.get("quiz", [])
    state = {"index": 0, "correct": 0}
    with dialog, ui.card().classes("card game-dialog"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("MISIÓN · PRÁCTICA GUIADA").classes("eyebrow")
                ui.label(mission["title"]).classes("text-h5 mt-1")
            ui.label(f"+{xp} XP").classes("tag")
        with ui.element("div").classes("quote mt-3"):
            ui.label(mission["situation"])
        stage = ui.element("div").classes("game-stage w-full")

    def restart() -> None:
        state.update({"index": 0, "correct": 0})
        render()

    def render() -> None:
        stage.clear()
        if state["index"] < len(quiz):
            item = quiz[state["index"]]
            buttons: list[Any] = []
            refs: dict[str, Any] = {}

            def answer(choice: int) -> None:
                correct = choice == item["answer"]
                if correct:
                    state["correct"] += 1
                for idx, button in enumerate(buttons):
                    button.disable()
                    if idx == item["answer"]:
                        button.classes(add="correct")
                    elif idx == choice:
                        button.classes(add="wrong")
                refs["feedback"].clear()
                with refs["feedback"]:
                    with ui.element("div").classes(f"feedback {'ok' if correct else 'no'}"):
                        ui.label("Correcto. " if correct else "Revisemos: ").classes("font-bold")
                        ui.label(item["feedback"])
                    ui.button(
                        "Siguiente" if state["index"] + 1 < len(quiz) else "Ir a la práctica",
                        on_click=advance,
                        icon="arrow_forward",
                    ).classes("btn-primary mt-3")

            def advance() -> None:
                state["index"] += 1
                render()

            with stage:
                with ui.element("div").classes("game-hud"):
                    ui.html(f'<span>PREGUNTA {state["index"] + 1}/{len(quiz)}</span>')
                    ui.html(f'<span>HABILIDAD · {mission["skill"]}</span>')
                ui.label(item["question"]).classes("game-scene")
                with ui.element("div").classes("choice-list"):
                    for idx, option in enumerate(item["options"]):
                        buttons.append(ui.button(option, on_click=lambda i=idx: answer(i)).classes("choice-btn"))
                refs["feedback"] = ui.element("div").classes("w-full")
            return

        refs = {}
        with stage:
            ui.label("ACTIVIDAD PRÁCTICA").classes("eyebrow")
            ui.label(mission["practice"]).classes("game-scene")
            ui.label(mission["reflection"]).classes("quote mt-4")
            written = ui.textarea(label="Escribe aquí tu práctica (solo se ve en tu pantalla)").props(
                "outlined rows=3"
            ).classes("w-full mt-4")
            with ui.row().classes("items-center gap-4 mt-4 flex-wrap"):
                check = ui.checkbox("He realizado esta práctica (o la haré hoy)")
                btn = ui.button("Registrar aprendizaje", icon="check_circle").classes("btn-primary")
            btn.disable()

            def refresh() -> None:
                ready = bool(check.value) and len((written.value or "").strip()) >= 10
                btn.set_enabled(ready)

            check.on_value_change(lambda _: refresh())
            written.on_value_change(lambda _: refresh())

            def register() -> None:
                data, newly, achievements = services.complete_activity(user_id, activity_id, "mission", xp, score=state["correct"])
                theme.reward_feedback(newly, achievements, xp, mission["title"])
                dialog.close()
                ui.navigate.reload()

            btn.on("click", register)
            ui.button("Volver a las preguntas", on_click=restart, icon="replay").props("flat").classes("text-white mt-2")

    render()
    dialog.open()


def render_missions() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    daily = MISSIONS[date.today().timetuple().tm_yday % len(MISSIONS)]
    daily_id = f"daily-{date.today().isoformat()}-{daily['id']}"
    with ui.card().classes("card mb-5"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("MISIÓN DIARIA · OPCIONAL").classes("eyebrow")
                ui.label(daily["title"]).classes("text-h5 mt-2")
            ui.label("Practicada hoy" if daily_id in data["completed"] else f"+{max(15, daily['xp'] // 2)} XP").classes("tag teal" if daily_id in data["completed"] else "tag")
        ui.label("Una invitación para practicar hoy. No se pierde nada si la dejas para después.").classes("muted mt-2")
        ui.button(
            "Repasar" if daily_id in data["completed"] else "Practicar ahora",
            on_click=lambda: mission_dialog(daily, user["id"], daily_id, max(15, daily["xp"] // 2)),
            icon="today",
        ).classes("btn-primary mt-3")
    with ui.element("div").classes("grid grid-2"):
        for mission in MISSIONS:
            completed = mission["id"] in data["completed"]
            with ui.card().classes("card mission-card"):
                with ui.element("div").classes("mission-status"):
                    ui.label(mission["tag"]).classes("eyebrow")
                    ui.label("Completada" if completed else f"+{mission['xp']} XP").classes("tag teal" if completed else "tag")
                ui.label(mission["title"]).classes("text-h5 mt-1")
                ui.label(mission["description"]).classes("muted")
                with ui.expansion("Ver guía de aprendizaje", icon="school").classes("w-full mission-guide"):
                    for label, key in [
                        ("Objetivo", "objective"),
                        ("Situación", "situation"),
                        ("Interacción", "interaction"),
                        ("Retroalimentación", "feedback"),
                        ("Reflexión", "reflection"),
                        ("Actividad práctica", "practice"),
                    ]:
                        ui.label(label).classes("eyebrow mt-3")
                        ui.label(mission[key]).classes("muted")
                ui.button(
                    "Repasar" if completed else "Comenzar práctica",
                    on_click=lambda _, m=mission: mission_dialog(m, user["id"], m["id"], m["xp"]),
                    icon="play_arrow",
                ).classes("btn-primary mt-3")


# ---------------------------------------------------------------------------
# Minijuegos
# ---------------------------------------------------------------------------
def game_meta(game: dict) -> str:
    """Resumen honesto de lo que pide cada modo, sin prometer más de lo que hay."""
    mode = game.get("mode")
    if mode == "radar":
        return f"{len(game.get('rounds', []))} escenas · pistas y emoción"
    if mode == "match":
        return f"{len(game.get('pairs', []))} parejas · señal y necesidad"
    if mode == "steps":
        return f"{len(game.get('steps', []))} pasos · elige el orden seguro"
    if mode == "build":
        return f"{len(game.get('sentence', []))} piezas · hecho, impacto y petición"
    if mode == "breathe":
        return "3 ciclos · respiración y ancla"
    return "Práctica guiada"


def render_games() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    with ui.card().classes("card game-intro mb-5"):
        ui.label("OCHO MINIJUEGOS, OCHO MECÁNICAS").classes("eyebrow")
        ui.label("Cada juego tiene reglas propias y guarda tu mejor marca.").classes("text-h5 mt-2")
        ui.label(
            "Los juegos son práctica, no examen: puedes repetir, equivocarte y detenerte. La primera vez que completas uno "
            "ganas XP; las repeticiones cuentan como repaso en tu historial."
        ).classes("muted mt-2")
    palette = {"autoconocimiento": "#71e5d0", "calma": "#a78bfa", "vinculos": "#f6b86a", "valor": "#fb7185", "reflexion": "#60a5fa", "equilibrio": "#c084fc"}
    with ui.element("div").classes("grid grid-2"):
        for game in MINIGAMES:
            color = palette.get(game["region"], "#c084fc")
            best = data["best_scores"].get(game["id"], 0)
            done = game["id"] in data["completed"]
            with ui.card().classes("card game-card reveal"):
                with ui.element("div").classes("row-between"):
                    ui.label(game["region"].upper()).classes("eyebrow")
                    ui.label(game["icon"]).classes("game-icon").style(f"color:{color}")
                ui.label(game["title"]).classes("text-h5 mt-2")
                ui.label(game["description"]).classes("muted mt-2")
                meta = game_meta(game)
                with ui.element("div").classes("game-preview mt-4").style(f"--game-accent:{color}"):
                    ui.label(game["icon"]).classes("preview-symbol").style(f"color:{color}")
                    ui.label(meta).classes("preview-meta")
                with ui.element("div").classes("row-between mt-4"):
                    if done:
                        ui.label(f"Completado · mejor {best}").classes("tag teal")
                    else:
                        ui.label(f"+{game['xp']} XP").classes("tag")
                    ui.button("Jugar" if not done else "Repetir", on_click=lambda _, g=game: open_game(g, user["id"]), icon="sports_esports").classes("btn-primary")

    with ui.card().classes("card mt-5"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("EXPLORACIÓN LIBRE").classes("eyebrow")
                ui.label(ARCADE["title"]).classes("text-h5 mt-1")
                ui.label(ARCADE["description"]).classes("muted mt-2")
            ui.label("✦").classes("game-icon").style("color:#71e5d0")
        ui.button("Entrar al mapa arcade", on_click=lambda: arcade_dialog(user["id"]), icon="navigate_next").classes("btn-soft mt-4")


# ---------------------------------------------------------------------------
# Biblioteca
# ---------------------------------------------------------------------------
def render_library() -> None:
    search = ui.input(label="Busca una emoción, una señal o una necesidad").props("outlined clearable").classes("w-full mb-4")
    container = ui.element("div").classes("grid grid-2 w-full")

    def paint(term: str = "") -> None:
        term = (term or "").strip().lower()
        container.clear()
        results = [
            emotion
            for emotion in EMOTIONS
            if not term or term in " ".join(str(value) for value in emotion.values()).lower()
        ]
        with container:
            if not results:
                ui.label("No encontramos esa palabra. Prueba con «enojo», «soledad» o «gratitud».").classes("muted")
            for emotion in results:
                with ui.expansion(emotion["name"], caption=f"{emotion['kind']} · {emotion['definition']}").classes("card w-full"):
                    ui.label("Señales corporales").classes("eyebrow mt-2")
                    ui.label(emotion["signals"]).classes("muted")
                    ui.label("Posibles desencadenantes").classes("eyebrow mt-3")
                    ui.label(emotion["triggers"]).classes("muted")
                    ui.label("Necesidades relacionadas").classes("eyebrow mt-3")
                    ui.label(emotion["needs"]).classes("muted")
                    ui.label("Diferencia útil").classes("eyebrow mt-3")
                    ui.label(emotion["similar"]).classes("muted")
                    with ui.element("div").classes("quote mt-3"):
                        ui.label("Ejercicio: " + emotion["exercise"])
                    ui.label(f"Herramienta sugerida: {emotion['tool']}").classes("tag mt-3")

    search.on_value_change(lambda e: paint(e.value))
    paint()
    ui.label("El contenido educativo no diagnostica ni sustituye atención profesional.").classes("footer-note")


# ---------------------------------------------------------------------------
# Diario
# ---------------------------------------------------------------------------
def render_journal() -> None:
    user = require_user()
    if not user:
        return
    selected: set[str] = set()
    with ui.element("div").classes("grid grid-2"):
        with ui.card().classes("card"):
            ui.label("NUEVO REGISTRO").classes("eyebrow")
            ui.label("¿Qué está pasando dentro?").classes("text-h5 mt-2")
            ui.label("Elige una o varias emociones. No hay respuestas correctas.").classes("muted mt-1")
            chips: dict[str, Any] = {}
            with ui.element("div").classes("emotion-chips mt-4"):
                for emotion in EMOTIONS:
                    chips[emotion["name"]] = ui.button(emotion["name"], on_click=lambda n=emotion["name"]: toggle(n)).classes("chip")

            def toggle(name: str) -> None:
                if name in selected:
                    selected.discard(name)
                    chips[name].classes(remove="active")
                else:
                    selected.add(name)
                    chips[name].classes(add="active")

            intensity = ui.slider(min=1, max=10, value=5).classes("w-full mt-5")
            intensity_label = ui.label("Intensidad opcional: 5/10").classes("field-hint")
            intensity.on_value_change(lambda e: setattr(intensity_label, "text", f"Intensidad opcional: {e.value}/10"))
            situation = ui.textarea(label="Situación relacionada (opcional)").props("outlined autogrow").classes("w-full mt-3")
            reflection = ui.textarea(label="Reflexión voluntaria").props("outlined autogrow").classes("w-full mt-3")
            strategies = ui.select([tool["title"] for tool in TOOLS], label="Estrategia utilizada (opcional)").props("outlined").classes("w-full mt-3")
            feedback = ui.label("").classes("muted mt-3")

            def save() -> None:
                feedback.text = ""
                try:
                    payload = JournalInput(
                        emotions=sorted(selected),
                        intensity=intensity.value,
                        situation=situation.value or "",
                        reflection=reflection.value or "",
                        strategies=[strategies.value] if strategies.value else [],
                    )
                    data, achievements = services.save_journal(user["id"], payload)
                    for item in achievements:
                        ui.notify(f"Logro desbloqueado: {item['title']}", type="positive", icon="emoji_events")
                    ui.notify("Registro guardado en tu diario privado", type="positive")
                    ui.navigate.reload()
                except ValidationError:
                    feedback.text = "Elige al menos una emoción para guardar."

            with ui.row().classes("gap-2 mt-4"):
                ui.button("Guardar registro", on_click=save, icon="lock").classes("btn-primary")
                ui.button("Exportar mi diario", on_click=lambda: export_journal(user["id"]), icon="download").props("flat").classes("text-white")
            ui.label("Privacidad: este registro se guarda en tu cuenta y no se envía automáticamente al asistente.").classes("footer-note")
        with ui.column().classes("gap-4"):
            entries = services.list_journal(user["id"])
            with ui.element("div").classes("row-between"):
                ui.label("Últimos registros").classes("text-h5")
                ui.label(f"{len(entries)} recientes").classes("tag grey")
            if not entries:
                with ui.card().classes("card"):
                    ui.label("Todavía no hay registros. Puedes comenzar con una palabra, sin escribir una historia completa.").classes("muted")
            for entry in entries:
                with ui.card().classes("card journal-entry"):
                    with ui.element("div").classes("row-between"):
                        ui.label(_fmt_date(entry["created_at"], True)).classes("eyebrow")
                        ui.label(f"Intensidad {entry['intensity']}/10" if entry["intensity"] else "Sin intensidad").classes("tag grey")
                    ui.label(" · ".join(entry["emotions"])).classes("text-h6 mt-2")
                    if entry["situation"]:
                        ui.label(entry["situation"]).classes("muted mt-2")
                    if entry["reflection"]:
                        with ui.element("div").classes("quote mt-2"):
                            ui.label(entry["reflection"])
                    if entry["strategies"]:
                        ui.label("Estrategia: " + " · ".join(entry["strategies"])).classes("tag mt-2")
                    ui.button("Eliminar", on_click=lambda _, eid=entry["id"]: remove_entry(user["id"], eid), icon="delete").props("flat").classes("btn-danger mt-2")


def remove_entry(user_id: Any, entry_id: str) -> None:
    if services.delete_journal(user_id, entry_id):
        ui.notify("Registro eliminado", type="positive")
        ui.navigate.reload()


def export_journal(user_id: Any) -> None:
    entries = services.list_journal(user_id, limit=1000)
    ui.download(json.dumps(entries, ensure_ascii=False, indent=2).encode("utf-8"), "emotia-diario.json", "application/json")
    ui.notify("Exportación preparada", type="positive")


# ---------------------------------------------------------------------------
# Historial
# ---------------------------------------------------------------------------
def render_history() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    with ui.element("div").classes("grid grid-3"):
        stat_card("Prácticas completadas", data["activity_count"])
        stat_card("Registros privados", data["journal_count"])
        stat_card("XP acumulada", data["xp"])
    with ui.element("div").classes("grid grid-2 mt-5"):
        with ui.card().classes("card"):
            ui.label("ÚLTIMOS 7 DÍAS").classes("eyebrow")
            ui.label("Práctica, no una nota de bienestar").classes("muted mt-1")
            with ui.element("div").classes("bars"):
                for label, value in zip(_week_labels(), data["week"]):
                    with ui.element("div").classes("bar-col"):
                        ui.element("div").classes("bar" if value else "bar zero").style(f"height:{max(4, min(100, value * 22))}%")
                        ui.label(label).classes("bar-label")
        with ui.card().classes("card"):
            ui.label("DÍAS CON PRÁCTICA").classes("eyebrow")
            ui.label(str(data["practice_days"])).classes("stat")
            ui.label("Volver después de una pausa no reinicia nada: tu mapa sigue aquí.").classes("muted mt-2")
            progress_bar(min(100, data["practice_days"] * 10))
    with ui.card().classes("card mt-5"):
        with ui.element("div").classes("row-between"):
            ui.label("Historial de actividades").classes("text-h6")
            ui.label(f"{len(data['completed'])} actividades distintas").classes("tag grey")
        history = services.activity_history(user["id"])
        if not history:
            ui.label("Aún no hay actividad registrada. Empieza por una misión o un minijuego.").classes("muted mt-3")
        for item in history:
            with ui.element("div").classes("collectible"):
                ui.label(activity_title(item["activity_id"])).classes("muted").style("flex:1")
                ui.label(item["activity_type"]).classes("tag grey")
                ui.label(f"+{item['xp']} XP" if item["xp"] else "repaso").classes("small")
                ui.label(_fmt_date(item["created_at"], True)).classes("small")


# ---------------------------------------------------------------------------
# Asistente
# ---------------------------------------------------------------------------
def render_assistant() -> None:
    user = require_user()
    if not user:
        return
    mode = GROQ.mode()
    with ui.card().classes("card"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("Asistente EMOTIA").classes("text-h5")
                ui.label("Orientación educativa, no terapia ni diagnóstico.").classes("muted")
            ui.label("Groq conectado" if mode == "groq" else "Guía local · sin IA").classes("pill" if mode == "groq" else "pill ghost")
        chat = ui.element("div").classes("chat-box mt-5")

        def paint() -> None:
            chat.clear()
            messages = GROQ.history(user["id"])
            with chat:
                if not messages:
                    ui.label(
                        "Hola. Puedo ayudarte a explorar una emoción, practicar una conversación o elegir una herramienta. "
                        "Tu diario privado no se comparte automáticamente."
                    ).classes("chat-empty")
                for item in messages:
                    ui.label(item["content"]).classes("chat-bubble chat-user" if item["role"] == "user" else "chat-bubble chat-assistant")

        paint()
        with ui.row().classes("w-full items-end gap-2 mt-4"):
            message = ui.textarea(label="Escribe una pregunta o situación breve").props("outlined autogrow").classes("flex-grow")
            status = ui.label("").classes("small")

            async def send() -> None:
                try:
                    payload = ChatInput(message=message.value or "")
                except ValidationError:
                    status.text = "Escribe un mensaje breve para comenzar."
                    return
                message.value = ""
                status.text = "Pensando con cuidado…"
                answer = await GROQ.reply(user["id"], payload.message)
                status.text = ""
                paint()

            ui.button("Enviar", on_click=send, icon="send").classes("btn-primary")
            message.on("keydown.enter.prevent", send)
        with ui.row().classes("items-center justify-between w-full mt-3"):
            ui.label("La guía local usa la biblioteca EMOTIA y funciona sin conexión a IA." if mode == "local" else f"Límite diario: {GROQ.daily_limit} mensajes.").classes("small")
            ui.button("Borrar conversación", on_click=lambda: clear_chat(user["id"], paint), icon="delete_sweep").props("flat").classes("btn-danger")
        ui.label(
            "Si hay peligro inmediato, autolesión, violencia o abuso, busca ayuda humana y servicios de emergencia de tu localidad. "
            "EMOTIA no sustituye atención profesional."
        ).classes("footer-note")


def clear_chat(user_id: Any, repaint) -> None:
    GROQ.clear_conversation(user_id)
    repaint()
    ui.notify("Conversación eliminada", type="positive")


# ---------------------------------------------------------------------------
# Herramientas
# ---------------------------------------------------------------------------
def render_tools() -> None:
    user = theme.current_user() if theme.signed_in() else None
    data = services.stats(user["id"]) if user else None
    with ui.card().classes("card mb-5"):
        ui.label("SIN IA · SIN CONEXIÓN").classes("eyebrow")
        ui.label("Herramientas que funcionan ahora mismo").classes("text-h5 mt-2")
        ui.label("Elige una que encaje con este momento, no con una versión ideal de ti. Puedes cerrar cualquier práctica cuando quieras.").classes("muted mt-2")
    with ui.element("div").classes("grid grid-2"):
        for tool in TOOLS:
            done = bool(data and f"tool-{tool['id']}" in data["completed"])
            with ui.card().classes("card"):
                with ui.element("div").classes("row-between"):
                    ui.label(tool["time"]).classes("eyebrow")
                    ui.label("Practicada" if done else f"+{tool['xp']} XP").classes("tag teal" if done else "tag")
                ui.label(tool["title"]).classes("text-h5 mt-2")
                ui.label(tool["summary"]).classes("muted mt-2")
                for step in tool["steps"]:
                    with ui.element("div").classes("tool-step"):
                        ui.label("•").classes("tool-bullet")
                        ui.label(step["text"]).classes("muted")
                if user:
                    ui.button("Abrir práctica", on_click=lambda _, t=tool: open_tool(t, user["id"]), icon="play_circle").classes("btn-primary mt-4")
                else:
                    ui.button("Inicia sesión para registrar", on_click=lambda: go("/acceso"), icon="login").props("flat").classes("text-white mt-4")


# ---------------------------------------------------------------------------
# Logros
# ---------------------------------------------------------------------------
def render_achievements() -> None:
    user = require_user()
    if not user:
        return
    items = services.achievements_for(user["id"])
    unlocked = sum(1 for item in items if item["unlocked"])
    with ui.card().classes("card mb-5"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("TU CONSTELACIÓN").classes("eyebrow")
                ui.label(f"{unlocked} de {len(items)} logros").classes("text-h5 mt-1")
            ring(int(100 * unlocked / len(items)), f"{unlocked}/{len(items)}")
        progress_bar(int(100 * unlocked / len(items)))
    with ui.element("div").classes("grid grid-2"):
        for item in items:
            state = "on" if item["unlocked"] else "off"
            with ui.card().classes(f"card achievement {state}"):
                ui.html(f'<div class="ach-icon">{item["icon"]}</div>')
                with ui.column().classes("gap-0 flex-grow"):
                    with ui.element("div").classes("row-between"):
                        ui.label(item["title"]).classes("text-h6")
                        ui.label("Desbloqueado" if item["unlocked"] else "En camino").classes("tag teal" if item["unlocked"] else "tag grey")
                    ui.label(item["description"]).classes("muted mt-1")
                    progress_bar(int(100 * item["progress"] / item["goal"]))
                    ui.label(f"{item['progress']}/{item['goal']}").classes("small mt-1")


# ---------------------------------------------------------------------------
# Perfil y mascota
# ---------------------------------------------------------------------------
def render_profile() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    with ui.element("div").classes("grid grid-2"):
        with ui.card().classes("card"):
            ui.label("PERFIL").classes("eyebrow")
            ui.label(user["display_name"]).classes("text-h4 mt-2")
            ui.label(user["email"]).classes("muted mt-1")
            with ui.element("div").classes("region-meta mt-4"):
                ui.label(f"Nivel {data['level']}").classes("tag")
                ui.label(f"{data['xp']} XP").classes("tag teal")
                ui.label(f"{data['activity_count']} prácticas").classes("tag grey")
            ui.label(f"Miembro desde {_fmt_date(user['created_at'])}").classes("small mt-4")
            ui.label(
                "Cuenta conectada a Firebase Authentication." if user.get("provider") == "firebase" else "Cuenta local de desarrollo."
            ).classes("small")
            with ui.row().classes("gap-2 mt-5"):
                ui.button("Configuración", on_click=lambda: go("/configuracion"), icon="settings").props("flat").classes("text-white")
                ui.button("Cerrar sesión", on_click=theme.logout, icon="logout").props("flat").classes("btn-danger")
        with ui.card().classes("card"):
            ui.label("TUS DATOS").classes("eyebrow")
            ui.label("Puedes llevarte todo lo que has escrito.").classes("muted mt-1")
            ui.button("Exportar mis datos (JSON)", on_click=lambda: export_all(user["id"]), icon="download").classes("btn-soft mt-4")
            ui.label("Incluye progreso, diario, historial y conversaciones.").classes("small mt-2")
            ui.button("Eliminar mi cuenta y mis datos", on_click=lambda: delete_account_dialog(user["id"]), icon="delete_forever").props("flat").classes("btn-danger mt-5")
            ui.label("Esta acción borra tu perfil, progreso, diario y conversaciones.").classes("small")


def export_all(user_id: Any) -> None:
    payload = services.export_user_data(user_id)
    ui.download(json.dumps(payload, ensure_ascii=False, indent=2, default=str).encode("utf-8"), "emotia-datos.json", "application/json")
    ui.notify("Exportación preparada", type="positive")


def delete_account_dialog(user_id: Any) -> None:
    dialog = ui.dialog()
    with dialog, ui.card().classes("card").style("max-width:460px"):
        ui.label("ELIMINAR CUENTA").classes("eyebrow")
        ui.label("¿Seguro que quieres borrar todo?").classes("text-h6 mt-2")
        ui.label("Se eliminarán tu perfil, XP, logros, diario y conversaciones. No se puede deshacer.").classes("muted mt-2")

        def confirm() -> None:
            services.delete_user(user_id)
            theme.sign_out()
            dialog.close()
            ui.notify("Cuenta eliminada", type="positive")
            go("/")

        with ui.row().classes("gap-2 mt-5"):
            ui.button("Sí, eliminar todo", on_click=confirm, icon="delete_forever").props("flat").classes("btn-danger")
            ui.button("Cancelar", on_click=dialog.close).classes("btn-ghost")
    dialog.open()


def render_pet() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    stage = 1 if data["xp"] < 200 else 2 if data["xp"] < 450 else 3
    with ui.element("div").classes("grid grid-2"):
        with ui.card().classes("card"):
            ui.label("MASCOTA EVOLUTIVA").classes("eyebrow")
            with ui.element("div").classes("bruma-stage"):
                ui.label("✦").classes(f"bruma lvl{stage}" if stage > 1 else "bruma")
            ui.label("Bruma").classes("text-h4")
            ui.label(
                "Bruma crece con tu curiosidad, no con una racha perfecta. Cada práctica enciende una luz en su constelación."
                if stage == 1
                else "Bruma ya brilla con fuerza: tu práctica sostenida le dio más colores."
                if stage == 2
                else "Bruma ha formado su constelación completa. Vuelve cuando quieras: sigue aquí."
            ).classes("muted mt-2")
            ui.label(f"Etapa {stage} de 3 · {data['xp']} destellos").classes("tag mt-3")
            if stage < 3:
                progress_bar(min(100, int(100 * data["xp"] / (200 if stage == 1 else 450))))
        with ui.card().classes("card"):
            ui.label("COLECCIÓN DE SEÑALES").classes("eyebrow")
            ui.label(f"{len(data['collections'])}/{len(COLLECTIBLES)} piezas reunidas").classes("muted mt-1")
            for item in COLLECTIBLES:
                done = item["id"] in data["collections"]
                with ui.element("div").classes("collectible" + (" on" if done else "")):
                    ui.html(f'<div class="mark">{"✓" if done else "·"}</div>')
                    with ui.column().classes("gap-0"):
                        ui.label(item["name"]).classes("muted")
                        ui.label(item["description"]).classes("small")


# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
def render_settings() -> None:
    user = require_user()
    if not user:
        return
    data = services.stats(user["id"])
    health = firebase_client.health()
    with ui.element("div").classes("grid grid-2"):
        with ui.card().classes("card"):
            ui.label("CONFIGURACIÓN").classes("eyebrow")
            ui.label("Personaliza tu brújula").classes("text-h5 mt-2")
            ui.label("Estas preferencias se guardan en tu cuenta y no cambian las reglas de aprendizaje.").classes("muted mt-2")
            theme_select = ui.select(
                {key: value["label"] for key, value in THEMES.items()},
                value=data["avatar_theme"],
                label="Ambiente visual",
            ).props("outlined").classes("w-full mt-4")
            notifications = ui.switch("Mostrar invitaciones de misión diaria", value=data["notifications_enabled"]).classes("mt-4")

            def save_preferences() -> None:
                services.update_preferences(user["id"], theme_select.value or "aurora", bool(notifications.value))
                ui.notify("Preferencias guardadas", type="positive")
                ui.navigate.reload()

            ui.button("Guardar preferencias", on_click=save_preferences, icon="save").classes("btn-primary mt-4")
        with ui.card().classes("card"):
            ui.label("CONEXIÓN DEL SERVIDOR").classes("eyebrow")
            ui.label("Firebase" if health.get("backend") == "firebase" else "Modo local").classes("text-h5 mt-2")
            with ui.element("div").classes("row-between mt-3"):
                ui.label(health.get("detail", "")).classes("muted").style("flex:1")
                ui.label("Conectado" if health.get("connected") else "Sin conexión").classes("tag teal" if health.get("connected") else "tag coral")
            if health.get("backend") == "firebase":
                ui.label(f"Proyecto: {health.get('project')}").classes("small mt-2")
                ui.label(f"Modo: {health.get('mode')}").classes("small")
                ui.label("Los datos se guardan en Cloud Firestore y las cuentas en Firebase Authentication.").classes("small mt-2")
            else:
                ui.label("Los datos se guardan en SQLite. Configura FIREBASE_PROJECT_ID para usar Firestore.").classes("small mt-2")
            ui.link("Ver privacidad", target="/privacidad").classes("pill mt-4")
    with ui.card().classes("card mt-5"):
        ui.label("ACCESIBILIDAD").classes("eyebrow")
        ui.label("La interfaz respeta el movimiento reducido del sistema, usa contraste alto en estados importantes y permite navegar con teclado en los juegos.").classes("muted mt-2")
        ui.label("Las misiones diarias son opcionales. EMOTIA no penaliza la inactividad ni las emociones difíciles.").classes("muted mt-1")


# ---------------------------------------------------------------------------
# Privacidad y ayuda
# ---------------------------------------------------------------------------
def _simple(title: str, copy: str, items: list[tuple[str, str]]) -> None:
    with ui.card().classes("card"):
        ui.label(title).classes("text-h5")
        ui.label(copy).classes("muted mt-2")
        for heading, body in items:
            with ui.expansion(heading).classes("w-full mt-3"):
                ui.label(body).classes("muted")


def render_privacy() -> None:
    health = firebase_client.health()
    _simple(
        "Privacidad",
        "Diseñamos el diario como un espacio privado, no como una fuente automática de contexto para IA.",
        [
            ("Diario emocional", "Tus registros se guardan con tu usuario y no se envían automáticamente al asistente. Solo se comparte con la IA aquello que escribas explícitamente en la conversación."),
            ("Dónde se guardan tus datos", health.get("detail", "") + ". El navegador nunca accede directamente a la base de datos: las reglas de Firestore bloquean el acceso de clientes y solo el servidor lee y escribe tras comprobar tu sesión." if health.get("backend") == "firebase" else "En SQLite local del servidor. El navegador nunca accede directamente a la base de datos."),
            ("Asistente", "La clave de Groq vive solo en el servidor. El servicio aplica límites, filtros de situaciones sensibles y orientación hacia ayuda humana. Sin clave, el asistente usa la guía local."),
            ("Eliminación", "Puedes borrar entradas del diario, conversaciones y tu cuenta completa desde la aplicación. La eliminación de la cuenta borra también el usuario de Firebase Authentication."),
        ],
    )


def render_help() -> None:
    _simple(
        "Ayuda y seguridad",
        "EMOTIA es una herramienta educativa. No es terapia, no diagnostica y no reemplaza servicios de emergencia.",
        [
            ("Si estás en peligro", "Busca un lugar seguro, contacta a emergencias de tu localidad y avisa a una persona adulta de confianza. Si puedes, no permanezcas a solas."),
            ("Si algo te incomoda", "Puedes cerrar una actividad, pausar o cambiar de herramienta. No tienes que completar una misión para que tu experiencia sea válida."),
            ("¿Qué hago si el asistente falla?", "Continúa con la biblioteca o las herramientas prácticas. La experiencia central funciona sin IA."),
            ("¿Cómo funciona el progreso?", "Cada actividad suma XP una sola vez. Los niveles y regiones se abren con práctica, y las repeticiones quedan como repaso en tu historial."),
        ],
    )


# ---------------------------------------------------------------------------
# Registro de rutas
# ---------------------------------------------------------------------------
PAGES: list[tuple[str, str, str, Any]] = [
    ("/", "Un lugar para entender lo que sientes", "Un videojuego educativo para practicar habilidades socioemocionales.", render_landing),
    ("/introduccion", "Una entrada sin prisa", "Conoce cómo funciona el viaje.", render_intro),
    ("/acceso", "Iniciar sesión", "Tu progreso permanece contigo.", lambda: render_auth(False)),
    ("/registro", "Crear cuenta", "Empieza una brújula emocional propia.", lambda: render_auth(True)),
    ("/inicio", "Inicio", "Tu siguiente paso posible.", render_home),
    ("/mapa", "Mapa del Mundo Interior", "Seis regiones para observar, regular, conectar, avanzar, reflexionar e integrar.", render_map),
    ("/regiones", "Regiones", "Historias y prácticas de cada territorio emocional.", render_regions_list),
    ("/misiones", "Misiones", "Pequeños desafíos con práctica real y aprendizaje visible.", render_missions),
    ("/minijuegos", "Minijuegos", "Ocho mecánicas distintas; la vida real siempre tiene más de una lectura.", render_games),
    ("/biblioteca", "Biblioteca emocional", "Palabras, señales y necesidades para ampliar tu mapa.", render_library),
    ("/diario", "Diario emocional", "Un espacio privado para observar sin compartir automáticamente.", render_journal),
    ("/historial", "Historial", "Mira tus patrones de práctica, no una calificación de bienestar.", render_history),
    ("/asistente", "Asistente", "Reflexión y práctica con límites claros.", render_assistant),
    ("/herramientas", "Herramientas prácticas", "Recursos guiados que funcionan sin depender de IA.", render_tools),
    ("/logros", "Logros", "Reconoce lo que has practicado, sin castigar las pausas.", render_achievements),
    ("/perfil", "Perfil", "Tu identidad dentro de Mundo Interior.", render_profile),
    ("/mascota", "Mascota", "Bruma crece con tu curiosidad.", render_pet),
    ("/configuracion", "Configuración", "Ajusta tu experiencia.", render_settings),
    ("/privacidad", "Privacidad", "Decisiones claras sobre tus datos.", render_privacy),
    ("/ayuda", "Ayuda y seguridad", "Qué hacer si necesitas apoyo humano.", render_help),
]


def register() -> None:
    for path, title, subtitle, view in PAGES:
        ui.page(path)(lambda p=path, t=title, s=subtitle, v=view: shell(p, t, s, v))
    ui.page("/region/{region_id}")(render_region_page)
