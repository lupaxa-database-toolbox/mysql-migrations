<p align="center">
  <a href="https://github.com/lupaxa-database-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/database-toolbox/readme-logo.png" alt="Database Toolbox" />
  </a>
</p>

<h1 align="center">MySQL Migrations</h1>

MySQL Migrations applies numbered SQL files to a MySQL or MariaDB database. It creates a `migrations` table, records each applied file, and skips work that has already run.

The PyPI name is `lupaxa-mysql-migrations`. The import path is `lupaxa.mysql_migrations`. The console script is `mysql-migrations`.

## Install

```bash
pip install lupaxa-mysql-migrations
```

Requires Python 3.11 or newer.

## Migration Files

Put one change in each file. The name must be a number, an underscore, a description, and `.sql`:

```text
migrations/001_create_customers.sql
migrations/002_add_orders.sql
migrations/010_index_email.sql
```

`001_create_customers.sql`:

```sql
CREATE TABLE customers (
    id INT NOT NULL PRIMARY KEY,
    email VARCHAR(255) NOT NULL
);
```

Statements are split on `;`. Files run in numeric order. The number is the migration id stored in `migrations`.

## Modes

`default` skips an id that is already in the `migrations` table. A missing number in the middle still runs.

`high-watermark` skips every id less than or equal to the highest id already applied. Use it when files are strictly ordered and you do not want an older number to run later.

`--dry-run` executes the SQL and then rolls the work back, so the database is left unchanged.

## Examples

Apply pending files. `--port` is optional and defaults to the server's usual MySQL port when omitted.

```bash
mysql-migrations \
  --username app \
  --password secret \
  --hostname db.example.com \
  --port 3306 \
  --database shop \
  --migrations-dir ./migrations \
  --mode default
```

Preview the same run without keeping the changes:

```bash
mysql-migrations \
  --username app \
  --password secret \
  --hostname db.example.com \
  --database shop \
  --migrations-dir ./migrations \
  --mode default \
  --dry-run
```

Apply only files newer than the highest id already recorded:

```bash
mysql-migrations \
  --username app \
  --password secret \
  --hostname db.example.com \
  --database shop \
  --migrations-dir ./migrations \
  --mode high-watermark
```

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
