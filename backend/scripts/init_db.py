"""
Prepare the database schema.

The Alembic history starts from an empty baseline (the original database was
created from the models and stamped afterwards), so `alembic upgrade head`
cannot build a schema from scratch. This script handles both cases:

- empty database    -> create all tables from the models, then `alembic stamp head`
- existing database -> `alembic upgrade head`

Usage (inside the backend container):
    python -m scripts.init_db
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

import app.models  # noqa: F401  (registers all tables on Base.metadata)
from db.session import Base, engine

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


async def _prepare_schema() -> bool:
    """Create tables if the database is empty. Returns True if it was empty."""
    try:
        async with engine.begin() as conn:
            tables = await conn.run_sync(lambda c: inspect(c).get_table_names())
            if "users" in tables:
                return False
            await conn.run_sync(Base.metadata.create_all)
            return True
    finally:
        await engine.dispose()


def main() -> None:
    cfg = Config(str(ALEMBIC_INI))
    cfg.set_main_option("script_location", str(ALEMBIC_INI.parent / "alembic"))

    if asyncio.run(_prepare_schema()):
        print("Empty database: schema created from models.")
        command.stamp(cfg, "head")
    else:
        print("Existing schema found: running migrations.")
        command.upgrade(cfg, "head")
    print("Database is ready.")


if __name__ == "__main__":
    main()
