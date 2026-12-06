from app.services.auth import TokenManager
from fastapi import Request, HTTPException

async def get_verified_email(request: Request) -> str:
    token = request.cookies.get("registration_token")

    if not token:
        raise HTTPException(401, "Missing verification token")

    try:
        payload = TokenManager.decode(
            token,
            expected_type="email_verification"
        )
    except Exception:
        raise HTTPException(401, "Invalid verification token")

    return payload["email"]