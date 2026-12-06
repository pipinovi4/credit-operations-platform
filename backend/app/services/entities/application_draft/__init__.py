from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities.applications.application_draft import ApplicationDraft
from app.schemas.entities.applications.application_draft_schema import (
    ApplicationDraftCreate,
    ApplicationDraftUpdate,
    ApplicationDraftUpsert,
)


class ApplicationDraftService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_telegram_id(self, telegram_id: int) -> ApplicationDraft | None:
        stmt = select(ApplicationDraft).where(
            ApplicationDraft.telegram_id == telegram_id,
            ApplicationDraft.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def exists_by_telegram_id(self, telegram_id: int) -> bool:
        draft = await self.get_by_telegram_id(telegram_id)
        return draft is not None

    async def create(self, payload: ApplicationDraftCreate) -> ApplicationDraft:
        obj = ApplicationDraft(**payload.model_dump())
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def upsert(self, payload: ApplicationDraftUpsert) -> ApplicationDraft:
        stmt = select(ApplicationDraft).where(
            ApplicationDraft.telegram_id == payload.telegram_id
        )
        result = await self.db.execute(stmt)
        obj = result.scalar_one_or_none()

        if obj is None:
            obj = ApplicationDraft(**payload.model_dump())
            self.db.add(obj)
        else:
            for key, value in payload.model_dump().items():
                setattr(obj, key, value)
            obj.is_deleted = False
            obj.deleted_at = None

        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def update_by_telegram_id(
        self,
        telegram_id: int,
        payload: ApplicationDraftUpdate,
    ) -> ApplicationDraft | None:
        obj = await self.get_by_telegram_id(telegram_id)
        if obj is None:
            return None

        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(obj, key, value)

        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def soft_delete_by_telegram_id(self, telegram_id: int) -> bool:
        obj = await self.get_by_telegram_id(telegram_id)
        if obj is None:
            return False

        obj.is_deleted = True
        await self.db.commit()
        return True

    async def restore_by_telegram_id(self, telegram_id: int) -> ApplicationDraft | None:
        stmt = select(ApplicationDraft).where(
            ApplicationDraft.telegram_id == telegram_id
        )
        result = await self.db.execute(stmt)
        obj = result.scalar_one_or_none()

        if obj is None:
            return None

        obj.is_deleted = False
        obj.deleted_at = None

        await self.db.commit()
        await self.db.refresh(obj)
        return obj