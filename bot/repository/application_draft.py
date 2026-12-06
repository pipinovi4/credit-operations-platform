from __future__ import annotations

from typing import Any
import httpx

from .base import BaseAPI


class ApplicationDraftRepository(BaseAPI):
    async def get_application_draft(self, telegram_id: int) -> dict[str, Any] | None:
        try:
            return await self.request(
                "GET",
                f"api/entities/application-draft/{telegram_id}",
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    async def application_draft_exists(self, telegram_id: int) -> bool:
        data = await self.request(
            "GET",
            f"api/entities/application-draft/{telegram_id}/exists",
        )
        return bool(data.get("exists"))

    async def create_application_draft(
        self,
        telegram_id: int,
        lang: str = "en",
        country: str = "US",
        panel_mode: str = "progress",
        current_step: str | None = None,
        current_index: int = 0,
        data: dict[str, Any] | None = None,
        queue_state: dict[str, Any] | None = None,
        ui_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload = {
            "telegram_id": telegram_id,
            "lang": lang,
            "country": country,
            "panel_mode": panel_mode,
            "current_step": current_step,
            "current_index": current_index,
            "data": data or {},
            "queue_state": queue_state or {},
            "ui_state": ui_state or {},
        }

        return await self.request(
            "POST",
            "api/entities/application-draft",
            json=payload,
        )

    async def upsert_application_draft(
        self,
        telegram_id: int,
        lang: str = "en",
        country: str = "US",
        panel_mode: str = "progress",
        current_step: str | None = None,
        current_index: int = 0,
        data: dict[str, Any] | None = None,
        queue_state: dict[str, Any] | None = None,
        ui_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload = {
            "telegram_id": telegram_id,
            "lang": lang,
            "country": country,
            "panel_mode": panel_mode,
            "current_step": current_step,
            "current_index": current_index,
            "data": data or {},
            "queue_state": queue_state or {},
            "ui_state": ui_state or {},
        }

        return await self.request(
            "POST",
            "api/entities/application-draft/upsert",
            json=payload,
        )

    async def update_application_draft(
        self,
        telegram_id: int,
        *,
        lang: str | None = None,
        country: str | None = None,
        panel_mode: str | None = None,
        current_step: str | None = None,
        current_index: int | None = None,
        data: dict[str, Any] | None = None,
        queue_state: dict[str, Any] | None = None,
        ui_state: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        payload: dict[str, Any] = {}

        if lang is not None:
            payload["lang"] = lang
        if country is not None:
            payload["country"] = country
        if panel_mode is not None:
            payload["panel_mode"] = panel_mode
        if current_step is not None:
            payload["current_step"] = current_step
        if current_index is not None:
            payload["current_index"] = current_index
        if data is not None:
            payload["data"] = data
        if queue_state is not None:
            payload["queue_state"] = queue_state
        if ui_state is not None:
            payload["ui_state"] = ui_state

        try:
            return await self.request(
                "PATCH",
                f"api/entities/application-draft/{telegram_id}",
                json=payload,
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    async def delete_application_draft(self, telegram_id: int) -> bool:
        try:
            await self.request(
                "DELETE",
                f"api/entities/application-draft/{telegram_id}",
            )
            return True
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return False
            raise

    async def restore_application_draft(
        self, telegram_id: int
    ) -> dict[str, Any] | None:
        try:
            return await self.request(
                "POST",
                f"api/entities/application-draft/{telegram_id}/restore",
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise