from fastapi.responses import Response
from app.core.settings import settings

def set_registration_cookie(response: Response, registration_token) -> None:
    registration_max_age = settings.REGISTRATION_EXPIRE_SECONDS

    response.set_cookie(
        key="registration_token",
        value=registration_token,
        httponly=True,
        secure=True,
        samesite="strict",
        path="/",
        max_age=registration_max_age,
    )
