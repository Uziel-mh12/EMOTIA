"""Implementación con Cloud Firestore + Firebase Authentication.

Modelo de datos en Firestore::

    users/{uid}                      perfil público del usuario
    progress/{uid}                   XP, logros, colección, preferencias
    users/{uid}/journal/{entryId}    diario privado
    users/{uid}/chat/{messageId}     conversaciones del asistente
    users/{uid}/activities/{docId}   historial de práctica

El navegador nunca accede a Firestore directamente: las reglas del proyecto
lo prohíben y todo pasa por este backend, que comprueba el ``user_id`` de la
sesión antes de leer o escribir.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any

from google.cloud import firestore

from app import firebase_client
from app.schemas import JournalInput


def _db():
    return firebase_client.get_db()


def _iso(value: Any) -> str:
    if value is None:
        return datetime.now(timezone.utc).isoformat()
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return str(value)


def _user_dict(uid: str, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": uid,
        "email": data.get("email", ""),
        "display_name": data.get("display_name", "Viajero"),
        "created_at": _iso(data.get("created_at")),
        "provider": data.get("provider", "firebase"),
    }


def register_user(email: str, display_name: str, password: str) -> tuple[dict | None, str | None]:
    try:
        uid = firebase_client.sign_up(email, password)
    except firebase_client.FirebaseAuthError as exc:
        return None, exc.message
    db = _db()
    user = {
        "email": email,
        "display_name": display_name.strip(),
        "created_at": firestore.SERVER_TIMESTAMP,
        "is_active": True,
        "provider": "firebase",
    }
    db.collection("users").document(uid).set(user)
    db.collection("progress").document(uid).set(
        {
            "xp": 0,
            "level": 1,
            "completed_ids": [],
            "collection_ids": [],
            "avatar_theme": "aurora",
            "notifications_enabled": True,
            "achievement_ids": [],
            "created_at": firestore.SERVER_TIMESTAMP,
        }
    )
    return {
        "id": uid,
        "email": email,
        "display_name": display_name.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "provider": "firebase",
    }, None


def authenticate_user(email: str, password: str) -> dict | None:
    try:
        uid = firebase_client.sign_in(email, password)
    except firebase_client.FirebaseAuthError:
        return None
    return get_user(uid)


def get_user(user_id: str | None) -> dict | None:
    if not user_id:
        return None
    snapshot = _db().collection("users").document(str(user_id)).get()
    if not snapshot.exists:
        return None
    data = snapshot.to_dict() or {}
    if data.get("is_active") is False:
        return None
    return _user_dict(str(user_id), data)


def _progress_ref(uid: str):
    return _db().collection("progress").document(uid)


def _default_progress() -> dict[str, Any]:
    return {
        "xp": 0,
        "level": 1,
        "completed_ids": [],
        "collection_ids": [],
        "avatar_theme": "aurora",
        "notifications_enabled": True,
        "achievement_ids": [],
    }


def _activities(uid: str, limit: int = 500) -> list[dict[str, Any]]:
    rows = (
        _db()
        .collection("users")
        .document(uid)
        .collection("activities")
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    return [{"id": row.id, **(row.to_dict() or {})} for row in rows]


def stats(user_id: str) -> dict[str, Any]:
    uid = str(user_id)
    db = _db()
    snapshot = _progress_ref(uid).get()
    progress = {**_default_progress(), **(snapshot.to_dict() or {})} if snapshot.exists else _default_progress()
    journal_count = int(
        db.collection("users").document(uid).collection("journal").count().get()[0][0].value
    )
    records = _activities(uid, limit=500)
    best: dict[str, int] = {}
    days: set[date] = set()
    today = date.today()
    week = [0] * 7
    for record in records:
        activity_id = record.get("activity_id", "")
        best[activity_id] = max(best.get(activity_id, 0), int(record.get("score") or 0))
        created = record.get("created_at")
        if isinstance(created, datetime):
            day = created.date()
            days.add(day)
            delta = (today - day).days
            if 0 <= delta < 7:
                week[6 - delta] += 1
    completed = list(progress.get("completed_ids") or [])
    return {
        "xp": int(progress.get("xp") or 0),
        "level": int(progress.get("level") or 1),
        "journal_count": journal_count,
        "activity_count": len(completed),
        "completed": completed,
        "collections": list(progress.get("collection_ids") or []),
        "avatar_theme": progress.get("avatar_theme") or "aurora",
        "notifications_enabled": bool(progress.get("notifications_enabled", True)),
        "achievements": list(progress.get("achievement_ids") or []),
        "best_scores": best,
        "practice_days": len(days),
        "week": week,
    }


def complete_activity(
    user_id: str, activity_id: str, activity_type: str, xp: int, score: int = 0
) -> tuple[dict[str, Any], bool]:
    uid = str(user_id)
    db = _db()
    ref = _progress_ref(uid)
    newly = False

    @firestore.transactional
    def _txn(transaction):
        nonlocal newly
        snapshot = ref.get(transaction=transaction)
        progress = {**_default_progress(), **(snapshot.to_dict() or {})} if snapshot.exists else _default_progress()
        completed = list(progress.get("completed_ids") or [])
        if activity_id not in completed:
            completed.append(activity_id)
            progress["completed_ids"] = completed
            progress["xp"] = int(progress.get("xp") or 0) + xp
            progress["level"] = max(1, int(progress["xp"]) // 100 + 1)
            collections = list(progress.get("collection_ids") or [])
            if activity_id not in collections:
                collections.append(activity_id)
            progress["collection_ids"] = collections
            progress["updated_at"] = firestore.SERVER_TIMESTAMP
            newly = True
        transaction.set(ref, progress)

    _txn(db.transaction())
    db.collection("users").document(uid).collection("activities").add(
        {
            "activity_id": activity_id,
            "activity_type": activity_type,
            "score": int(score),
            "xp": xp if newly else 0,
            "created_at": firestore.SERVER_TIMESTAMP,
        }
    )
    return stats(uid), newly


def save_journal(user_id: str, data: JournalInput) -> str:
    uid = str(user_id)
    _, ref = (
        _db()
        .collection("users")
        .document(uid)
        .collection("journal")
        .add(
            {
                "emotions": list(data.emotions),
                "intensity": data.intensity,
                "situation": data.situation.strip(),
                "reflection": data.reflection.strip(),
                "strategies": list(data.strategies),
                "created_at": firestore.SERVER_TIMESTAMP,
            }
        )
    )
    return ref.id


def list_journal(user_id: str, limit: int = 30) -> list[dict[str, Any]]:
    uid = str(user_id)
    rows = (
        _db()
        .collection("users")
        .document(uid)
        .collection("journal")
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    entries = []
    for row in rows:
        data = row.to_dict() or {}
        entries.append(
            {
                "id": row.id,
                "emotions": list(data.get("emotions") or []),
                "intensity": data.get("intensity"),
                "situation": data.get("situation") or "",
                "reflection": data.get("reflection") or "",
                "strategies": list(data.get("strategies") or []),
                "created_at": _iso(data.get("created_at")),
            }
        )
    return entries


def delete_journal(user_id: str, entry_id: str) -> bool:
    ref = _db().collection("users").document(str(user_id)).collection("journal").document(str(entry_id))
    if not ref.get().exists:
        return False
    ref.delete()
    return True


def update_preferences(user_id: str, avatar_theme: str, notifications_enabled: bool) -> None:
    allowed = {"aurora", "quiet", "sunrise"}
    _progress_ref(str(user_id)).set(
        {
            "avatar_theme": avatar_theme if avatar_theme in allowed else "aurora",
            "notifications_enabled": bool(notifications_enabled),
        },
        merge=True,
    )


def set_achievements(user_id: str, ids: list[str]) -> None:
    _progress_ref(str(user_id)).set({"achievement_ids": list(dict.fromkeys(ids))}, merge=True)


def add_chat_message(user_id: str, role: str, content: str) -> None:
    _db().collection("users").document(str(user_id)).collection("chat").add(
        {"role": role, "content": content, "created_at": firestore.SERVER_TIMESTAMP}
    )


def list_chat(user_id: str, limit: int = 40) -> list[dict[str, Any]]:
    rows = (
        _db()
        .collection("users")
        .document(str(user_id))
        .collection("chat")
        .order_by("created_at", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )
    messages = []
    for row in rows:
        data = row.to_dict() or {}
        messages.append(
            {
                "id": row.id,
                "role": data.get("role", "user"),
                "content": data.get("content", ""),
                "created_at": _iso(data.get("created_at")),
            }
        )
    messages.reverse()
    return messages


def count_chat_today(user_id: str) -> int:
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    query = (
        _db()
        .collection("users")
        .document(str(user_id))
        .collection("chat")
        .where("role", "==", "user")
        .where("created_at", ">=", start)
    )
    return sum(1 for _ in query.stream())


def clear_chat(user_id: str) -> None:
    collection = _db().collection("users").document(str(user_id)).collection("chat")
    for doc in collection.stream():
        doc.reference.delete()


def activity_history(user_id: str, limit: int = 60) -> list[dict[str, Any]]:
    records = _activities(str(user_id), limit=limit)
    return [
        {
            "id": record.get("id"),
            "activity_id": record.get("activity_id", ""),
            "activity_type": record.get("activity_type", ""),
            "score": int(record.get("score") or 0),
            "xp": int(record.get("xp") or 0),
            "created_at": _iso(record.get("created_at")),
        }
        for record in records
    ]


def export_user_data(user_id: str) -> dict[str, Any]:
    return {
        "usuario": get_user(str(user_id)),
        "progreso": stats(str(user_id)),
        "diario": list_journal(str(user_id), limit=1000),
        "actividades": activity_history(str(user_id), limit=1000),
        "conversaciones": list_chat(str(user_id), limit=1000),
    }


def _delete_collection(collection) -> None:
    for doc in collection.stream():
        doc.reference.delete()


def delete_user(user_id: str) -> None:
    uid = str(user_id)
    base = _db().collection("users").document(uid)
    for name in ("journal", "chat", "activities"):
        _delete_collection(base.collection(name))
    base.delete()
    _progress_ref(uid).delete()
    firebase_client.delete_account(uid)


def backend_name() -> str:
    return "firebase"
