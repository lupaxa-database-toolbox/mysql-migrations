"""Apply SQL migrations to a MySQL database."""

from __future__ import annotations

import datetime
import glob
import os
from typing import Any, cast

import mysql.connector
from mysql.connector.connection import MySQLConnection
from mysql.connector.cursor import MySQLCursor

from lupaxa.mysql_migrations.parsing import (
    extract_migration_info,
    migration_sort_key,
    should_skip_migration,
    split_sql_statements,
)


class MigrationError(Exception):
    """Raised when a migration cannot be applied."""


class DatabaseMigrator:
    """Run numbered ``.sql`` migration files against a database."""

    _TABLE_CREATION_QUERY = """
        CREATE TABLE IF NOT EXISTS migrations (
            migration_id INT AUTO_INCREMENT PRIMARY KEY,
            description TEXT NOT NULL,
            date_applied TIMESTAMP NOT NULL
        )
    """

    def __init__(
        self,
        *,
        username: str,
        password: str,
        hostname: str,
        database: str,
        migrations_dir: str,
        mode: str,
        dry_run: bool = False,
        port: int | None = None,
    ) -> None:
        self.config = self._read_config(username, password, hostname, database, port)
        self.conn: MySQLConnection = self._connect_to_database()
        self.cursor: MySQLCursor = self.conn.cursor()
        self.migrations_dir = migrations_dir
        self.mode = mode
        self.dry_run = dry_run

    def _read_config(self, username: str, password: str, hostname: str, database: str, port: int | None) -> dict[str, Any]:
        config: dict[str, Any] = {
            "user": username,
            "password": password,
            "host": hostname,
            "database": database,
        }
        if port is not None:
            config["port"] = port
        return config

    def _connect_to_database(self) -> MySQLConnection:
        return cast(MySQLConnection, mysql.connector.connect(**self.config))

    def _initialize_migrations_table(self) -> None:
        self.cursor.execute(self._TABLE_CREATION_QUERY)

    def _get_applied_migrations(self) -> set[int]:
        self.cursor.execute("SELECT migration_id FROM migrations")
        return {int(cast(Any, row[0])) for row in self.cursor.fetchall()}

    def _get_highest_applied_migration(self) -> int:
        self.cursor.execute("SELECT MAX(migration_id) FROM migrations")
        result = self.cursor.fetchone()
        if result is None or result[0] is None:
            return 0
        return int(cast(Any, result[0]))

    def _apply_migration(self, migration_id: int, description: str, sql_statements: list[str]) -> None:
        for statement in sql_statements:
            if statement.strip():
                self.cursor.execute(statement)
        if not self.dry_run:
            self.cursor.execute(
                "INSERT INTO migrations (migration_id, description, date_applied) VALUES (%s, %s, %s)",
                (migration_id, description, datetime.datetime.now()),
            )

    def _get_migration_files(self) -> list[str]:
        migration_files = glob.glob(os.path.join(self.migrations_dir, "*.sql"))
        migration_files.sort(key=migration_sort_key)
        return migration_files

    def _process_migrations(self, applied_migrations: set[int], highest_applied_migration: int) -> None:
        migration_files = self._get_migration_files()
        for migration_file in migration_files:
            file_name = os.path.basename(migration_file)
            try:
                migration_id, description = extract_migration_info(file_name)
            except ValueError as exc:
                raise MigrationError(str(exc)) from exc

            if should_skip_migration(
                migration_id,
                applied_migrations=applied_migrations,
                highest_applied_migration=highest_applied_migration,
                mode=self.mode,
            ):
                continue

            with open(migration_file, encoding="utf-8") as migration_handle:
                sql_statements = split_sql_statements(migration_handle.read())
            try:
                self._apply_migration(migration_id, description, sql_statements)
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
                self.conn.start_transaction()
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
