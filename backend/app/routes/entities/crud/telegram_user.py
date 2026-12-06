from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_204_NO_CONTENT

from app.schemas.entities.integrations.telegram_user_schema import (
    TelegramUserShort,
    TelegramUserCreate,
    TelegramUserUpdate,
)
from app.services.entities.telegram_user.telegram_user_service import TelegramUserService
from db.session import get_async_db

router = APIRouter(prefix="/telegram", tags=["Telegram", "Refresh"])


@router.get("/user/{telegram_id}", response_model=TelegramUserShort)
async def telegram_user(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
) -> TelegramUserShort:
    service = TelegramUserService(db)
    return await service.get_telegram_user_by_telegram_id(telegram_id)


@router.post("/user", response_model=TelegramUserShort)
async def create_telegram_user(
    payload: TelegramUserCreate,
    db: AsyncSession = Depends(get_async_db),
) -> TelegramUserShort:
    service = TelegramUserService(db)
    return await service.create_telegram_user(payload)


@router.patch("/user/{telegram_id}", response_model=TelegramUserShort)
async def update_telegram_user(
    telegram_id: int,
    payload: TelegramUserUpdate,
    db: AsyncSession = Depends(get_async_db),
) -> TelegramUserShort:
    service = TelegramUserService(db)
    return await service.update_telegram_user(telegram_id, payload)


@router.patch("/user/{telegram_id}/soft-delete", status_code=HTTP_204_NO_CONTENT)
async def soft_delete_telegram_user(
    telegram_id: int,
    db: AsyncSession = Depends(get_async_db),
):
    service = TelegramUserService(db)
    await service.soft_delete_telegram_user_by_telegram_id(telegram_id)