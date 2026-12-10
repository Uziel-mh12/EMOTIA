"""Implementación local con SQLite/SQLAlchemy.

Se usa cuando Firebase no está configurado, y en las pruebas automatizadas.
Expone la misma interfaz que ``firebase_store`` para que la interfaz de
usuario y los servicios no sepan dónde viven los datos.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select

from app.content import REGIONS
from app.database import SessionLocal
from app.models import ActivityRecord, ChatMessage, JournalEntry, Progress, User
from app.schemas import JournalInput


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 180_000)
    return base64.b64encode(salt + digest).decode()


def _verify_password(password: str, stored: str) -> bool:
    try:
        raw = base64.b64decode(stored.encode())
        return hmac.compare_digest(_hash_password(password, raw[:16]), stored)
    except (ValueError, TypeError):
        return False


def _split(value: str | None) -> list[str]:
    return [item for item in (value or "").split("||") if item]


def _join(items: list[str]) -> str:
    return "||".join(dict.fromkeys(items))


def _iso(value: datetime | None) -> str:
    if not value:
        return datetime.now(timezone.utc).isoformat()
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat()


def _user_dict(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name,
        "created_at": _iso(user.created_at),
        "provider": "local",
    }


def _progress(db, user_id: int) -> Progress:
    progress = db.scalar(select(Progress).where(Progress.user_id == user_id))
    if not progress:
        progress = Progress(user_id=user_id, unlocked_regions=REGIONS[0]["name"])
        db.add(progress)
        db.flush()
    return progress


def register_user(email: str, display_name: str, password: str) -> tuple[dict | None, str | None]:
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)):
            return None, "Ese correo ya está registrado."
        user = User(email=email, display_name=display_name.strip(), password_hash=_hash_password(password))
        user.progress = Progress(unlocked_regions=REGIONS[0]["name"])
        db.add(user)
        db.commit()
        db.refresh(user)
        return _user_dict(user), None


def authenticate_user(email: str, password: str) -> dict | None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email, User.is_active.is_(True)))
        if user and _verify_password(password, user.password_hash):
            return _user_dict(user)
        return None


def get_user(user_id: int | str | None) -> dict | None:
    if user_id in (None, ""):
        return None
    with SessionLocal() as db:
        user = db.get(User, int(user_id))
        return _user_dict(user) if user else None


def _achievements_of(progress: Progress) -> list[str]:
    return _split(getattr(progress, "achievement_ids", ""))


def stats(user_id: int | str) -> dict[str, Any]:
    uid = int(user_id)
    with SessionLocal() as db:
        progress = db.scalar(select(Progress).where(Progress.user_id == uid))
        journal_count = db.scalar(select(func.count(JournalEntry.id)).where(JournalEntry.user_id == uid)) or 0
        completed = _split(progress.completed_ids) if progress else []
        records = list(db.scalars(select(ActivityRecord).where(ActivityRecord.user_id == uid)))
        best: dict[str, int] = {}
        for record in records:
            best[record.activity_id] = max(best.get(record.activity_id, 0), record.score or 0)
        days = {record.created_at.date() for record in records if record.created_at}
        today = date.today()
        week = [0] * 7
        for record in records:
            if record.created_at:
                delta = (today - record.created_at.date()).days
                if 0 <= delta < 7:
                    week[6 - delta] += 1
        return {
            "xp": progress.xp if progress else 0,
            "level": progress.level if progress else 1,
            "journal_count": journal_count,
            "activity_count": len(completed),
            "completed": completed,
            "collections": _split(progress.collection_ids) if progress else [],
            "avatar_theme": progress.avatar_theme if progress else "aurora",
            "notifications_enabled": progress.notifications_enabled if progress else True,
            "achievements": _achievements_of(progress) if progress else [],
            "best_scores": best,
            "practice_days": len(days),
            "week": week,
        }


def complete_activity(
    user_id: int | str, activity_id: str, activity_type: str, xp: int, score: int = 0
) -> tuple[dict[str, Any], bool]:
    uid = int(user_id)
    newly = False
    with SessionLocal() as db:
        progress = _progress(db, uid)
        completed = _split(progress.completed_ids)
        if activity_id not in completed:
            completed.append(activity_id)
            progress.xp += xp
            progress.level = max(1, progress.xp // 100 + 1)
            progress.completed_ids = _join(completed)
            collectibles = _split(progress.collection_ids)
            if activity_id not in collectibles:
                collectibles.append(activity_id)
            progress.collection_ids = _join(collectibles)
            newly = True
        db.add(ActivityRecord(user_id=uid, activity_id=activity_id, activity_type=activity_type, score=score, xp=xp if newly else 0))
        db.commit()
    return stats(uid), newly


def save_journal(user_id: int | str, data: JournalInput) -> str:
    with SessionLocal() as db:
        entry = JournalEntry(
            user_id=int(user_id),
            emotions=_join(data.emotions),
            intensity=data.intensity,
            situation=data.situation.strip(),
            reflection=data.reflection.strip(),
            strategies=_join(data.strategies),
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return str(entry.id)


def list_journal(user_id: int | str, limit: int = 30) -> list[dict[str, Any]]:
    with SessionLocal() as db:
        rows = db.scalars(
            select(JournalEntry)
            .where(JournalEntry.user_id == int(user_id))
            .order_by(JournalEntry.created_at.desc())
            .limit(limit)
        )
        return [
            {
                "id": str(entry.id),
                "emotions": _split(entry.emotions),
                "intensity": entry.intensity,
                "situation": entry.situation or "",
                "reflection": entry.reflection or "",
                "strategies": _split(entry.strategies),
                "created_at": _iso(entry.created_at),
            }
            for entry in rows
        ]


def delete_journal(user_id: int | str, entry_id: str) -> bool:
    with SessionLocal() as db:
        entry = db.scalar(
            select(JournalEntry).where(JournalEntry.id == int(entry_id), JournalEntry.user_id == int(user_id))
        )
        if not entry:
            return False
        db.delete(entry)
        db.commit()
        return True


def update_preferences(user_id: int | str, avatar_theme: str, notifications_enabled: bool) -> None:
    allowed = {"aurora", "quiet", "sunrise"}
    with SessionLocal() as db:
        progress = _progress(db, int(user_id))
        progress.avatar_theme = avatar_theme if avatar_theme in allowed else "aurora"
        progress.notifications_enabled = bool(notifications_enabled)
        db.commit()


def set_achievements(user_id: int | str, ids: list[str]) -> None:
    with SessionLocal() as db:
        progress = _progress(db, int(user_id))
        progress.achievement_ids = _join(ids)
        db.commit()


def add_chat_message(user_id: int | str, role: str, content: str) -> None:
    with SessionLocal() as db:
        db.add(ChatMessage(user_id=int(user_id), role=role, content=content))
        db.commit()


def list_chat(user_id: int | str, limit: int = 40) -> list[dict[str, Any]]:
    with SessionLocal() as db:
        rows = list(
            db.scalars(
                select(ChatMessage)
                .where(ChatMessage.user_id == int(user_id))
                .order_by(ChatMessage.created_at.desc())
                .limit(limit)
            )
        )
        rows.reverse()
        return [
            {"id": str(m.id), "role": m.role, "content": m.content, "created_at": _iso(m.created_at)}
            for m in rows
        ]


def count_chat_today(user_id: int | str) -> int:
    start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).replace(tzinfo=None)
    with SessionLocal() as db:
        return (
            db.scalar(
                select(func.count(ChatMessage.id)).where(
                    ChatMessage.user_id == int(user_id), ChatMessage.created_at >= start
                )
            )
            or 0
        )


def clear_chat(user_id: int | str) -> None:
    with SessionLocal() as db:
        for message in db.scalars(select(ChatMessage).where(ChatMessage.user_id == int(user_id))):
            db.delete(message)
        db.commit()


def activity_history(user_id: int | str, limit: int = 60) -> list[dict[str, Any]]:
    with SessionLocal() as db:
        rows = db.scalars(
            select(ActivityRecord)
            .where(ActivityRecord.user_id == int(user_id))
            .order_by(ActivityRecord.created_at.desc())
            .limit(limit)
        )
        return [
            {
                "id": str(record.id),
                "activity_id": record.activity_id,
                "activity_type": record.activity_type,
                "score": record.score or 0,
                "xp": getattr(record, "xp", 0) or 0,
                "created_at": _iso(record.created_at),
            }
            for record in rows
        ]


def export_user_data(user_id: int | str) -> dict[str, Any]:
    user = get_user(user_id)
    return {
        "usuario": user,
        "progreso": stats(user_id),
        "diario": list_journal(user_id, limit=1000),
        "actividades": activity_history(user_id, limit=1000),
        "conversaciones": list_chat(user_id, limit=1000),
    }


def delete_user(user_id: int | str) -> None:
    with SessionLocal() as db:
        user = db.get(User, int(user_id))
        if user:
            db.delete(user)
            db.commit()


def backend_name() -> str:
    return "sqlite"
