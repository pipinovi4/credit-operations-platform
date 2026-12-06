# app/utils/bot_auth.py

from fastapi import Header, HTTPException, status
from app.core.settings import settings


async def require_bot_secret(
    x_bot_secret: str | None = Header(
        default=None,
        alias=settings.BOT_SECRET_HEADER  # header name from .env
    ),
) -> None:
    expected = settings.BOT_INTERNAL_SECRET

    # fail immediately if the secret is not configured
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="BOT_INTERNAL_SECRET is not configured",
        )

    if not x_bot_secret or x_bot_secret != expected:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden",
        )
