from app.services.auth import TokenManager
from app.services.auth.email_verification import EmailVerificationService
from app.services.auth.email_mailgun import EmailMailgunService
from app.types import EmailTokenType
from app.utils.cookies.set_registration_cookie import set_registration_cookie
from db.session import get_async_db
from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.auth.email_verification import EmailTokenRequest, VerifyCodeRequest
from starlette.responses import JSONResponse

router = APIRouter(prefix="/email-verification", tags=["Verification"])

@router.post("/send-code", status_code=status.HTTP_201_CREATED)
async def send_verification_email(data: EmailTokenRequest, db: AsyncSession = Depends(get_async_db)):
    service = EmailVerificationService(db, EmailMailgunService())

    await service.send_verification_code(email=data.email)

    return {"success": True}

@router.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_code(
    data: VerifyCodeRequest,
    db: AsyncSession = Depends(get_async_db),
):
    service = EmailVerificationService(db, EmailMailgunService())

    record = await service.verify_code(
        code=data.code,
        type=EmailTokenType.VERIFY_EMAIL,
        email=data.email,
    )

    # 🔥 issue the JWT
    token = TokenManager.encode(
        {
            "sub": record.email,
            "email": record.email,
        },
        token_type="email_verification",
        ttl_seconds=60 * 30,  # 30 min
    )
    response = JSONResponse(
        content={}
    )

    set_registration_cookie(response, token)

    return response

@router.get("/verify-token", status_code=status.HTTP_200_OK)
async def verify_token(token: str):
    try:
        payload = TokenManager.decode(
            token,
            expected_type="email_verification"
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "email": payload["email"],
        "valid": True,
    }