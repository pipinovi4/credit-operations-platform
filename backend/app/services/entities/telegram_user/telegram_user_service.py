from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities.integrations.telegram_user import TelegramUser
from app.schemas.entities.integrations.telegram_user_schema import (
    TelegramUserShort,
    TelegramUserCreate,
    TelegramUserUpdate,
)
from app.utils.decorators import handle_exceptions


class TelegramUserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    @handle_exceptions()
    async def get_telegram_user_by_id(self, telegram_user_id: UUID) -> TelegramUserShort:
        stmt = select(TelegramUser).where(
            TelegramUser.id == telegram_user_id,
            TelegramUser.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        telegram_user = result.scalar_one_or_none()

        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        return TelegramUserShort.model_validate(telegram_user)

    @handle_exceptions()
    async def get_telegram_user_by_telegram_id(self, telegram_id: int) -> TelegramUserShort:
        stmt = select(TelegramUser).where(
            TelegramUser.telegram_id == telegram_id,
            TelegramUser.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        telegram_user = result.scalar_one_or_none()

        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        return TelegramUserShort.model_validate(telegram_user)

    @handle_exceptions()
    async def get_telegram_user_by_telegram_username(self, telegram_username: str) -> TelegramUserShort:
        stmt = select(TelegramUser).where(
            TelegramUser.telegram_username == telegram_username,
            TelegramUser.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        telegram_user = result.scalar_one_or_none()

        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        return TelegramUserShort.model_validate(telegram_user)

    @handle_exceptions()
    async def create_telegram_user(self, payload: TelegramUserCreate) -> TelegramUserShort:
        telegram_user = TelegramUser(**payload.model_dump())
        self.db.add(telegram_user)
        await self.db.commit()
        await self.db.refresh(telegram_user)
        return TelegramUserShort.model_validate(telegram_user)

    @handle_exceptions()
    async def update_telegram_user(self, telegram_id: int, payload: TelegramUserUpdate) -> TelegramUserShort:
        stmt = select(TelegramUser).where(
            TelegramUser.telegram_id == telegram_id,
            TelegramUser.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        telegram_user = result.scalar_one_or_none()

        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(telegram_user, k, v)

        await self.db.commit()
        await self.db.refresh(telegram_user)
        return TelegramUserShort.model_validate(telegram_user)

    @handle_exceptions()
    async def delete_telegram_user_by_id(self, user_id: UUID) -> None:
        telegram_user = await self.db.get(TelegramUser, user_id)
        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        telegram_user.is_deleted = True
        await self.db.commit()

    @handle_exceptions()
    async def soft_delete_telegram_user_by_telegram_id(self, telegram_id: int) -> None:
        stmt = select(TelegramUser).where(
            TelegramUser.telegram_id == telegram_id,
            TelegramUser.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        telegram_user = result.scalar_one_or_none()

        if not telegram_user:
            raise HTTPException(status_code=404, detail="TelegramUser not found")

        telegram_user.is_deleted = True
        await self.db.commit()