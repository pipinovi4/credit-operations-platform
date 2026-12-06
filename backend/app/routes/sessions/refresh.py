from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.services.auth import AccessTokenService
from app.services.sessions.refresh_token import RefreshTokenService
from app.utils.cookies import set_auth_cookies
from app.utils.decorators import handle_route_exceptions
from db.session import get_async_db

router = APIRouter(
    tags=["sessions"],
)


@handle_route_exceptions()
async def refresh_session(
    request: Request,
    db=Depends(get_async_db),
) -> JSONResponse:
    refresh_svc = RefreshTokenService(db)
    access_svc = AccessTokenService()

    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token cookie",
        )

    token_row = await refresh_svc.verify(refresh_token)
    if token_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    access = access_svc.create(str(token_row.user_id))
    refresh = await refresh_svc.rotate(
        stored_token=token_row,
        ip=request.client.host if request.client else None,
        ua=request.headers.get("User-Agent"),
    )

    response = JSONResponse(content={"status": 200})
    set_auth_cookies(response, access, refresh)
    return response

refresh_session._meta = {"input_schema": None, "output_schema": "int"}

router.post("", status_code=status.HTTP_204_NO_CONTENT)(refresh_session)