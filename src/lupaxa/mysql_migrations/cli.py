"""Command-line interface for mysql-migrations."""

from __future__ import annotations

import argparse
import sys

from lupaxa.mysql_migrations.migrator import DatabaseMigrator, MigrationError


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI."""
    parser = argparse.ArgumentParser(description="Run MySQL/MariaDB database migrations.")
    parser.add_argument("--username", required=True, help="Database username")
    parser.add_argument("--password", required=True, help="Database password")
    parser.add_argument("--hostname", required=True, help="Database hostname")
    parser.add_argument("--port", type=int, help="Database port (optional)")
    parser.add_argument("--database", required=True, help="Database name")
    parser.add_argument("--migrations-dir", required=True, help="Path to the migrations directory")
    parser.add_argument("--mode", required=True, choices=["default", "high-watermark"], help="Migration mode")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run without applying any changes")
    return parser


def main(argv: list[str] | None = None) -> None:
    """Run the mysql-migrations CLI."""
    args = build_parser().parse_args(argv)
    migrator = DatabaseMigrator(
        username=args.username,
        password=args.password,
        hostname=args.hostname,
        database=args.database,
        migrations_dir=args.migrations_dir,
        mode=args.mode,
        dry_run=args.dry_run,
        port=args.port,
    )
    try:
        migrator.run_migrations()
    except MigrationError as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
