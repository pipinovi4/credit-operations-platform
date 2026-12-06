import uuid
from uuid import UUID

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from app.models.mixins import SoftDeleteMixin, TimeStampMixin
from db.session import Base


class TelegramUser(Base, TimeStampMixin, SoftDeleteMixin):
    __tablename__ = "telegram_user"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        index=True,
        nullable=False,
    )

    telegram_username: Mapped[str] = mapped_column(
        String, unique=True, index=True, nullable=False
    )

    chat_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        index=True,
        nullable=True,
    )

    language: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    country: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )