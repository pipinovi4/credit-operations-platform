# bot/rabbitmq/consumer.py

import json
from typing import Any

import aio_pika
import asyncpg
from telegram import Bot
from telegram.constants import ParseMode
from telegram.error import BadRequest, Forbidden, NetworkError, RetryAfter, TelegramError, TimedOut

from core.logger import log
from rabbitmq.producer import RabbitMQBotProducer
from rabbitmq.types import RabbitMQExchange, RabbitMQQueue, RabbitMQRoutingKey
from services.notification_log import NotificationLogService


MAX_RETRY_COUNT = 3


class TelegramNotificationConsumer:
    def __init__(
        self,
        *,
        bot: Bot,
        rabbitmq_url: str,
        db_pool: asyncpg.Pool,
    ) -> None:
        self.bot = bot
        self.rabbitmq_url = rabbitmq_url
        self.log_service = NotificationLogService(db_pool)

        self._connection: aio_pika.RobustConnection | None = None
        self._channel: aio_pika.RobustChannel | None = None

    async def start(self) -> None:
        log.info("[RabbitMQ Consumer] Starting telegram notification consumer...")

        self._connection = await aio_pika.connect_robust(self.rabbitmq_url)
        self._channel = await self._connection.channel()

        await self._channel.set_qos(prefetch_count=10)

        # IMPORTANT:
        # get_queue does not recreate a queue with different arguments.
        # The queue is already created through definitions.json.
        queue = await self._channel.get_queue(
            RabbitMQQueue.telegram_notifications,
            ensure=True,
        )

        log.info("[RabbitMQ Consumer] Listening queue=%s", RabbitMQQueue.telegram_notifications)

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                await self._handle_message(message=message, channel=self._channel)

    async def stop(self) -> None:
        log.info("[RabbitMQ Consumer] Stopping...")

        if self._channel and not self._channel.is_closed:
            await self._channel.close()

        if self._connection and not self._connection.is_closed:
            await self._connection.close()

    async def _handle_message(
        self,
        *,
        message: aio_pika.IncomingMessage,
        channel: aio_pika.RobustChannel,
    ) -> None:
        try:
            payload = json.loads(message.body.decode("utf-8"))

            if payload.get("type") != "payment_reminder":
                await self._move_to_dead(
                    channel=channel,
                    message=message,
                    payload=payload,
                    reason=f"Unsupported message type: {payload.get('type')}",
                )
                return

            await self._handle_payment_reminder(payload)

            await message.ack()

        except RetryAfter as e:
            await self._retry_or_dead(
                channel=channel,
                message=message,
                reason=f"RetryAfter: retry_after={e.retry_after}",
            )

        except (TimedOut, NetworkError) as e:
            await self._retry_or_dead(
                channel=channel,
                message=message,
                reason=f"{type(e).__name__}: {e}",
            )

        except Forbidden as e:
            await self._fail_permanently(
                channel=channel,
                message=message,
                reason=f"Forbidden: {e}",
            )

        except BadRequest as e:
            await self._fail_permanently(
                channel=channel,
                message=message,
                reason=f"BadRequest: {e}",
            )

        except TelegramError as e:
            await self._retry_or_dead(
                channel=channel,
                message=message,
                reason=f"TelegramError: {e}",
            )

        except Exception as e:
            await self._retry_or_dead(
                channel=channel,
                message=message,
                reason=f"Unexpected error: {e}",
            )

    async def _handle_payment_reminder(self, payload: dict[str, Any]) -> None:
        log_id = payload["log_id"]
        telegram_user_id = payload["telegram_user_id"]

        text = self._build_payment_reminder_text(payload)

        await self.bot.send_message(
            chat_id=telegram_user_id,
            text=text,
            parse_mode=ParseMode.HTML,
        )

        await self.log_service.mark_sent(log_id)

        log.info(
            "[RabbitMQ Consumer] Payment reminder sent log_id=%s telegram_user_id=%s",
            log_id,
            telegram_user_id,
        )

    def _build_payment_reminder_text(self, payload: dict[str, Any]) -> str:
        days_left = payload.get("days_left")
        bank_name = payload.get("bank_name", "—")
        amount = payload.get("amount", "—")
        payment_date = payload.get("payment_date", "—")

        if days_left == 3:
            title = "⏳ Reminder: payment is due in 3 days"
        elif days_left == 1:
            title = "⚠️ Reminder: payment is due tomorrow"
        else:
            title = "🔔 Payment reminder"

        return (
            f"{title}\n\n"
            f"🏦 Bank: <b>{bank_name}</b>\n"
            f"💰 Amount: <b>{amount}</b>\n"
            f"📅 Payment date: <b>{payment_date}</b>"
        )

    async def _retry_or_dead(
        self,
        *,
        channel: aio_pika.RobustChannel,
        message: aio_pika.IncomingMessage,
        reason: str,
    ) -> None:
        payload = self._safe_payload(message)
        log_id = payload.get("log_id")

        headers = dict(message.headers or {})
        retry_count = int(headers.get("retry_count", 0))
        next_retry_count = retry_count + 1

        if next_retry_count > MAX_RETRY_COUNT:
            if log_id:
                await self.log_service.mark_failed(
                    log_id=log_id,
                    error_message=f"Max retries exceeded. Last error: {reason}",
                )

            await RabbitMQBotProducer.publish_json(
                channel=channel,
                exchange_name=RabbitMQExchange.telegram_notifications_dead,
                routing_key=RabbitMQRoutingKey.telegram_notifications_dead,
                payload=payload,
                headers={
                    **headers,
                    "retry_count": retry_count,
                    "dead_reason": reason,
                },
            )

            await message.ack()
            return

        await RabbitMQBotProducer.publish_json(
            channel=channel,
            exchange_name=RabbitMQExchange.telegram_notifications_retry,
            routing_key=RabbitMQRoutingKey.telegram_notifications_retry,
            payload=payload,
            headers={
                **headers,
                "retry_count": next_retry_count,
                "retry_reason": reason,
            },
        )

        await message.ack()

        log.warning(
            "[RabbitMQ Consumer] Message moved to retry retry_count=%s reason=%s",
            next_retry_count,
            reason,
        )

    async def _fail_permanently(
        self,
        *,
        channel: aio_pika.RobustChannel,
        message: aio_pika.IncomingMessage,
        reason: str,
    ) -> None:
        payload = self._safe_payload(message)
        log_id = payload.get("log_id")

        if log_id:
            await self.log_service.mark_skipped(
                log_id=log_id,
                reason=reason,
            )

        await RabbitMQBotProducer.publish_json(
            channel=channel,
            exchange_name=RabbitMQExchange.telegram_notifications_dead,
            routing_key=RabbitMQRoutingKey.telegram_notifications_dead,
            payload=payload,
            headers={
                **dict(message.headers or {}),
                "dead_reason": reason,
            },
        )

        await message.ack()

        log.warning("[RabbitMQ Consumer] Message moved to dead reason=%s", reason)

    async def _move_to_dead(
        self,
        *,
        channel: aio_pika.RobustChannel,
        message: aio_pika.IncomingMessage,
        payload: dict[str, Any],
        reason: str,
    ) -> None:
        log_id = payload.get("log_id")

        if log_id:
            await self.log_service.mark_failed(
                log_id=log_id,
                error_message=reason,
            )

        await RabbitMQBotProducer.publish_json(
            channel=channel,
            exchange_name=RabbitMQExchange.telegram_notifications_dead,
            routing_key=RabbitMQRoutingKey.telegram_notifications_dead,
            payload=payload,
            headers={
                **dict(message.headers or {}),
                "dead_reason": reason,
            },
        )

        await message.ack()

    @staticmethod
    def _safe_payload(message: aio_pika.IncomingMessage) -> dict[str, Any]:
        try:
            return json.loads(message.body.decode("utf-8"))
        except Exception:
            return {
                "type": "unknown",
                "raw_body": message.body.decode("utf-8", errors="replace"),
            }