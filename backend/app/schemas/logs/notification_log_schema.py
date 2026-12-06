import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict

from app.types.logs.notification_log import NotificationStatus, NotificationType


class NotificationLogBase(BaseModel):
    notification_type: NotificationType
    telegram_user_id: int

    credit_id: uuid.UUID | None = None
    payment_item_id: uuid.UUID | None = None
    days_left: int | None = None

    dedupe_key: str


class NotificationLogCreate(NotificationLogBase):
    status: NotificationStatus = NotificationStatus.queued


class NotificationLogUpdate(BaseModel):
    status: NotificationStatus | None = None
    error_message: str | None = None
    sent_at: datetime | None = None
    failed_at: datetime | None = None


class NotificationLogOut(NotificationLogBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: NotificationStatus
    error_message: str | None = None

    queued_at: datetime
    sent_at: datetime | None = None
    failed_at: datetime | None = None