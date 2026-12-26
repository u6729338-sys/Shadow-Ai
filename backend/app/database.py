from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import BACKEND_DIR, settings


connect_args = {}

if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Apply all pending Alembic database migrations."""
    alembic_ini = BACKEND_DIR / "alembic.ini"
    migrations_dir = BACKEND_DIR / "alembic"

    if not alembic_ini.is_file():
        raise RuntimeError(
            "SHADOW database migration configuration is missing."
        )

    if not migrations_dir.is_dir():
        raise RuntimeError(
            "SHADOW database migrations directory is missing."
        )

    config = Config(str(alembic_ini))
    config.set_main_option(
        "script_location",
        str(migrations_dir),
    )
    config.set_main_option(
        "sqlalchemy.url",
        settings.DATABASE_URL.replace("%", "%%"),
    )

    command.upgrade(config, "head")
