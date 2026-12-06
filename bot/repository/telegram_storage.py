from __future__ import annotations

from typing import Any
import httpx

from .base import BaseAPI


class TelegramStorageRepository(BaseAPI):

    @staticmethod
    def _build_username(update) -> str:
        tg_user = update.effective_user
        return tg_user.username or f"user_{tg_user.id}"

    async def get_telegram_user(self, telegram_id: int) -> dict[str, Any] | None:
        try:
            return await self.request(
                "GET",
                f"api/entities/telegram/user/{telegram_id}",
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    async def create_telegram_user(
        self,
        telegram_id: int,
        telegram_username: str,
        chat_id: int,
        language: str,
        country: str,
    ) -> dict[str, Any]:

        payload = {
            "telegram_id": telegram_id,
            "telegram_username": telegram_username,
            "chat_id": chat_id,
            "language": language,
            "country": country,
        }

        return await self.request(
            "POST",
            "api/entities/telegram/user",
            json=payload,
        )

    async def update_telegram_user_language(
        self,
        telegram_id: int,
        chat_id: int,
        language: str,
        country: str,
    ) -> dict[str, Any]:

        return await self.request(
            "PATCH",
            f"api/entities/telegram/user/{telegram_id}",
            json={"chat_id": chat_id, "language": language, "country": country},
        )

    async def upsert_telegram_user(
        self,
        update,
        chat_id: int,
        language: str,
        country: str,
    ) -> dict[str, Any]:

        telegram_id = update.effective_user.id
        telegram_username = self._build_username(update)
        chat_id = update.effective_chat.id

        existing = await self.get_telegram_user(telegram_id)

        if existing is None:
            return await self.create_telegram_user(
                telegram_id=telegram_id,
                telegram_username=telegram_username,
                chat_id=update.effective_chat.id,
                language=language,
                country=country,
            )

        return await self.update_telegram_user_language(
            telegram_id=telegram_id,
            chat_id=chat_id,
            language=language,
            country=country,
        )

    async def resolve_locale_with_fallback(self, update, context) -> tuple[str, str]:
        lang = context.user_data.get("lang")
        country = context.user_data.get("country")

        if lang and country:
            return lang, country

        backend_user = await self.get_telegram_user(update.effective_user.id)

        if backend_user:
            if not lang:
                lang = backend_user.get("language")
            if not country:
                country = backend_user.get("country")

        if not lang:
            lang = "en"
        if not country:
            country = "US"

        context.user_data["lang"] = lang
        context.user_data["country"] = country

        return lang, country