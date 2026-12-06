# bot/rabbitmq/producer.py

import json
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

import aio_pika


class RabbitMQBotProducer:
    @staticmethod
    def _json_default(value: Any) -> str | float:
        if isinstance(value, UUID):
            return str(value)

        if isinstance(value, Decimal):
            return float(value)

        if isinstance(value, (datetime, date)):
            return value.isoformat()

        return str(value)

    @classmethod
    async def publish_json(
        cls,
        *,
        channel: aio_pika.RobustChannel,
        exchange_name: str,
        routing_key: str,
        payload: dict[str, Any],
        headers: dict[str, Any] | None = None,
    ) -> None:
        exchange = await channel.get_exchange(exchange_name)

        message = aio_pika.Message(
            body=json.dumps(payload, default=cls._json_default).encode("utf-8"),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            content_type="application/json",
            headers=headers or {},
        )

        await exchange.publish(
            message,
            routing_key=routing_key,
        )