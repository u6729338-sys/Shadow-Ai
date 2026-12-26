from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.config import BACKEND_DIR


def test_fresh_database_migrations_create_all_required_tables(
    tmp_path,
):
    database_path = tmp_path / "fresh_shadow.db"
    database_url = f"sqlite:///{database_path}"

    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option(
        "script_location",
        str(BACKEND_DIR / "alembic"),
    )
    config.set_main_option(
        "sqlalchemy.url",
        database_url,
    )

    command.upgrade(config, "head")

    engine = create_engine(database_url)

    try:
        tables = set(inspect(engine).get_table_names())

        required_tables = {
            "users",
            "conversations",
            "messages",
            "memories",
            "usage_records",
            "alembic_version",
        }

        assert required_tables.issubset(tables)
    finally:
        engine.dispose()
