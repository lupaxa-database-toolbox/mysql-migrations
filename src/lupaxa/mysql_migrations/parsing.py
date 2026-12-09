"""Parse migration filenames and decide which files to apply."""

from __future__ import annotations

import os
import re

_MIGRATION_FILENAME_RE = re.compile(r"^(\d+)_(.+)\.sql$")
MigrationMode = str


def extract_migration_info(filename: str) -> tuple[int, str]:
    """Return migration id and description from a basename such as ``001_init.sql``."""
    match = _MIGRATION_FILENAME_RE.match(filename)
    if not match:
        raise ValueError(f"Filename {filename} does not match the required pattern")
    migration_id = int(match.group(1))
    description = match.group(2)
    return migration_id, description


def migration_sort_key(path: str) -> int:
    """Sort migration paths by numeric prefix."""
    migration_id, _ = extract_migration_info(os.path.basename(path))
    return migration_id


def should_skip_migration(
    migration_id: int,
    *,
    applied_migrations: set[int],
    highest_applied_migration: int,
    mode: MigrationMode,
) -> bool:
    """Return whether a migration should be skipped for the given mode."""
    if mode == "default":
        return migration_id in applied_migrations
    if mode == "high-watermark":
        return migration_id <= highest_applied_migration
    raise ValueError(f"Unsupported migration mode: {mode}")


def split_sql_statements(sql_text: str) -> list[str]:
    """Split a migration file on semicolons, preserving non-empty statements."""
    return [statement for statement in sql_text.split(";") if statement.strip()]
