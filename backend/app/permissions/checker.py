from app.permissions.enums import PermissionRole
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from db.session import get_async_db
from app.models.entities.users.user import User
from app.services.auth.token_manager import TokenManager

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_async_db),
) -> User:
    token = request.cookies.get("access_token")  # verify that set_auth_cookies uses this cookie name
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    try:
        payload = TokenManager.decode(token, expected_type="access")
    except ValueError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    sub = payload.get("sub")
    if not sub:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    # cast the value when User.id is a UUID
    try:
        user_id = UUID(str(sub))
    except Exception:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid user id in token")

    user = await db.get(User, user_id)
    if not user or getattr(user, "is_deleted", False):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user

def require_role(*roles: PermissionRole):
    async def _dep(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Forbidden")
        return user
    return _dep