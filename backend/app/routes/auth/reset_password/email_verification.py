from app.services.auth import TokenManager
from app.services.auth.email_verification import EmailVerificationService
from app.services.auth.email_mailgun import EmailMailgunService
from app.types import EmailTokenType
from db.session import get_async_db

from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse

from app.schemas.auth.email_verification import EmailTokenRequest, VerifyCodeRequest


router = APIRouter(prefix="/verification", tags=["Password Reset"])


def set_password_reset_cookie(response: JSONResponse, token: str) -> None:
    response.set_cookie(
        key="password_reset_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=60 * 30,
        path="/",
    )


@router.post("/send-code", status_code=status.HTTP_201_CREATED)
async def send_password_reset_code(
    data: EmailTokenRequest,
    db: AsyncSession = Depends(get_async_db),
):
    service = EmailVerificationService(db, EmailMailgunService())

    await service.send_password_reset_code(
        email=data.email,
    )

    return {"success": True}


@router.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_password_reset_code(
    data: VerifyCodeRequest,
    db: AsyncSession = Depends(get_async_db),
):
    service = EmailVerificationService(db, EmailMailgunService())

    record = await service.verify_code(
        code=data.code,
        type=EmailTokenType.PASSWORD_RESET,
        email=data.email,
    )

    token = TokenManager.encode(
        {
            "sub": str(record.user_id) if record.user_id else record.email,
            "user_id": str(record.user_id) if record.user_id else None,
            "email": record.email,
        },
        token_type="password_reset",
        ttl_seconds=60 * 30,
    )

    response = JSONResponse(content={})
    set_password_reset_cookie(response, token)

    await service.token_service.consume(record)

    return response


@router.get("/verify-token", status_code=status.HTTP_200_OK)
async def verify_password_reset_token(
    token: str,
):
    try:
        payload = TokenManager.decode(
            token,
            expected_type="password_reset",
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "user_id": payload.get("user_id"),
        "email": payload["email"],
        "valid": True,
    }