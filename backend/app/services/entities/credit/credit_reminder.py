from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities.credits.credit import Credit
from app.models.entities.credits.credit_reminder import CreditReminder, ReminderStatus
from app.schemas.entities.credits.credit_reminder import CreditReminderUpsertIn


class CreditReminderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _ensure_credit_exists(self, credit_id: UUID) -> None:
        result = await self.db.execute(
            select(Credit.id)
            .where(Credit.id == credit_id)
            .limit(1)
        )

        if result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Credit not found",
            )

    async def get_my_reminder(
        self,
        credit_id: UUID,
        user_id: UUID,
    ) -> CreditReminder | None:
        result = await self.db.execute(
            select(CreditReminder)
            .where(
                CreditReminder.credit_id == credit_id,
                CreditReminder.created_by == user_id,
            )
        )

        return result.scalar_one_or_none()

    async def upsert_my_reminder(
        self,
        credit_id: UUID,
        user_id: UUID,
        data: CreditReminderUpsertIn,
    ) -> CreditReminder:
        await self._ensure_credit_exists(credit_id)

        reminder = await self.get_my_reminder(
            credit_id=credit_id,
            user_id=user_id,
        )

        if reminder is None:
            reminder = CreditReminder(
                credit_id=credit_id,
                created_by=user_id,
                remind_at=data.remind_at,
                comment=data.comment,
                status=ReminderStatus.NEW,
            )
            self.db.add(reminder)
        else:
            reminder.remind_at = data.remind_at
            reminder.comment = data.comment

            if reminder.status in {
                ReminderStatus.DONE,
                ReminderStatus.OVERDUE,
            }:
                reminder.status = ReminderStatus.NEW

        await self.db.commit()
        await self.db.refresh(reminder)

        return reminder

    async def set_my_reminder_status(
        self,
        credit_id: UUID,
        user_id: UUID,
        status_value: ReminderStatus,
    ) -> CreditReminder:
        reminder = await self.get_my_reminder(
            credit_id=credit_id,
            user_id=user_id,
        )

        if reminder is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reminder not found",
            )

        reminder.status = status_value

        await self.db.commit()
        await self.db.refresh(reminder)

        return reminder

    async def mark_my_reminder_done(
        self,
        credit_id: UUID,
        user_id: UUID,
    ) -> CreditReminder:
        return await self.set_my_reminder_status(
            credit_id=credit_id,
            user_id=user_id,
            status_value=ReminderStatus.DONE,
        )

    async def delete_my_reminder(
        self,
        credit_id: UUID,
        user_id: UUID,
    ) -> None:
        reminder = await self.get_my_reminder(
            credit_id=credit_id,
            user_id=user_id,
        )

        if reminder is None:
            return

        await self.db.delete(reminder)
        await self.db.commit()