from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "EMOTIA — Mundo Interior"
    environment: str = "development"
    secret_key: str = "change-me-in-production"
    database_url: str = "sqlite:///./emotia.db"

    # --- Firebase ---------------------------------------------------------
    # Si firebase_project_id tiene valor, EMOTIA guarda todo en Cloud
    # Firestore y autentica con Firebase Auth. Si está vacío, usa SQLite.
    firebase_project_id: str = ""
    firebase_web_api_key: str = ""
    # Ruta al JSON de la cuenta de servicio o el JSON completo en una variable.
    firebase_service_account: str = ""
    # Emuladores locales: activan un "servidor Firebase" sin cuenta de Google.
    firestore_emulator_host: str = ""
    firebase_auth_emulator_host: str = ""

    # --- Asistente --------------------------------------------------------
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    groq_api_url: str = "https://api.groq.com/openai/v1"
    groq_daily_limit: int = 30
    # Compatibilidad de transición para instalaciones antiguas de EMOTIA.
    grok_api_key: str = ""
    grok_model: str = ""
    grok_api_url: str = ""
    grok_daily_limit: int = 30
    manus_project_id: str = ""
    manus_oauth_portal_url: str = ""
    manus_oauth_api_url: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def uses_firebase(self) -> bool:
        return bool(self.firebase_project_id)

    @property
    def uses_emulators(self) -> bool:
        return bool(self.firestore_emulator_host or self.firebase_auth_emulator_host)


@lru_cache
def get_settings() -> Settings:
    return Settings()
