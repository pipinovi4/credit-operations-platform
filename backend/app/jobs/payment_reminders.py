# backend/app/jobs/payment_reminders.py

from datetime import date, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Application
from app.models.entities.credits.credit import Credit
from app.models.entities.credits.credit_payment_item import CreditPaymentItem
from app.models.entities.integrations.telegram_user import TelegramUser
from app.models.logs.notification_log import NotificationStatus, NotificationType
from app.schemas.logs.notification_log_schema import NotificationLogCreate
from app.services.logs.notification_log_service import NotificationLogService
from app.services.rabbitmq import (
    RabbitMQExchange,
    RabbitMQProducer,
    RabbitMQRoutingKey,
)


def build_payment_reminder_dedupe_key(
    *,
    payment_item_id: Any,
    days_left: int,
) -> str:
    return f"payment_reminder:{payment_item_id}:{days_left}"


def build_payment_reminder_payload(
    *,
    log_id: UUID,
    telegram_user_id: int,
    credit_id: UUID,
    payment_item_id: UUID,
    bank_name: str,
    amount: Any,
    payment_date: date,
    days_left: int,
    language_code: str | None = None,
    full_name: str | None = None,
) -> dict[str, Any]:
    return {
        "type": "payment_reminder",
        "log_id": str(log_id),
        "telegram_user_id": telegram_user_id,
        "credit_id": str(credit_id),
        "payment_item_id": str(payment_item_id),
        "bank_name": bank_name,
        "amount": amount,
        "payment_date": payment_date.isoformat(),
        "days_left": days_left,
        "language_code": language_code,
        "full_name": full_name,
    }


async def enqueue_payment_reminders(session: AsyncSession) -> dict[str, int]:
    today = date.today()

    targets: list[tuple[date, int]] = [
        (today + timedelta(days=3), 3),
        (today + timedelta(days=1), 1),
    ]

    result = {
        "found": 0,
        "queued": 0,
        "skipped": 0,
        "without_telegram": 0,
        "publish_failed": 0,
    }

    for target_date, days_left in targets:
        stmt = (
            select(
                CreditPaymentItem.id.label("payment_item_id"),
                CreditPaymentItem.credit_id.label("credit_id"),
                CreditPaymentItem.bank_name.label("bank_name"),
                CreditPaymentItem.bank_monthly_payment.label("amount"),
                CreditPaymentItem.bank_payment_date.label("payment_date"),

                Application.data["full_name"].label("full_name"),
                Application.id.label("application_id"),
                Application.telegram_id.label("application_telegram_user_id"),

                TelegramUser.telegram_id.label("telegram_user_id"),
                TelegramUser.language.label("language_code"),
            )
            .join(Credit, Credit.id == CreditPaymentItem.credit_id)
            .join(Application, Application.id == Credit.application_id)
            .join(TelegramUser, TelegramUser.telegram_id == Application.telegram_id)
            .where(CreditPaymentItem.bank_payment_date == target_date)
        )

        rows = (await session.execute(stmt)).mappings().all()
        await session.commit()
        
        for row in rows:
            result["found"] += 1

            telegram_user_id = row["telegram_user_id"]

            if not telegram_user_id:
                result["without_telegram"] += 1
                result["skipped"] += 1
                continue

            payment_item_id = row["payment_item_id"]
            credit_id = row["credit_id"]

            dedupe_key = build_payment_reminder_dedupe_key(
                payment_item_id=payment_item_id,
                days_left=days_left,
            )

            async with session.begin():
                log, created = await NotificationLogService.create_notification_log_if_not_exists(
                    session=session,
                    data=NotificationLogCreate(
                        notification_type=NotificationType.payment_reminder,
                        status=NotificationStatus.pending,
                        telegram_user_id=telegram_user_id,
                        credit_id=credit_id,
                        payment_item_id=payment_item_id,
                        days_left=days_left,
                        dedupe_key=dedupe_key,
                    ),
                )

            if not created:
                result["skipped"] += 1
                continue

            payload = build_payment_reminder_payload(
                log_id=log.id,
                telegram_user_id=telegram_user_id,
                credit_id=credit_id,
                payment_item_id=payment_item_id,
                bank_name=row["bank_name"],
                amount=row["amount"],
                payment_date=row["payment_date"],
                days_left=days_left,
                language_code=row["language_code"],
                full_name=row["full_name"],
            )

            try:
                await RabbitMQProducer.publish_json(
                    exchange_name=RabbitMQExchange.telegram_notifications,
                    routing_key=RabbitMQRoutingKey.telegram_notifications,
                    payload=payload,
                )

                async with session.begin():
                    await NotificationLogService.mark_notification_queued(
                        session=session,
                        log_id=log.id,
                    )

                result["queued"] += 1

            except Exception as e:
                async with session.begin():
                    await NotificationLogService.mark_notification_failed(
                        session=session,
                        log_id=log.id,
                        error_message=str(e),
                    )

                result["publish_failed"] += 1
                result["skipped"] += 1

    return result