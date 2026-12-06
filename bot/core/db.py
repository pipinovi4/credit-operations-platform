# bot/core/db.py

import asyncpg

from .settings import load_settings


async def create_db_pool() -> asyncpg.Pool:
    settings = load_settings()

    return await asyncpg.create_pool(
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database=settings.DB_NAME,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        min_size=1,
        max_size=5,
    )