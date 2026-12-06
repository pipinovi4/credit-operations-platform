# backend/app/services/rabbitmq/types.py

from enum import StrEnum


class RabbitMQExchange(StrEnum):
    telegram_notifications = "telegram.notifications.exchange"
    telegram_notifications_retry = "telegram.notifications.retry.exchange"
    telegram_notifications_dead = "telegram.notifications.dead.exchange"


class RabbitMQQueue(StrEnum):
    telegram_notifications = "telegram.notifications"
    telegram_notifications_retry = "telegram.notifications.retry"
    telegram_notifications_dead = "telegram.notifications.dead"


class RabbitMQRoutingKey(StrEnum):
    telegram_notifications = "telegram.notifications"
    telegram_notifications_retry = "telegram.notifications.retry"
    telegram_notifications_dead = "telegram.notifications.dead"


__all__ = [
    "RabbitMQExchange",
    "RabbitMQQueue",
    "RabbitMQRoutingKey",
]