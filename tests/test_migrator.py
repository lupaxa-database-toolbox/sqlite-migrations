"""DatabaseMigrator behaviour tests."""

from __future__ import annotations

import sqlite3

from lupaxa.sqlite_migrations.core import DatabaseMigrator


def test_apply_numbered_migration(tmp_path) -> None:
    database = tmp_path / "app.db"
    migrations_dir = tmp_path / "migrations"
    migrations_dir.mkdir()
    (migrations_dir / "001_create_widgets.sql").write_text(
        "CREATE TABLE widgets (id INTEGER PRIMARY KEY, name TEXT NOT NULL);",
        encoding="utf-8",
    )

    DatabaseMigrator(str(database), str(migrations_dir), mode="default").run_migrations()

    connection = sqlite3.connect(database)
    tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    applied = connection.execute("SELECT migration_id, description FROM migrations").fetchall()
    connection.close()

    assert ("widgets",) in tables
    assert applied == [(1, "create_widgets")]
