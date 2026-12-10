import json
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from pathlib import Path
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import get_settings

class Base(DeclarativeBase):
    pass

def normalize_url(url: str) -> str:
    if url.startswith("mysql://"):
        return url.replace("mysql://", "mysql+pymysql://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    return url

settings = get_settings()
raw_database_url = settings.database_url
mysql_ssl = None
if raw_database_url.startswith("mysql://"):
    parsed = urlsplit(raw_database_url)
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    kept = []
    for key, value in pairs:
        if key == "ssl":
            try:
                mysql_ssl = json.loads(value)
            except json.JSONDecodeError:
                mysql_ssl = {"check_hostname": True}
        else:
            kept.append((key, value))
    raw_database_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(kept), parsed.fragment))
database_url = normalize_url(raw_database_url)
connect_args: dict[str, Any] = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
if mysql_ssl is not None:
    connect_args["ssl"] = mysql_ssl
engine = create_engine(database_url, connect_args=connect_args, pool_pre_ping=True, pool_recycle=240)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

def init_db() -> None:
    """Apply the versioned schema; adopt the old dev schema once if necessary."""
    from alembic import command
    from alembic.config import Config

    config_path = Path(__file__).resolve().parent.parent / "alembic.ini"
    alembic_config = Config(str(config_path))
    alembic_config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    inspector = inspect(engine)
    has_existing_schema = inspector.has_table("users")
    has_version_table = inspector.has_table("alembic_version")
    if has_existing_schema and not has_version_table:
        command.stamp(alembic_config, "head")
    else:
        command.upgrade(alembic_config, "head")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
