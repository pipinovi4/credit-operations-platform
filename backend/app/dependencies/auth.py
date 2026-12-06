from dataclasses import dataclass
from uuid import UUID

from app.permissions import PermissionRole
from app.permissions.checker import require_role
from fastapi import Depends

from app.models import User
from app.utils.decorators.require_verified_email import require_verified_email

@dataclass
class CurrentCredentials:
    user: User


def require_current_user(*roles: PermissionRole):
    async def _dependency(
        user: User = Depends(require_role(*roles)),
    ) -> User:
        return user

    return _dependency


async def get_current_credentials(
    user: User = Depends(require_verified_email),
) -> CurrentCredentials:
    return CurrentCredentials(user=user)


async def get_current_admin_id(
    user: User = Depends(require_current_user(PermissionRole.ADMIN)),
) -> UUID:
    return user.id