

import sqlite3
import os

SOURCE_DB = "meal_planner.db"
PRODUCTION_DB = "meal_planner_production.db"

if not os.path.exists(SOURCE_DB):
    raise FileNotFoundError("Original database not found")

if os.path.exists(PRODUCTION_DB):
    raise FileExistsError(
        "Production database already exists. "
        "Remove it before running this script again."
    )

source = sqlite3.connect(SOURCE_DB)
production = sqlite3.connect(PRODUCTION_DB)

try:
    tables = source.execute("""
        SELECT name, sql
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        AND sql IS NOT NULL
    """).fetchall()

    # Create all table structures
    for table_name, create_sql in tables:
        production.execute(create_sql)

    # Copy non-user data tables
    excluded_tables = {"users", "signup"}

    for table_name, _ in tables:

        if table_name in excluded_tables:
            continue

        rows = source.execute(
            f'SELECT * FROM "{table_name}"'
        ).fetchall()

        if not rows:
            continue

        column_count = len(rows[0])
        placeholders = ", ".join(
            ["?"] * column_count
        )

        production.executemany(
            f'INSERT INTO "{table_name}" VALUES ({placeholders})',
            rows
        )

        print(f"{table_name}: {len(rows)} records copied")

    # Recreate indexes
    indexes = source.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'index'
        AND sql IS NOT NULL
    """).fetchall()

    for (index_sql,) in indexes:
        production.execute(index_sql)

    production.commit()

    # Verify recipe count
    count = production.execute(
        "SELECT COUNT(*) FROM recipes"
    ).fetchone()[0]

    print("\nProduction database verification:")
    print("Recipes:", count)

    assert count == 720, (
        f"Expected 720 recipes, found {count}"
    )

    print("Production database created successfully!")

except Exception:
    production.rollback()
    raise

finally:
    source.close()
    production.close()
