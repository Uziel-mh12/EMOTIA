"""Pruebas de contenido, reglas de juego y almacenamiento SQLite en memoria.

La app puede vivir en Firestore, pero estas pruebas fijan el backend local
(``set_backend('sql')``) para ser rápidas y deterministas.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import storage
from app.content import (
    ACHIEVEMENTS,
    ARCADE,
    MINIGAMES,
    MISSIONS,
    REGIONS,
    TOOLS,
    unlocked_regions,
)
from app.database import Base
from app.schemas import JournalInput
import app.services as services
from app.services import GroqService, LocalGuide
from app.storage.sql_store import _hash_password, _verify_password


@pytest.fixture
def store(monkeypatch):
    from app.storage import sql_store

    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(sql_store, "SessionLocal", sessions)
    storage.set_backend("sql")
    yield sql_store
    storage.set_backend(None)


# ---------------------------------------------------------------------------
# Contenido
# ---------------------------------------------------------------------------
def test_password_hash_roundtrip():
    stored = _hash_password("contraseña-segura")
    assert _verify_password("contraseña-segura", stored)
    assert not _verify_password("otra", stored)


def test_content_has_six_regions_and_eight_distinct_games():
    assert len(REGIONS) == 6
    assert len(MINIGAMES) == 8
    assert len({game["mode"] for game in MINIGAMES}) >= 5
    assert len({game["id"] for game in MINIGAMES}) == 8
    assert ARCADE["id"] not in {game["id"] for game in MINIGAMES}


def test_each_game_declares_real_data_for_its_mode():
    for game in MINIGAMES:
        mode = game["mode"]
        if mode in {"radar"}:
            assert game["rounds"], game["id"]
            assert all(0 <= item["answer"] < len(item["options"]) for item in game["rounds"])
        elif mode == "match":
            assert len(game["pairs"]) >= 3
        elif mode == "steps":
            assert len(game["steps"]) >= 3
        elif mode == "build":
            assert len(game["sentence"]) >= 3 and game["distractors"]
        elif mode == "breathe":
            assert game["cycles"] >= 1
        else:  # pragma: no cover - protege ante modos nuevos sin datos
            pytest.fail(f"Modo sin datos: {mode}")


def test_missions_require_a_quiz_with_correct_answer():
    assert len(MISSIONS) == 6
    for mission in MISSIONS:
        assert mission["xp"] > 0
        assert mission["quiz"], mission["id"]
        for question in mission["quiz"]:
            assert 0 <= question["answer"] < len(question["options"])


def test_tools_have_guided_kinds():
    kinds = {tool["kind"] for tool in TOOLS}
    assert kinds <= {"steps", "breathe", "fields"}
    assert {"steps", "breathe", "fields"} <= kinds
    assert all(tool["steps"] for tool in TOOLS if tool["kind"] == "steps")


def test_each_achievement_has_metric_and_goal():
    assert len(ACHIEVEMENTS) == 8
    assert all(item["goal"] > 0 for item in ACHIEVEMENTS)
    assert len({item["id"] for item in ACHIEVEMENTS}) == 8


def test_regions_unlock_with_xp():
    assert unlocked_regions(0) == [REGIONS[0]["name"]]
    assert len(unlocked_regions(100)) == 2
    assert len(unlocked_regions(10_000)) == len(REGIONS)


def test_schema_limits_private_journal_fields():
    payload = JournalInput(
        emotions=["Alegría"],
        intensity=7,
        situation="Una situación",
        reflection="Una reflexión",
        strategies=["Pausa consciente"],
    )
    assert payload.intensity == 7
    assert payload.emotions == ["Alegría"]


# ---------------------------------------------------------------------------
# Asistente
# ---------------------------------------------------------------------------
def test_sensitive_assistant_message_is_intercepted_without_api_call():
    service = GroqService()
    notice = service.safety_notice("Tengo miedo de hacerme daño")
    assert notice is not None
    assert "emergencias" in notice.lower()


def test_local_guide_answers_without_api_key():
    guide = LocalGuide()
    answer = guide.reply("Siento mucha ansiedad antes de hablar en público")
    assert answer.startswith(services.SAFE_PREFIX)
    assert "pausa consciente" in answer.lower()
    assert "hecho, emoción, historia" in answer.lower()


# ---------------------------------------------------------------------------
# Cuenta y progreso
# ---------------------------------------------------------------------------
def test_register_rejects_duplicate_email_and_checks_password(store):
    user, error = services.register_user("one@example.com", "One", "password-123")
    assert error is None and user["display_name"] == "One"
    _, duplicate = services.register_user("one@example.com", "Otra", "password-123")
    assert duplicate is not None
    assert services.authenticate_user("one@example.com", "password-123")["id"] == user["id"]
    assert services.authenticate_user("one@example.com", "incorrecta") is None


def test_complete_activity_is_idempotent_and_keeps_best_score(store):
    user, _ = services.register_user("xp@example.com", "XP", "password-123")
    data, newly, achievements = services.complete_activity(user["id"], "identificacion", "game", 30, score=2)
    assert newly is True
    assert data["xp"] == 30
    assert [item["id"] for item in achievements] == ["first_step"]

    again, newly_again, _ = services.complete_activity(user["id"], "identificacion", "game", 30, score=3)
    assert newly_again is False
    assert again["xp"] == 30
    assert again["best_scores"]["identificacion"] == 3
    assert again["level"] == 1 and again["xp_in_level"] == 30
    assert again["next_region_id"] == "calma" and again["xp_to_next"] == 60


def test_level_increases_every_hundred_xp(store):
    user, _ = services.register_user("level@example.com", "Level", "password-123")
    data, _, _ = services.complete_activity(user["id"], "m1", "mission", 120)
    assert data["xp"] == 120
    assert data["level"] == 2
    assert data["xp_in_level"] == 20


def test_journal_is_private_and_deletable(store):
    first, _ = services.register_user("first@example.com", "First", "password-123")
    second, _ = services.register_user("second@example.com", "Second", "password-123")
    payload = JournalInput(
        emotions=["Alegría", "Esperanza"],
        intensity=6,
        situation="Una situación",
        reflection="Una reflexión",
        strategies=["Pausa consciente"],
    )
    services.save_journal(first["id"], payload)
    entry = services.list_journal(first["id"])[0]
    assert services.list_journal(second["id"]) == []
    assert services.delete_journal(second["id"], entry["id"]) is False
    assert services.delete_journal(first["id"], entry["id"]) is True
    assert services.list_journal(first["id"]) == []


def test_journal_achievement_unlocks_after_three_entries(store):
    user, _ = services.register_user("diario@example.com", "Diario", "password-123")
    payload = JournalInput(emotions=["Calma"], intensity=4, situation="Hecho", reflection="Nota")
    unlocked = []
    for _ in range(3):
        _, new = services.save_journal(user["id"], payload)
        unlocked += [item["id"] for item in new]
    assert "curious" in unlocked


def test_preferences_and_collection_persist(store):
    user, _ = services.register_user("prefs@example.com", "Prefs", "password-123")
    services.update_preferences(user["id"], "quiet", False)
    services.complete_activity(user["id"], "m1", "mission", 40)
    current = services.stats(user["id"])
    assert current["avatar_theme"] == "quiet"
    assert current["notifications_enabled"] is False
    assert current["collections"] == ["m1"]
    assert current["activity_count"] == 1


def test_activity_history_records_replays(store):
    user, _ = services.register_user("history@example.com", "Historial", "password-123")
    services.complete_activity(user["id"], "regulacion", "game", 25, score=2)
    services.complete_activity(user["id"], "regulacion", "game", 25, score=1)
    history = services.activity_history(user["id"])
    assert len(history) == 2
    assert {item["activity_id"] for item in history} == {"regulacion"}
