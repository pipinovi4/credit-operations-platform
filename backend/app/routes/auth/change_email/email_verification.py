from app.permissions import PermissionRole
from app.services.auth import TokenManager
from app.services.auth.email_verification import EmailVerificationService
from app.services.auth.email_mailgun import EmailMailgunService
from app.types import EmailTokenType
from db.session import get_async_db
from app.models.entities.users.user import User

from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import JSONResponse

from app.schemas.auth.email_verification import VerifyCodeRequest, ChangeEmailRequest
from app.dependencies.auth import require_current_user


async def get_current_user(
    user: User = Depends(
        require_current_user(
            PermissionRole.BROKER,
            PermissionRole.ADMIN,
            PermissionRole.WORKER,
        )
    ),
) -> User:
    return user

router = APIRouter(prefix="/verification", tags=["Change Email Verification"])


def set_change_email_cookie(response: JSONResponse, token: str) -> None:
    response.set_cookie(
        key="change_email_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=60 * 30,
        path="/",
    )


@router.post("/send-code", status_code=status.HTTP_201_CREATED)
async def send_change_email_code(
    data: ChangeEmailRequest,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user),
):
    if data.email.strip().lower() == current_user.email.strip().lower():
        raise HTTPException(status_code=400, detail="The new email matches the current email")

    service = EmailVerificationService(db, EmailMailgunService())

    await service.send_change_email_code(
        email=data.email,
        user_id=current_user.id,
        old_email=current_user.email,
    )

    return {"success": True}

@router.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_change_email_code(
    data: VerifyCodeRequest,
    db: AsyncSession = Depends(get_async_db),
    user=Depends(get_current_user),
):
    service = EmailVerificationService(db, EmailMailgunService())

    record = await service.verify_code(
        code=data.code,
        type=EmailTokenType.CHANGE_EMAIL,
        email=data.email,
    )

    if not record.user_id or str(record.user_id) != str(user.id):
        raise HTTPException(status_code=403, detail="Forbidden")

    token = TokenManager.encode(
        {
            "sub": str(record.user_id),
            "user_id": str(record.user_id),
            "old_email": record.meta.get("old_email") if record.meta else None,
            "new_email": record.email,
        },
        token_type="change_email",
        ttl_seconds=60 * 30,
    )

    response = JSONResponse(content={})
    set_change_email_cookie(response, token)

    await service.token_service.consume(record)

    await db.commit()

    return response


@router.get("/verify-token", status_code=status.HTTP_200_OK)
async def verify_change_email_token(token: str):
    try:
        payload = TokenManager.decode(
            token,
            expected_type="change_email",
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "user_id": payload["user_id"],
        "old_email": payload.get("old_email"),
        "new_email": payload["new_email"],
        "valid": True,
    }