from app.core.settings import settings
from app.services.auth.token_manager import TokenManager

class AccessTokenService:
    @staticmethod
    def create(user_id: str) -> str:
        ttl_seconds = settings.ACCESS_EXPIRE_SECONDS
        token = TokenManager.encode(
            {"sub": str(user_id)},
            token_type="access",
            ttl_seconds=ttl_seconds,
        )
        return token
