"""Conexión con el servidor Firebase (Firestore + Authentication).

La aplicación funciona de dos maneras:

* **Con Firebase** (``FIREBASE_PROJECT_ID`` definido): los usuarios se
  autentican con Firebase Authentication y todos los datos se guardan en
  Cloud Firestore mediante el Admin SDK.
* **Con emuladores** (``FIRESTORE_EMULATOR_HOST`` / ``FIREBASE_AUTH_EMULATOR_HOST``):
  se conecta al Firebase Local Emulator Suite, que es un servidor Firebase
  real compatible para desarrollo, sin necesidad de cuenta de Google.
* **Sin Firebase**: se usa SQLite local (modo desarrollo).

Nunca se envía ninguna credencial al navegador: las claves viven solo en el
servidor y el Admin SDK ignora las reglas de seguridad de Firestore porque
valida la sesión antes de cada operación.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import httpx
import firebase_admin
from firebase_admin import credentials, firestore
from google.auth.credentials import AnonymousCredentials

from app.config import get_settings

log = logging.getLogger("emotia.firebase")


class FirebaseAuthError(Exception):
    """Error legible de Firebase Authentication en español."""

    def __init__(self, message: str, code: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class _EmulatorCredential(credentials.Base):
    """Credencial anónima válida solo contra los emuladores locales."""

    def get_credential(self):  # pragma: no cover - depende del SDK de Google
        return AnonymousCredentials()


_app: firebase_admin.App | None = None
_client = None


def enabled() -> bool:
    return get_settings().uses_firebase


def _prepare_emulator_env() -> None:
    settings = get_settings()
    if settings.firestore_emulator_host:
        os.environ.setdefault("FIRESTORE_EMULATOR_HOST", settings.firestore_emulator_host)
    if settings.firebase_auth_emulator_host:
        os.environ.setdefault("FIREBASE_AUTH_EMULATOR_HOST", settings.firebase_auth_emulator_host)


def _load_credential():
    settings = get_settings()
    raw = (settings.firebase_service_account or "").strip()
    if not raw:
        if settings.uses_emulators:
            return _EmulatorCredential()
        # Cloud Run / GCP: credenciales por defecto del entorno.
        return credentials.ApplicationDefault()
    if raw.startswith("{"):
        return credentials.Certificate(json.loads(raw))
    path = Path(raw)
    if path.exists():
        return credentials.Certificate(str(path))
    return credentials.Certificate(json.loads(raw))


def get_app() -> firebase_admin.App:
    global _app
    if _app is not None:
        return _app
    settings = get_settings()
    if not settings.firebase_project_id:
        raise RuntimeError("Firebase no está configurado: define FIREBASE_PROJECT_ID.")
    _prepare_emulator_env()
    if firebase_admin._apps:  # reutiliza una app ya inicializada
        _app = firebase_admin.get_app()
        return _app
    options: dict[str, Any] = {"projectId": settings.firebase_project_id}
    _app = firebase_admin.initialize_app(_load_credential(), options)
    return _app


def get_db():
    global _client
    if _client is None:
        get_app()
        _client = firestore.client()
    return _client


def _auth_base() -> tuple[str, str]:
    settings = get_settings()
    if settings.firebase_auth_emulator_host:
        return (
            f"http://{settings.firebase_auth_emulator_host}/identitytoolkit.googleapis.com/v1",
            "fake-api-key",
        )
    return "https://identitytoolkit.googleapis.com/v1", settings.firebase_web_api_key


def _post(endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    base, key = _auth_base()
    try:
        response = httpx.post(f"{base}/{endpoint}?key={key}", json=payload, timeout=20)
    except httpx.HTTPError as exc:  # red caída
        raise FirebaseAuthError("No se pudo conectar con Firebase Authentication. Revisa tu conexión.") from exc
    data = response.json() if response.content else {}
    if response.status_code >= 400:
        raise FirebaseAuthError(_translate_error(data.get("error", {}).get("message", "")), data.get("error", {}).get("message", ""))
    return data


_ERRORS = {
    "EMAIL_EXISTS": "Ese correo ya tiene una cuenta. Prueba a iniciar sesión.",
    "EMAIL_NOT_FOUND": "No encontramos una cuenta con ese correo.",
    "INVALID_PASSWORD": "La contraseña no es correcta.",
    "INVALID_LOGIN_CREDENTIALS": "Correo o contraseña no válidos.",
    "INVALID_EMAIL": "Escribe un correo electrónico válido.",
    "WEAK_PASSWORD": "La contraseña es demasiado corta: usa al menos 6 caracteres.",
    "USER_DISABLED": "Esta cuenta está desactivada.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Demasiados intentos. Espera unos minutos y vuelve a probar.",
    "MISSING_PASSWORD": "Escribe tu contraseña.",
    "MISSING_EMAIL": "Escribe tu correo electrónico.",
}


def _translate_error(code: str) -> str:
    for key, message in _ERRORS.items():
        if key in code:
            return message
    return "Firebase no pudo completar la operación. Inténtalo de nuevo."


def sign_up(email: str, password: str) -> str:
    data = _post("accounts:signUp", {"email": email, "password": password, "returnSecureToken": True})
    return data["localId"]


def sign_in(email: str, password: str) -> str:
    data = _post(
        "accounts:signInWithPassword",
        {"email": email, "password": password, "returnSecureToken": True},
    )
    return data["localId"]


def send_password_reset(email: str) -> None:
    _post("accounts:sendOobCode", {"requestType": "PASSWORD_RESET", "email": email})


def update_profile(uid: str, display_name: str) -> None:
    try:
        _post("accounts:update", {"idToken": "", "localId": uid, "displayName": display_name})
    except FirebaseAuthError:
        # El nombre también vive en Firestore; esto es solo un extra opcional.
        log.info("No se pudo sincronizar displayName en Firebase Auth")


def delete_account(uid: str) -> None:
    try:
        from firebase_admin import auth as admin_auth

        admin_auth.delete_user(uid, app=get_app())
    except Exception as exc:  # noqa: BLE001 - el borrado de datos es lo crítico
        log.warning("No se pudo borrar el usuario de Firebase Auth: %s", exc)


def health() -> dict[str, Any]:
    """Comprueba la conexión real con Firestore."""
    settings = get_settings()
    if not settings.firebase_project_id:
        return {"connected": False, "backend": "sqlite", "detail": "Modo local SQLite"}
    try:
        get_db().collection("_health").document("ping").set(
            {"checked_at": firestore.SERVER_TIMESTAMP}
        )
        mode = "emulador local" if settings.uses_emulators else "Cloud Firestore"
        return {
            "connected": True,
            "backend": "firebase",
            "project": settings.firebase_project_id,
            "mode": mode,
            "detail": f"Conectado a {settings.firebase_project_id} ({mode})",
        }
    except Exception as exc:  # noqa: BLE001
        return {"connected": False, "backend": "firebase", "project": settings.firebase_project_id, "detail": str(exc)}
