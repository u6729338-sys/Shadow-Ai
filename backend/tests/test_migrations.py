
import importlib.util
from pathlib import Path

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text


VERSIONS_DIR = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
)


def load_migration(filename, module_name):
    migration_path = VERSIONS_DIR / filename

    spec = importlib.util.spec_from_file_location(
        module_name,
        migration_path,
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
            migration = load_migration(
                "0001_user_ownership.py",
                "shadow_user_ownership_migration",
            )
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

            migration = load_migration(
                "0001_user_ownership.py",
                "shadow_user_ownership_migration",
            )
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


def test_running_user_migration_twice_does_not_duplicate_schema():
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

            migration = load_migration(
                "0001_user_ownership.py",
                "shadow_user_ownership_migration",
            )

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


def test_memory_migration_preserves_existing_records():
    engine = create_engine("sqlite://")

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    CREATE TABLE memories (
                        id INTEGER PRIMARY KEY,
                        category VARCHAR(50) NOT NULL,
                        content TEXT NOT NULL,
                        source VARCHAR(50) NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL
                    )
                    """
                )
            )

            connection.execute(
                text(
                    """
                    INSERT INTO memories (
                        id, category, content, source,
                        created_at, updated_at
                    )
                    VALUES (
                        1, 'general', 'Existing memory',
                        'conversation', CURRENT_TIMESTAMP,
                        CURRENT_TIMESTAMP
                    )
                    """
                )
            )

            user_migration = load_migration(
                "0001_user_ownership.py",
                "shadow_user_ownership_migration",
            )
            memory_migration = load_migration(
                "0002_memory_ownership.py",
                "shadow_memory_ownership_migration",
            )

            run_upgrade(connection, user_migration)
            run_upgrade(connection, memory_migration)

            inspector = inspect(connection)

            columns = {
                column["name"]
                for column in inspector.get_columns("memories")
            }

            assert "user_id" in columns

            row = connection.execute(
                text(
                    """
                    SELECT id, content, user_id
                    FROM memories
                    WHERE id = 1
                    """
                )
            ).mappings().one()

            assert row["id"] == 1
            assert row["content"] == "Existing memory"
            assert row["user_id"] is None

            foreign_keys = inspector.get_foreign_keys("memories")

            assert any(
                fk["referred_table"] == "users"
                and fk["constrained_columns"] == ["user_id"]
                and fk["referred_columns"] == ["id"]
                for fk in foreign_keys
            )

            indexes = {
                index["name"]
                for index in inspector.get_indexes("memories")
            }

            assert "ix_memories_user_id" in indexes
    finally:
        engine.dispose()


def test_memory_migration_can_run_twice():
    engine = create_engine("sqlite://")

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    CREATE TABLE memories (
                        id INTEGER PRIMARY KEY,
                        category VARCHAR(50) NOT NULL,
                        content TEXT NOT NULL,
                        source VARCHAR(50) NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL
                    )
                    """
                )
            )

            user_migration = load_migration(
                "0001_user_ownership.py",
                "shadow_user_ownership_migration",
            )
            memory_migration = load_migration(
                "0002_memory_ownership.py",
                "shadow_memory_ownership_migration",
            )

            run_upgrade(connection, user_migration)
            run_upgrade(connection, memory_migration)
            run_upgrade(connection, memory_migration)

            inspector = inspect(connection)

            columns = [
                column["name"]
                for column in inspector.get_columns("memories")
            ]

            assert columns.count("user_id") == 1

            indexes = {
                index["name"]
                for index in inspector.get_indexes("memories")
            }

            assert "ix_memories_user_id" in indexes
    finally:
        engine.dispose()
