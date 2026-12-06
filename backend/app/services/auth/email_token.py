from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities.auth.email_verification import EmailToken
from app.types.auth.email_token_type import EmailTokenType


class EmailTokenService:
    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def hash_token(raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode()).hexdigest()

    async def create(
        self,
        *,
        email: str,
        type: EmailTokenType,
        raw_token: Optional[str] = None,
        user_id: Optional[UUID] = None,
        meta: Optional[dict] = None,
        ttl_minutes: int = 10,
    ) -> str:
        token_value = raw_token or secrets.token_urlsafe(32)
        token_hash = self.hash_token(token_value)

        stmt = select(EmailToken).where(
            EmailToken.email == email,
            EmailToken.type == type,
            EmailToken.is_used.is_(False),
        )
        result = await self.db.execute(stmt)
        existing_tokens = result.scalars().all()

        for token in existing_tokens:
            token.is_used = True
            token.used_at = datetime.now(timezone.utc)
            self.db.add(token)

        record = EmailToken(
            email=email,
            user_id=user_id,
            token_hash=token_hash,
            type=type,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes),
            meta=meta,
        )

        self.db.add(record)
        await self.db.flush()

        return token_value

    async def verify(
        self,
        code: str,
        email: str,
        type: EmailTokenType,
    ) -> EmailToken:
        stmt = select(EmailToken).where(
            EmailToken.email == email,
            EmailToken.type == type,
            EmailToken.is_used.is_(False),
        ).order_by(EmailToken.created_at.desc())

        result = await self.db.execute(stmt)
        record = result.scalars().first()

        if not record:
            raise ValueError("The code was not found or has already been used.")

        if record.expires_at < datetime.now(timezone.utc):
            raise ValueError("The code has expired.")

        if record.attempts >= record.max_attempts:
            raise ValueError("Too many attempts.")

        record.attempts += 1
        self.db.add(record)
        await self.db.flush()

        incoming_hash = self.hash_token(code)
        if incoming_hash != record.token_hash:
            raise ValueError("Invalid code.")

        return record

    async def consume(self, record: EmailToken) -> None:
        record.is_used = True
        record.used_at = datetime.now(timezone.utc)
        self.db.add(record)
        await self.db.flush()