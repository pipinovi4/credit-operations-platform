# backend/app/models/entities/notification_log.py

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    BigInteger
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models import UUIDMixin
from db.session import Base
from app.types.logs.notification_log import NotificationStatus, NotificationType


class NotificationLog(Base, UUIDMixin):
    __tablename__ = "notification_logs"

    notification_type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType, name="notification_type"),
        nullable=False,
    )

    status: Mapped[NotificationStatus] = mapped_column(
        Enum(NotificationStatus, name="notification_status"),
        nullable=False,
        default=NotificationStatus.queued,
    )

    telegram_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    
    credit_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("credits.id", ondelete="SET NULL"),
        nullable=True,
    )

    payment_item_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("credit_payment_items.id", ondelete="SET NULL"),
        nullable=True,
    )

    days_left: Mapped[int | None] = mapped_column(Integer, nullable=True)

    dedupe_key: Mapped[str] = mapped_column(String(255), nullable=False)

    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    queued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    failed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "dedupe_key",
            name="uq_notification_logs_dedupe_key",
        ),
        Index("ix_notification_logs_status", "status"),
        Index("ix_notification_logs_telegram_user_id", "telegram_user_id"),
        Index("ix_notification_logs_payment_item_id", "payment_item_id"),
    )