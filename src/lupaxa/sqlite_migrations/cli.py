"""Command-line interface for sqlite-migrations."""

from __future__ import annotations

import argparse
import sys

from lupaxa.sqlite_migrations.core import DatabaseMigrator, MigrationError


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SQLite database migrations.")
    parser.add_argument("--database", required=True, help="Path to the SQLite database file")
    parser.add_argument("--migrations-dir", required=True, help="Path to the migrations directory")
    parser.add_argument("--mode", required=True, choices=["default", "high-watermark"], help="Migration mode")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run without applying any changes")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_arguments(argv)
    migrator = DatabaseMigrator(
        database=args.database,
        migrations_dir=args.migrations_dir,
        mode=args.mode,
        dry_run=args.dry_run,
    )
    try:
        migrator.run_migrations()
    except MigrationError as err:
        print(f"Error: {err}", file=sys.stderr)
        raise SystemExit(1) from err


if __name__ == "__main__":
    main()
