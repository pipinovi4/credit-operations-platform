from __future__ import annotations

from typing import Any

from repository.telegram_storage import TelegramStorageRepository


async def upsert_telegram_user(update, chat_id: int, language: str, country: str) -> dict[str, Any]:
    repo = TelegramStorageRepository()
    try:
        return await repo.upsert_telegram_user(update, chat_id, language, country)
    finally:
        await repo.close()


async def resolve_locale_with_fallback(update, context) -> tuple[str, str]:
    repo = TelegramStorageRepository()
    try:
        return await repo.resolve_locale_with_fallback(update, context)
    finally:
        await repo.close()