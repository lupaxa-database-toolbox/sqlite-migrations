<p align="center">
  <a href="https://github.com/lupaxa-database-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/database-toolbox/readme-logo.png" alt="Database Toolbox" />
  </a>
</p>

<h1 align="center">SQLite Migrations</h1>

SQLite Migrations applies numbered SQL files to a SQLite database file. It creates a `migrations` table, records each applied file, and skips work that has already run.

The PyPI name is `lupaxa-sqlite-migrations`. The import path is `lupaxa.sqlite_migrations`. The console script is `sqlite-migrations`.

## Install

```bash
pip install lupaxa-sqlite-migrations
```

Requires Python 3.11 or newer. There is no database driver to install. SQLite comes with Python.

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
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL
);
```

Statements are split on `;`. Files run in numeric order. The number is the migration id stored in `migrations`.

## Modes

`default` skips an id that is already in the `migrations` table. A missing number in the middle still runs.

`high-watermark` skips every id less than or equal to the highest id already applied. Use it when files are strictly ordered and you do not want an older number to run later.

`--dry-run` executes the statements and then rolls the transaction back, so the file is left unchanged.

## Examples

Create the database file if needed and apply pending files:

```bash
sqlite-migrations \
  --database ./shop.sqlite \
  --migrations-dir ./migrations \
  --mode default
```

Preview the same run without keeping the changes:

```bash
sqlite-migrations \
  --database ./shop.sqlite \
  --migrations-dir ./migrations \
  --mode default \
  --dry-run
```

Apply only files newer than the highest id already recorded:

```bash
sqlite-migrations \
  --database ./shop.sqlite \
  --migrations-dir ./migrations \
  --mode high-watermark
```

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
