def test_existing_memory_table_receives_missing_columns(tmp_path):
    database_path = tmp_path / "legacy_memory.db"
    database_url = f"sqlite:///{database_path}"

    engine = create_engine(database_url)

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    CREATE TABLE users (
                        id INTEGER PRIMARY KEY,
                        username VARCHAR(80) NOT NULL,
                        password_hash VARCHAR(255) NOT NULL,
                        is_owner BOOLEAN NOT NULL DEFAULT 0,
                        is_active BOOLEAN NOT NULL DEFAULT 1,
                        created_at DATETIME NOT NULL
                    )
                    """
                )
            )

            connection.execute(
                text(
                    """
                    CREATE TABLE memories (
                        id INTEGER PRIMARY KEY,
                        category VARCHAR(50) NOT NULL,
                        content TEXT NOT NULL,
                        source VARCHAR(50) NOT NULL,
                        created_at DATETIME NOT NULL
                    )
                    """
                )
            )

            connection.execute(
                text(
                    """
                    INSERT INTO memories (
                        id, category, content, source, created_at
                    )
                    VALUES (
                        1,
                        'important',
                        'Legacy memory must survive.',
                        'user',
                        CURRENT_TIMESTAMP
                    )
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
        columns = {
            column["name"]
            for column in inspect(engine).get_columns("memories")
        }

        assert {
            "id",
            "user_id",
            "category",
            "content",
            "source",
            "created_at",
            "updated_at",
        }.issubset(columns)

        with engine.connect() as connection:
            row = connection.execute(
                text(
                    """
                    SELECT content, category
                    FROM memories
                    WHERE id = 1
                    """
                )
            ).mappings().one()

            assert row["content"] == "Legacy memory must survive."
            assert row["category"] == "important"
    finally:
        engine.dispose()
