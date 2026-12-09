"""Migration filename parsing and mode filtering."""

from __future__ import annotations

import pytest

from lupaxa.mysql_migrations.parsing import extract_migration_info, migration_sort_key, should_skip_migration, split_sql_statements


def test_extract_migration_info() -> None:
    assert extract_migration_info("001_create_users.sql") == (1, "create_users")
    assert extract_migration_info("42_add_index.sql") == (42, "add_index")


def test_extract_migration_info_rejects_invalid_name() -> None:
    with pytest.raises(ValueError, match="does not match"):
        extract_migration_info("create_users.sql")


def test_migration_sort_key_orders_by_numeric_prefix() -> None:
    paths = ["/migrations/010_b.sql", "/migrations/002_a.sql", "/migrations/100_c.sql"]
    assert sorted(paths, key=migration_sort_key) == ["/migrations/002_a.sql", "/migrations/010_b.sql", "/migrations/100_c.sql"]


def test_should_skip_migration_default_mode() -> None:
    assert should_skip_migration(1, applied_migrations={1, 2}, highest_applied_migration=2, mode="default") is True
    assert should_skip_migration(3, applied_migrations={1, 2}, highest_applied_migration=2, mode="default") is False


def test_should_skip_migration_high_watermark_mode() -> None:
    assert should_skip_migration(5, applied_migrations={1, 5}, highest_applied_migration=5, mode="high-watermark") is True
    assert should_skip_migration(6, applied_migrations={1, 5}, highest_applied_migration=5, mode="high-watermark") is False


def test_split_sql_statements() -> None:
    assert split_sql_statements("CREATE TABLE t (id INT);\n\nINSERT INTO t VALUES (1);") == [
        "CREATE TABLE t (id INT)",
        "\n\nINSERT INTO t VALUES (1)",
    ]
