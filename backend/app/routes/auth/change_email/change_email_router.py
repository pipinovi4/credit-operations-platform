from app.permissions import PermissionRole
from app.permissions.checker import require_role
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import APIRouter, Depends, HTTPException, status, Cookie
from starlette.responses import JSONResponse

from db.session import get_async_db
from app.models.entities.users.user import User
from app.dependencies.auth import require_current_user
from app.services.auth import TokenManager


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


router = APIRouter(prefix="", tags=["Change Email"], dependencies=[Depends(require_role(PermissionRole.BROKER))])


@router.post("/confirm", status_code=status.HTTP_200_OK)
async def confirm_change_email(
        db: AsyncSession = Depends(get_async_db),
        change_email_token: str | None = Cookie(default=None),
        user: User = Depends(get_current_user),
):
    if not change_email_token:
        raise HTTPException(status_code=401, detail="Missing change email token")

    try:
        payload = TokenManager.decode(
            change_email_token,
            expected_type="change_email",
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    token_user_id = payload.get("user_id")
    new_email = payload.get("new_email")
    old_email = payload.get("old_email")

    if not token_user_id or not new_email:
        raise HTTPException(status_code=400, detail="Invalid token payload")

    if str(user.id) != str(token_user_id):
        raise HTTPException(status_code=403, detail="Forbidden")

    if old_email and user.email.lower() != old_email.lower():
        raise HTTPException(status_code=409, detail="The current email has already changed")

    normalized_new_email = new_email.strip().lower()
    current_email = user.email.strip().lower()

    if normalized_new_email == current_email:
        raise HTTPException(status_code=400, detail="The new email matches the current email")

    existing_stmt = (
        select(User)
        .where(
            User.email == normalized_new_email,
            User.is_deleted.is_(False),
        )
        .limit(1)
    )
    existing_result = await db.execute(existing_stmt)
    existing_user = existing_result.scalar_one_or_none()

    if existing_user and str(existing_user.id) != str(user.id):
        raise HTTPException(status_code=409, detail="Email is already in use")

    user.email = normalized_new_email
    db.add(user)
    await db.commit()
    await db.refresh(user)

    response = JSONResponse(
        content={
            "success": True,
            "email": user.email,
        }
    )
    response.delete_cookie("change_email_token", path="/")

    return response
