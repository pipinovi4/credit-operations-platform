from datetime import datetime
from sqlalchemy import String, DateTime, Boolean, Column, Integer, Index
from sqlalchemy.dialects.postgresql import UUID, JSON

from app.models.mixins.uuid import UUIDMixin
from db.session import Base


class EmailToken(Base, UUIDMixin):
    __tablename__ = "email_tokens"

    email = Column(String, index=True, nullable=False)
    user_id = Column(UUID, nullable=True, index=True)

    token_hash = Column(String, nullable=False)

    type = Column(String, nullable=False, index=True)

    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=5)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime(timezone=True), nullable=True)

    meta = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_email_type", "email", "type"),
    )