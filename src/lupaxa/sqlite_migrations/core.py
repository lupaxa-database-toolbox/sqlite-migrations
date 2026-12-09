"""Apply numbered SQL migration files to a SQLite database."""

from __future__ import annotations

import datetime
import glob
import os
import re
import sqlite3


class MigrationError(Exception):
    """Raised when a migration cannot be applied."""


class DatabaseMigrator:
    """Run ``NNN_description.sql`` files against a SQLite database."""

    _TABLE_CREATION_QUERY = """
        CREATE TABLE IF NOT EXISTS migrations (
            migration_id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            date_applied DATETIME NOT NULL
        )
    """

    def __init__(self, database: str, migrations_dir: str, mode: str, *, dry_run: bool = False) -> None:
        self.database = database
        self.conn = self._connect_to_database()
        self.cursor = self.conn.cursor()
        self.migrations_dir = migrations_dir
        self.mode = mode
        self.dry_run = dry_run

    def _connect_to_database(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database)

    def _initialize_migrations_table(self) -> None:
        self.cursor.execute(self._TABLE_CREATION_QUERY)
        self.conn.commit()

    def _get_applied_migrations(self) -> set[int]:
        self.cursor.execute("SELECT migration_id FROM migrations")
        return {row[0] for row in self.cursor.fetchall()}

    def _get_highest_applied_migration(self) -> int:
        self.cursor.execute("SELECT MAX(migration_id) FROM migrations")
        result = self.cursor.fetchone()
        return result[0] if result[0] is not None else 0

    def _apply_migration(self, migration_id: int, description: str, sql_statements: list[str]) -> None:
        for statement in sql_statements:
            if statement.strip():
                self.cursor.execute(statement)
        if not self.dry_run:
            self.cursor.execute(
                "INSERT INTO migrations (migration_id, description, date_applied) VALUES (?, ?, ?)",
                (migration_id, description, datetime.datetime.now(datetime.UTC).replace(tzinfo=None).isoformat(sep=" ", timespec="seconds")),
            )

    def _extract_migration_info(self, filename: str) -> tuple[int, str]:
        match = re.match(r"(\d+)_", filename)
        if match:
            migration_id = int(match.group(1))
            description = filename.split("_", 1)[1].rsplit(".", 1)[0]
            return migration_id, description
        raise ValueError(f"Filename {filename} does not match the required pattern")

    def _get_migration_files(self) -> list[str]:
        migration_files = glob.glob(os.path.join(self.migrations_dir, "*.sql"))

        def migration_sort_key(path: str) -> int:
            migration_id, _ = self._extract_migration_info(os.path.basename(path))
            return migration_id

        migration_files.sort(key=migration_sort_key)
        return migration_files

    def _process_migrations(self, applied_migrations: set[int], highest_applied_migration: int) -> None:
        migration_files = self._get_migration_files()
        for migration_file in migration_files:
            file_name = os.path.basename(migration_file)
            try:
                migration_id, description = self._extract_migration_info(file_name)
            except ValueError as exc:
                raise MigrationError(str(exc)) from exc

            if self.mode == "default":
                if migration_id in applied_migrations:
                    continue
            elif self.mode == "high-watermark" and migration_id <= highest_applied_migration:
                continue

            with open(migration_file, encoding="utf-8") as handle:
                sql_statements = handle.read().split(";")
            try:
                self._apply_migration(migration_id, description, sql_statements)
                if not self.dry_run:
                    self.conn.commit()
                print(f"Applied migration {migration_id}: {description}")
            except Exception as err:
                self.conn.rollback()
                raise MigrationError(f"Error applying migration {migration_id}: {err}") from err

    def run_migrations(self) -> None:
        """Apply pending migrations and close the database connection."""
        try:
            self._initialize_migrations_table()
            applied_migrations = self._get_applied_migrations()
            highest_applied_migration = self._get_highest_applied_migration()
            if self.dry_run:
                self.conn.isolation_level = None
                self.conn.execute("BEGIN EXCLUSIVE")
            self._process_migrations(applied_migrations, highest_applied_migration)
            if self.dry_run:
                self.conn.rollback()
                print("Dry run completed. No changes were made to the database.")
        except Exception as exc:
            if self.dry_run:
                self.conn.rollback()
            raise MigrationError(f"Migration process failed: {exc}") from exc
        finally:
            self.cursor.close()
            self.conn.close()
