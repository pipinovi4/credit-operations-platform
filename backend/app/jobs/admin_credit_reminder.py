# app/jobs/admin_credit_reminder.py

import asyncio
import traceback
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from db.session import AsyncSessionLocal
from app.models.entities.credits.credit_reminder import (
    CreditReminder,
    ReminderStatus as CreditReminderStatus,
)
from app.models.entities.credits.credit import Credit
from app.services.auth.email_mailgun import EmailMailgunService
from app.services.auth.email_verification import EmailVerificationService


async def process_credit_reminders_once() -> dict[str, int]:
    result = {
        "found": 0,
        "sent": 0,
        "failed": 0,
        "skipped": 0,
    }

    async with AsyncSessionLocal() as db:
        mailgun = EmailMailgunService()
        email_service = EmailVerificationService(db=db, mailgun=mailgun)

        now = datetime.now(timezone.utc)

        stmt = (
            select(CreditReminder)
            .options(
                selectinload(CreditReminder.creator),
                selectinload(CreditReminder.credit).selectinload(Credit.application),
            )
            .where(
                CreditReminder.status == CreditReminderStatus.NEW,
                CreditReminder.remind_at.is_not(None),
                CreditReminder.remind_at <= now,
            )
            .order_by(CreditReminder.remind_at.asc())
            .limit(50)
            .with_for_update(skip_locked=True)
        )

        query_result = await db.execute(stmt)
        reminders = query_result.scalars().all()

        result["found"] = len(reminders)

        for reminder in reminders:
            try:
                if not reminder.creator or not reminder.creator.email:
                    reminder.status = CreditReminderStatus.OVERDUE
                    result["skipped"] += 1
                    continue

                if not reminder.credit:
                    reminder.status = CreditReminderStatus.OVERDUE
                    result["skipped"] += 1
                    continue

                reminder.status = CreditReminderStatus.IN_PROGRESS
                await db.flush()

                credit_full_name = getattr(reminder.credit, "full_name", None)

                if not credit_full_name:
                    credit_full_name = str(reminder.credit_id)

                print(
                    f"Sending reminder id={reminder.id} "
                    f"to={reminder.creator.email} "
                    f"credit_full_name={credit_full_name}",
                    flush=True,
                )

                await email_service.send_credit_reminder(
                    email=reminder.creator.email,
                    credit_full_name=credit_full_name,
                    remind_at=reminder.remind_at.strftime("%d.%m.%Y, %H:%M"),
                    comment=reminder.comment,
                )

                reminder.status = CreditReminderStatus.DONE
                result["sent"] += 1

            except Exception as e:
                print(
                    f"Credit reminder failed: id={reminder.id}, "
                    f"type={type(e).__name__}, error={e}",
                    flush=True,
                )
                traceback.print_exc()

                reminder.status = CreditReminderStatus.OVERDUE
                result["failed"] += 1

        await db.commit()

    return result


if __name__ == "__main__":
    print(asyncio.run(process_credit_reminders_once()))