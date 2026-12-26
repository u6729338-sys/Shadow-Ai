
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text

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


def test_existing_conversation_table_receives_missing_columns(
    tmp_path,
):
    database_path = tmp_path / "legacy_shadow.db"
    database_url = f"sqlite:///{database_path}"

    engine = create_engine(database_url)

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    CREATE TABLE conversations (
                        id INTEGER PRIMARY KEY,
                        title VARCHAR(200) NOT NULL
                    )
                    """
                )
            )

            connection.execute(
                text(
                    """
                    INSERT INTO conversations (id, title)
                    VALUES (1, 'Legacy conversation')
                    """
                )
            )
    finally:
        engine.dispose()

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
        inspector = inspect(engine)

        columns = {
            column["name"]
            for column in inspector.get_columns("conversations")
        }

        assert {
            "id",
            "title",
            "user_id",
            "created_at",
            "updated_at",
        }.issubset(columns)

        with engine.connect() as connection:
            row = connection.execute(
                text(
                    """
                    SELECT id, title
                    FROM conversations
                    WHERE id = 1
                    """
                )
            ).mappings().one()

            assert row["title"] == "Legacy conversation"
    finally:
        engine.dispose()
