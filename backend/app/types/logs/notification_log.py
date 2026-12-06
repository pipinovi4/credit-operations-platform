from enum import Enum


class NotificationType(str, Enum):
    payment_reminder = "payment_reminder"


class NotificationStatus(str, Enum):
    pending = "pending"
    queued = "queued"
    sent = "sent"
    failed = "failed"
    skipped = "skipped"
