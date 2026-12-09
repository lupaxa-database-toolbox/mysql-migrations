"""Apply ordered SQL migrations to MySQL or MariaDB.

The PyPI distribution name is ``lupaxa-mysql-migrations``. Import this package
as ``lupaxa.mysql_migrations``.
"""

from __future__ import annotations

from lupaxa.mysql_migrations.migrator import DatabaseMigrator, MigrationError
from lupaxa.mysql_migrations.parsing import extract_migration_info, migration_sort_key, should_skip_migration, split_sql_statements
from lupaxa.mysql_migrations.version import __version__, get_version

__all__ = [
    "DatabaseMigrator",
    "MigrationError",
    "__version__",
    "extract_migration_info",
    "get_version",
    "migration_sort_key",
    "should_skip_migration",
    "split_sql_statements",
]
