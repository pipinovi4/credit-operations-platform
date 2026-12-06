from __future__ import annotations

from typing import Any

from repository.application_draft import ApplicationDraftRepository


async def get_application_draft(telegram_id: int) -> dict[str, Any] | None:
    repo = ApplicationDraftRepository()
    try:
        return await repo.get_application_draft(telegram_id)
    finally:
        await repo.close()


async def application_draft_exists(telegram_id: int) -> bool:
    repo = ApplicationDraftRepository()
    try:
        return await repo.application_draft_exists(telegram_id)
    finally:
        await repo.close()


async def create_application_draft(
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
    repo = ApplicationDraftRepository()
    try:
        return await repo.create_application_draft(
            telegram_id=telegram_id,
            lang=lang,
            country=country,
            panel_mode=panel_mode,
            current_step=current_step,
            current_index=current_index,
            data=data,
            queue_state=queue_state,
            ui_state=ui_state,
        )
    finally:
        await repo.close()

async def upsert_application_draft(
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
    repo = ApplicationDraftRepository()
    try:
        return await repo.upsert_application_draft(
            telegram_id=telegram_id,
            lang=lang,
            country=country,
            panel_mode=panel_mode,
            current_step=current_step,
            current_index=current_index,
            data=data,
            queue_state=queue_state,
            ui_state=ui_state,
        )
    finally:
        await repo.close()

async def update_application_draft(
    telegram_id: int,
    *,
    lang: str | None = None,
    country: str | None = None,
    panel_mode: str | None = None,
    current_step: str | None = None,
    current_index: int | None = None,
    data: dict[str, Any] | None = None,
    queue_state: dict[str, Any] | None = None,
    ui_state: dict[str, Any] | None = None
) -> dict[str, Any] | None:
    repo = ApplicationDraftRepository()
    try:
        return await repo.update_application_draft(
            telegram_id=telegram_id,
            lang=lang,
            country=country,
            panel_mode=panel_mode,
            current_step=current_step,
            current_index=current_index,
            data=data,
            queue_state=queue_state,
            ui_state=ui_state,
        )
    finally:
        await repo.close()


async def delete_application_draft(telegram_id: int) -> bool:
    repo = ApplicationDraftRepository()
    try:
        return await repo.delete_application_draft(telegram_id)
    finally:
        await repo.close()


async def restore_application_draft(telegram_id: int) -> dict[str, Any] | None:
    repo = ApplicationDraftRepository()
    try:
        return await repo.restore_application_draft(telegram_id)
    finally:
        await repo.close()