from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_async_db
from app.dependencies.auth import get_current_admin_id

from app.schemas.entities.credits.credit_reminder import (
    CreditReminderOut,
    CreditReminderUpsertIn,
    CreditReminderUpdateStatusIn,
)
from app.services.entities.credit.credit_reminder import CreditReminderService


router = APIRouter(
    prefix="/credits/reminders",
    tags=["credit-reminders"],
)


@router.get(
    "/{credit_id}/my",
    response_model=CreditReminderOut | None,
)
async def get_my_credit_reminder(
    credit_id: UUID,
    admin_id: UUID = Depends(get_current_admin_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditReminderService(db)

    reminder = await service.get_my_reminder(
        credit_id=credit_id,
        user_id=admin_id,
    )

    return (
        CreditReminderOut.model_validate(reminder)
        if reminder is not None
        else None
    )


@router.put(
    "/{credit_id}/my",
    response_model=CreditReminderOut,
)
async def upsert_my_credit_reminder(
    credit_id: UUID,
    data: CreditReminderUpsertIn,
    admin_id: UUID = Depends(get_current_admin_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditReminderService(db)

    reminder = await service.upsert_my_reminder(
        credit_id=credit_id,
        user_id=admin_id,
        data=data,
    )

    return CreditReminderOut.model_validate(reminder)


@router.patch(
    "/{credit_id}/my/status",
    response_model=CreditReminderOut,
)
async def update_my_credit_reminder_status(
    credit_id: UUID,
    data: CreditReminderUpdateStatusIn,
    admin_id: UUID = Depends(get_current_admin_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditReminderService(db)

    reminder = await service.set_my_reminder_status(
        credit_id=credit_id,
        user_id=admin_id,
        status_value=data.status,
    )

    return CreditReminderOut.model_validate(reminder)


@router.patch(
    "/{credit_id}/my/done",
    response_model=CreditReminderOut,
)
async def mark_my_credit_reminder_done(
    credit_id: UUID,
    admin_id: UUID = Depends(get_current_admin_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditReminderService(db)

    reminder = await service.mark_my_reminder_done(
        credit_id=credit_id,
        user_id=admin_id,
    )

    return CreditReminderOut.model_validate(reminder)


@router.delete(
    "/{credit_id}/my",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_my_credit_reminder(
    credit_id: UUID,
    admin_id: UUID = Depends(get_current_admin_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditReminderService(db)

    await service.delete_my_reminder(
        credit_id=credit_id,
        user_id=admin_id,
    )

    return None