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


@router.get("/me")
async def me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
):
    full_user_data = await get_full_user_data_by_role(
        db=db,
        user_id=current_user.id,
        role=current_user.role,
    )

    if not full_user_data:
        raise HTTPException(status_code=404, detail="User not found")


    return full_user_data