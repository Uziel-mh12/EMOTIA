"""Selección del backend de datos.

Con Firebase configurado se usa Firestore + Firebase Auth; en caso contrario
SQLite local. Las pruebas pueden forzar un backend con ``set_backend``.
"""
from __future__ import annotations

from types import ModuleType

from app import firebase_client

_override: ModuleType | None = None


def set_backend(name: str | None) -> None:
    """Fuerza 'sql' o 'firebase' (None vuelve a la detección automática)."""
    global _override
    if name is None:
        _override = None
    elif name == "sql":
        from app.storage import sql_store

        _override = sql_store
    elif name == "firebase":
        from app.storage import firebase_store

        _override = firebase_store
    else:
        raise ValueError("Backend desconocido: usa 'sql' o 'firebase'.")


def store() -> ModuleType:
    if _override is not None:
        return _override
    if firebase_client.enabled():
        from app.storage import firebase_store

        return firebase_store
    from app.storage import sql_store

    return sql_store


def backend() -> str:
    return store().backend_name()
