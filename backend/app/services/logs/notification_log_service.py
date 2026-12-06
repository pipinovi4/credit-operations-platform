# backend/app/services/logs/notification_log_service.py

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.logs.notification_log import (
    NotificationLog,
    NotificationStatus,
)
from app.schemas.logs.notification_log_schema import NotificationLogCreate


class NotificationLogService:
    @staticmethod
    async def create_notification_log_if_not_exists(
        session: AsyncSession,
        data: NotificationLogCreate,
    ) -> tuple[NotificationLog, bool]:
        """
        Returns:
            (log, created)

            created=True  -> new log was created
            created=False -> log with same dedupe_key already exists
        """

        stmt = (
            insert(NotificationLog)
            .values(
                notification_type=data.notification_type,
                status=data.status,
                telegram_user_id=data.telegram_user_id,
                credit_id=data.credit_id,
                payment_item_id=data.payment_item_id,
                days_left=data.days_left,
                dedupe_key=data.dedupe_key,
            )
            .on_conflict_do_nothing(
                index_elements=["dedupe_key"],
            )
            .returning(NotificationLog.id)
        )

        inserted_id = await session.scalar(stmt)

        if inserted_id is not None:
            log = await session.get(NotificationLog, inserted_id)

            if log is None:
                raise RuntimeError("NotificationLog was inserted but not found")

            return log, True

        existing = await session.scalar(
            select(NotificationLog).where(
                NotificationLog.dedupe_key == data.dedupe_key
            )
        )

        if existing is None:
            raise RuntimeError(
                "NotificationLog conflict happened, but existing log was not found"
            )

        return existing, False

    @staticmethod
    async def get_by_id(
        session: AsyncSession,
        log_id: uuid.UUID,
    ) -> NotificationLog | None:
        return await session.get(NotificationLog, log_id)

    @staticmethod
    async def change_status(
        session: AsyncSession,
        log_id: uuid.UUID,
        status: NotificationStatus,
        error_message: str | None = None,
    ) -> NotificationLog | None:
        log = await session.get(NotificationLog, log_id)

        if log is None:
            return None

        now = datetime.now(timezone.utc)

        log.status = status
        log.error_message = error_message

        if status == NotificationStatus.pending:
            log.sent_at = None
            log.failed_at = None

        elif status == NotificationStatus.queued:
            log.sent_at = None
            log.failed_at = None

        elif status == NotificationStatus.sent:
            log.sent_at = now
            log.failed_at = None
            log.error_message = None

        elif status == NotificationStatus.failed:
            log.failed_at = now

        elif status == NotificationStatus.skipped:
            log.failed_at = None

        await session.flush()
        return log

    @staticmethod
    async def mark_notification_queued(
        session: AsyncSession,
        log_id: uuid.UUID,
    ) -> NotificationLog | None:
        return await NotificationLogService.change_status(
            session=session,
            log_id=log_id,
            status=NotificationStatus.queued,
        )

    @staticmethod
    async def mark_notification_sent(
        session: AsyncSession,
        log_id: uuid.UUID,
    ) -> NotificationLog | None:
        return await NotificationLogService.change_status(
            session=session,
            log_id=log_id,
            status=NotificationStatus.sent,
        )

    @staticmethod
    async def mark_notification_failed(
        session: AsyncSession,
        log_id: uuid.UUID,
        error_message: str | None = None,
    ) -> NotificationLog | None:
        return await NotificationLogService.change_status(
            session=session,
            log_id=log_id,
            status=NotificationStatus.failed,
            error_message=error_message,
        )

    @staticmethod
    async def mark_notification_skipped(
        session: AsyncSession,
        log_id: uuid.UUID,
        reason: str | None = None,
    ) -> NotificationLog | None:
        return await NotificationLogService.change_status(
            session=session,
            log_id=log_id,
            status=NotificationStatus.skipped,
            error_message=reason,
        )

    @staticmethod
    async def set_error_message(
        session: AsyncSession,
        log_id: uuid.UUID,
        error_message: str | None,
    ) -> NotificationLog | None:
        log = await session.get(NotificationLog, log_id)

        if log is None:
            return None

        log.error_message = error_message
        await session.flush()

        return log