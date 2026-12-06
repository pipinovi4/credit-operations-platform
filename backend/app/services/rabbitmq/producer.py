import json
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import aio_pika

from app.core.settings import settings


class RabbitMQProducer:
    @staticmethod
    def _json_default(value: Any) -> str | float:
        if isinstance(value, uuid.UUID):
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
            exchange_name: str,
            routing_key: str,
            payload: dict[str, Any],
    ) -> None:
        connection = await aio_pika.connect_robust(
            url=settings.RABBITMQ_URL,
        )

        async with connection:
            channel = await connection.channel()

            exchange = await channel.get_exchange(exchange_name)

            message = aio_pika.Message(
                body=json.dumps(payload, default=cls._json_default).encode(encoding="utf-8"),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                content_type="application/json",
            )

            await exchange.publish(message, routing_key=routing_key)
