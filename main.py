import importlib.util
import logging
import os
import pkgutil
import threading
from pathlib import Path

# vbuild, usado por NiceGUI, todavía consulta pkgutil.find_loader.
# Python 3.14 lo retiró; find_spec es su reemplazo compatible.
if not hasattr(pkgutil, "find_loader"):
    pkgutil.find_loader = lambda fullname: importlib.util.find_spec(fullname)  # type: ignore[attr-defined]

from nicegui import app, ui

from app.config import get_settings
from app.database import init_db
from app.ui import register_pages

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("emotia")

settings = get_settings()
if settings.environment.lower() not in {"development", "test"} and settings.secret_key == "change-me-in-production":
    raise RuntimeError("SECRET_KEY debe configurarse fuera de development/test")

if not settings.uses_firebase:
    init_db()

BASE = Path(__file__).parent
app.add_static_file(local_file=BASE / "app" / "static" / "manus-routes.json", url_path="/manus-routes.json")
app.add_static_file(local_file=BASE / "app" / "static" / "brand.svg", url_path="/brand.svg")
app.add_static_file(local_file=BASE / "app" / "static" / "styles.css", url_path="/styles.css")
audio_file = BASE / "app" / "static" / "audio" / "emotia-atlas-ambient.mp3"
if audio_file.exists():
    app.add_static_file(local_file=audio_file, url_path="/audio/emotia-atlas-ambient.mp3")

register_pages()


@app.get("/healthz")
def healthz() -> dict:
    from app import firebase_client, services

    return {
        "status": "ok",
        "backend": services.backend(),
        "firebase": firebase_client.health() if settings.uses_firebase else {"connected": False, "backend": "sqlite"},
    }


def _report_backend() -> None:
    from app import firebase_client

    if settings.uses_firebase:
        info = firebase_client.health()
        log.info("Backend: Firebase · %s", info.get("detail"))
    else:
        log.info("Backend: SQLite local (%s)", settings.database_url)


threading.Thread(target=_report_backend, daemon=True).start()

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "3000")),
        title="EMOTIA — Mundo Interior",
        favicon="✦",
        reload=os.getenv("RELOAD", "0") == "1",
        show=False,
        storage_secret=settings.secret_key,
    )
