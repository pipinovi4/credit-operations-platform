from fastapi import Request, HTTPException
from app.services.auth.token_manager import TokenManager


def require_verified_email():
    def decorator(func):

        async def wrapper(*args, request: Request, **kwargs):

            auth = request.headers.get("Authorization")

            if not auth or not auth.startswith("Bearer "):
                raise HTTPException(403, "Missing verification token")

            token = auth.replace("Bearer ", "")

            try:
                payload = TokenManager.decode(
                    token,
                    expected_type="email_verification"
                )
            except ValueError as e:
                raise HTTPException(403, str(e))

            # 🔥 extract the email
            email = payload.get("sub")

            if not email:
                raise HTTPException(403, "Invalid token payload")

            request.state.verified_email = email

            return await func(*args, request=request, **kwargs)

        return wrapper

    return decorator
