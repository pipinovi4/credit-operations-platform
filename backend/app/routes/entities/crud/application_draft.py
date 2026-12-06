from __future__ import annotations

from typing import Coroutine

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_async_db
from app.schemas.entities.applications.application_draft_schema import (
    ApplicationDraftCreate,
    ApplicationDraftUpdate,
    ApplicationDraftUpsert,
    ApplicationDraftOut,
)
from app.services.entities.application_draft import ApplicationDraftService

router = APIRouter(
    prefix="/application-draft",
    tags=["Application Draft"],
)


@router.get(
    "/{telegram_id}",
    response_model=ApplicationDraftOut,
    status_code=status.HTTP_200_OK,
)
async def get_application_draft_by_telegram_id(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
) -> ApplicationDraftOut:
    service = ApplicationDraftService(db)
    draft = await service.get_by_telegram_id(telegram_id)

    if not draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ApplicationDraft not found",
        )

    return ApplicationDraftOut.model_validate(draft)


@router.get(
    "/{telegram_id}/exists",
    status_code=status.HTTP_200_OK,
)
async def application_draft_exists(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
) -> dict[str, bool]:
    service = ApplicationDraftService(db)
    exists = await service.exists_by_telegram_id(telegram_id)
    return {"exists": exists}


@router.post(
    "",
    response_model=ApplicationDraftOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_application_draft(
    payload: ApplicationDraftCreate,
    db: AsyncSession = Depends(get_async_db),
) -> ApplicationDraftOut:
    service = ApplicationDraftService(db)
    return ApplicationDraftOut.model_validate(await service.create(payload))


@router.post(
    "/upsert",
    response_model=ApplicationDraftOut,
    status_code=status.HTTP_200_OK,
)
async def upsert_application_draft(
    payload: ApplicationDraftUpsert,
    db: AsyncSession = Depends(get_async_db),
) -> ApplicationDraftOut:
    service = ApplicationDraftService(db)
    return ApplicationDraftOut.model_validate(await service.upsert(payload))


@router.patch(
    "/{telegram_id}",
    response_model=ApplicationDraftOut,
    status_code=status.HTTP_200_OK,
)
async def update_application_draft_by_telegram_id(
    telegram_id: int,
    payload: ApplicationDraftUpdate,
    db: AsyncSession = Depends(get_async_db),
) -> ApplicationDraftOut:
    service = ApplicationDraftService(db)
    draft = await service.update_by_telegram_id(telegram_id, payload)

    if not draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ApplicationDraft not found",
        )

    return ApplicationDraftOut.model_validate(draft)


@router.delete(
    "/{telegram_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def soft_delete_application_draft_by_telegram_id(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
) -> Response:
    service = ApplicationDraftService(db)
    deleted = await service.soft_delete_by_telegram_id(telegram_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ApplicationDraft not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{telegram_id}/restore",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def restore_application_draft_by_telegram_id(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
):
    service = ApplicationDraftService(db)
    draft = await service.restore_by_telegram_id(telegram_id)

    if not draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ApplicationDraft not found",
        )