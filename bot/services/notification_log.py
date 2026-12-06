# bot/services/notification_log.py

import uuid

import asyncpg


class NotificationLogService:
    def __init__(self, pool: asyncpg.Pool):
        self.pool = pool

    async def mark_sent(self, log_id: str) -> None:
        await self.pool.execute(
            """
            update notification_logs
            set
                status = 'sent',
                sent_at = now(),
                failed_at = null,
                error_message = null
            where id = $1
            """,
            uuid.UUID(log_id),
        )

    async def mark_failed(self, log_id: str, error_message: str | None = None) -> None:
        await self.pool.execute(
            """
            update notification_logs
            set
                status = 'failed',
                failed_at = now(),
                error_message = $2
            where id = $1
            """,
            uuid.UUID(log_id),
            error_message,
        )

    async def mark_skipped(self, log_id: str, reason: str | None = None) -> None:
        await self.pool.execute(
            """
            update notification_logs
            set
                status = 'skipped',
                failed_at = null,
                error_message = $2
            where id = $1
            """,
            uuid.UUID(log_id),
            reason,
        )