# app/services/email_verification_service.py

import random
from typing import Optional
from uuid import UUID
from pydantic import EmailStr

from app.core.settings import settings
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.auth.email_token import EmailTokenService
from app.services.auth.email_mailgun import EmailMailgunService
from app.types.auth.email_token_type import EmailTokenType
from app.types.auth.email_templates import EmailTemplates


class EmailVerificationService:
    def __init__(self, db: AsyncSession, mailgun: EmailMailgunService):
        self.token_service = EmailTokenService(db)
        self.mailgun = mailgun
        self.db = db

    @staticmethod
    def generate_code() -> str:
        return str(random.randint(100000, 999999))

    async def send_verification_code(
            self,
            *,
            email: str,
            user_id: Optional[UUID] = None,
    ):
        code = self.generate_code()

        await self.token_service.create(
            email=email,
            type=EmailTokenType.VERIFY_EMAIL,
            user_id=user_id,
            raw_token=code,
            ttl_minutes=10,
        )

        await self.mailgun.send_template(
            to=email,
            template=EmailTemplates.VERIFY_EMAIL.value,
            subject="Verification code",
            variables={"code": code},
            tag="verify-email",
        )

        await self.db.commit()

    async def send_change_email_code(
            self,
            *,
            email: str,
            user_id: UUID,
            old_email: str,
    ):
        code = self.generate_code()

        await self.token_service.create(
            email=email,
            type=EmailTokenType.CHANGE_EMAIL,
            user_id=user_id,
            meta={"old_email": old_email},
            raw_token=code,
            ttl_minutes=10,
        )

        await self.mailgun.send_template(
            to=email,
            template=EmailTemplates.CHANGE_EMAIL.value,
            subject="Verify new email",
            variables={"code": code},
            tag="change-email",
        )

        await self.db.commit()

    async def send_password_reset_link(
            self,
            *,
            email: str,
            user_id: UUID,
    ):
        raw_token = await self.token_service.create(
            email=email,
            type=EmailTokenType.PASSWORD_RESET,
            user_id=user_id,
            ttl_minutes=30,
        )

        reset_link = f"{settings.FRONTEND_URL}/reset-password?token={raw_token}"

        await self.mailgun.send_template(
            to=email,
            template=EmailTemplates.PASSWORD_RESET.value,
            subject="Reset password",
            variables={"reset_link": reset_link},
            tag="password-reset",
        )

    async def verify_code(
            self,
            *,
            code: str,
            email: EmailStr,
            type: EmailTokenType,
    ):
        record = await self.token_service.verify(code, email, type)

        return record

    async def send_password_reset_code(
            self,
            *,
            email: str,
    ):
        code = self.generate_code()

        await self.token_service.create(
            email=email,
            type=EmailTokenType.PASSWORD_RESET,
            raw_token=code,
            ttl_minutes=10,
        )

        await self.mailgun.send_template(
            to=email,
            template=EmailTemplates.PASSWORD_RESET.value,
            subject="Reset password",
            variables={"code": code},
            tag="password-reset",
        )

        await self.db.commit()

    async def send_credit_reminder(
            self,
            *,
            email: str,
            credit_full_name: str,
            remind_at: str,
            comment: str | None = None,
    ):
        await self.mailgun.send_template(
            to=email,
            template=EmailTemplates.CREDIT_REMINDER.value,
            subject="Credit Operations Platform: time to review a credit application",
            variables={
                "credit_full_name": credit_full_name,
                "remind_at": remind_at,
                "comment": comment or "No comment",
            },
            tag="credit-reminder",
        )
        await self.db.commit()
