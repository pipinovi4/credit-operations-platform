from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import APIRouter, Depends, HTTPException, status, Cookie
from starlette.responses import JSONResponse

from db.session import get_async_db
from app.models.entities.users.user import User
from app.services.auth import TokenManager
from app.services.auth.password import PasswordService
from app.schemas.auth.confirm_actions import ConfirmPasswordResetRequest


router = APIRouter(prefix="", tags=["Password Reset"])


@router.post("/confirm", status_code=status.HTTP_200_OK)
async def confirm_password_reset(
    data: ConfirmPasswordResetRequest,
    db: AsyncSession = Depends(get_async_db),
    password_reset_token: str | None = Cookie(default=None),
):
    if not password_reset_token:
        raise HTTPException(status_code=401, detail="Missing password reset token")

    if data.password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")

    try:
        payload = TokenManager.decode(
            password_reset_token,
            expected_type="password_reset",
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("user_id")
    email = payload.get("email")

    stmt = select(User).where(User.is_deleted.is_(False)).limit(1)

    if user_id:
        stmt = stmt.where(User.id == user_id)
    elif email:
        stmt = stmt.where(User.email == email)
    else:
        raise HTTPException(status_code=400, detail="Invalid token payload")

    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.password_hash = PasswordService.hash(data.password)
    db.add(user)
    await db.commit()

    response = JSONResponse(content={"success": True})
    response.delete_cookie("password_reset_token", path="/")

    return response