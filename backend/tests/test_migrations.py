
import importlib.util
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


MIGRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0001_user_ownership.py"
)


def load_migration():
    spec = importlib.util.spec_from_file_location(
        "shadow_user_ownership_migration",
        MIGRATION_PATH,
    )
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    return migration


def run_upgrade(connection, migration):
    context = MigrationContext.configure(connection)

    with Operations.context(context):
        migration.upgrade()


def test_fresh_database_creates_users_table():
    engine = create_engine("sqlite://")

    try:
        with engine.begin() as connection:
            migration = load_migration()
            run_upgrade(connection, migration)

            inspector = inspect(connection)

            assert "users" in inspector.get_table_names()

            user_columns = {
                column["name"]
                for column in inspector.get_columns("users")
            }

            assert "id" in user_columns
            assert "username" in user_columns
            assert "password_hash" in user_columns
    finally:
        engine.dispose()


def test_existing_conversations_are_preserved_and_unassigned():
    engine = create_engine("sqlite://")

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
                    VALUES (1, 'Existing conversation')
                    """
                )
            )

            migration = load_migration()
            run_upgrade(connection, migration)

            inspector = inspect(connection)

            columns = {
                column["name"]
                for column in inspector.get_columns("conversations")
            }

            assert "user_id" in columns

            row = connection.execute(
                text(
                    """
                    SELECT id, title, user_id
                    FROM conversations
                    WHERE id = 1
                    """
                )
            ).mappings().one()

            assert row["id"] == 1
            assert row["title"] == "Existing conversation"
            assert row["user_id"] is None

            foreign_keys = inspector.get_foreign_keys(
                "conversations"
            )

            assert any(
                fk["referred_table"] == "users"
                and fk["constrained_columns"] == ["user_id"]
                for fk in foreign_keys
            )
    finally:
        engine.dispose()


def test_running_upgrade_twice_does_not_duplicate_schema():
    engine = create_engine("sqlite://")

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

            migration = load_migration()

            run_upgrade(connection, migration)
            run_upgrade(connection, migration)

            inspector = inspect(connection)

            columns = [
                column["name"]
                for column in inspector.get_columns("conversations")
            ]

            assert columns.count("user_id") == 1
            assert "users" in inspector.get_table_names()

            indexes = {
                index["name"]
                for index in inspector.get_indexes("conversations")
            }

            assert "ix_conversations_user_id" in indexes
    finally:
        engine.dispose()
