from fastapi import APIRouter, Depends, Body, status, Request, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from db.session import get_async_db

from app.dependencies.get_verified_email import get_verified_email
from app.models import RegistrationInvite
from app.models.entities import Worker, Broker, Admin

from app.permissions import PermissionRole
from app.schemas.auth.invite_schema import InviteInfoOut
from app.schemas import WorkerSchema, BrokerSchema, AdminSchema, TeamLeadSchema

from app.services.auth import generate_token_pair
from app.services.auth.invite_service import InviteService

from app.services.entities.worker.worker_service import WorkerService
from app.services.entities.broker.broker_service import BrokerService
from app.services.entities.admin.admin_service import AdminService

from app.utils.cookies import set_auth_cookies
from app.services.entities.teamlead.teamlead_service import TeamLeadService


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def apply_verified_email(data: BaseModel, email: str) -> dict:
    data_dict = data.model_dump()
    data_dict["email"] = email
    return data_dict


SERVICE_REGISTRY = {
    PermissionRole.WORKER: WorkerService,
    PermissionRole.BROKER: BrokerService,
    PermissionRole.ADMIN: AdminService,
    PermissionRole.TEAM_LEAD: TeamLeadService,
}

SCHEMA_REGISTRY = {
    PermissionRole.WORKER: WorkerSchema,
    PermissionRole.BROKER: BrokerSchema,
    PermissionRole.ADMIN: AdminSchema,
    PermissionRole.TEAM_LEAD: TeamLeadSchema,
}


async def validate_invite_registration(
        invite: RegistrationInvite,
        role: PermissionRole,
        email: EmailStr,
        db: AsyncSession,
):
    # 🔒 role check
    if invite.role != role:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail=f"The token is not valid for {role}",
        )

    # 🔒 user existence check
    service_cls = SERVICE_REGISTRY.get(role)
    if not service_cls:
        raise ValueError(f"Unsupported role: {role}")

    service = service_cls(db)

    if await service.get_by_email(email):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail="User already exists",
        )


# ─────────────────────────────────────────────
# CORE REGISTER LOGIC
# ─────────────────────────────────────────────

async def register(
        data: WorkerSchema.Create | BrokerSchema.Create | AdminSchema.Create,
        token: str,
        verified_email: EmailStr,
        role: PermissionRole,
        db: AsyncSession,
) -> Worker | Broker | Admin:
    invite_service = InviteService(db)

    service_cls = SERVICE_REGISTRY.get(role)
    schema = SCHEMA_REGISTRY.get(role)

    if not service_cls or not schema:
        raise ValueError(f"Unsupported role: {role}")

    service = service_cls(db)

    data_dict = apply_verified_email(data, verified_email)

    async with db.begin():
        invite = await invite_service.peek_invite(token)

        await validate_invite_registration(
            invite,
            role,
            verified_email,
            db,
        )

        user = await service.create(schema.Create(**data_dict))

        await invite_service.consume_invite(invite)

    return user


async def set_register_cookies(
        user: Admin | Worker | Broker,
        request: Request,
        role: PermissionRole,
        db: AsyncSession,
):
    schema = SCHEMA_REGISTRY.get(role)

    if not schema:
        raise ValueError(f"Unsupported role: {role}")

    access, refresh = await generate_token_pair(
        user.id,
        db,
        request.client.host,
        request.headers.get("User-Agent"),
    )

    response = JSONResponse(
        content=jsonable_encoder(
            schema.WebRegisterResponse.model_validate(user)
        )
    )

    set_auth_cookies(response, access, refresh)

    return response


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

router = APIRouter(
    prefix="/invite",
    tags=["Auth"],
)


@router.get("/meta/{token}", response_model=InviteInfoOut)
async def invite_meta(token: str, db: AsyncSession = Depends(get_async_db)):
    invite = await InviteService(db).peek_invite(token)
    return InviteInfoOut(
        role=invite.role,
        expires_at=invite.expires_at,
    )


@router.post(
    "/worker/{token}",
    status_code=status.HTTP_201_CREATED,
    response_model=WorkerSchema.WebRegisterResponse,
)
async def worker_invite_register(
        token: str,
        request: Request,
        data: WorkerSchema.Create = Body(...),
        verified_email: EmailStr = Depends(get_verified_email),
        db: AsyncSession = Depends(get_async_db),
):
    user = await register(
        data,
        token,
        verified_email,
        PermissionRole.WORKER,
        db,
    )

    return await set_register_cookies(
        user,
        request,
        PermissionRole.WORKER,
        db,
    )


@router.post(
    "/broker/{token}",
    status_code=status.HTTP_201_CREATED,
    response_model=BrokerSchema.WebRegisterResponse,
)
async def broker_invite_register(
        token: str,
        request: Request,
        data: BrokerSchema.Create = Body(...),
        verified_email: EmailStr = Depends(get_verified_email),
        db: AsyncSession = Depends(get_async_db),
):
    user = await register(
        data,
        token,
        verified_email,
        PermissionRole.BROKER,
        db,
    )

    return await set_register_cookies(
        user,
        request,
        PermissionRole.BROKER,
        db,
    )

@router.post(
    "/admin/{token}",
    status_code=status.HTTP_201_CREATED,
    response_model=AdminSchema.WebRegisterResponse,
)
async def admin_invite_register(
        token: str,
        request: Request,
        data: AdminSchema.Create = Body(...),
        verified_email: EmailStr = Depends(get_verified_email),
        db: AsyncSession = Depends(get_async_db),
):
    user = await register(
        data,
        token,
        verified_email,
        PermissionRole.ADMIN,
        db,
    )

    return await set_register_cookies(
        user,
        request,
        PermissionRole.ADMIN,
        db,
    )

@router.post(
    "/team_lead/{token}",
    status_code=status.HTTP_201_CREATED,
    response_model=TeamLeadSchema.WebRegisterResponse,
)
async def admin_invite_register(
        token: str,
        request: Request,
        data: TeamLeadSchema.Create = Body(...),
        verified_email: EmailStr = Depends(get_verified_email),
        db: AsyncSession = Depends(get_async_db),
):
    user = await register(
        data,
        token,
        verified_email,
        PermissionRole.TEAM_LEAD,
        db,
    )

    return await set_register_cookies(
        user,
        request,
        PermissionRole.TEAM_LEAD,
        db,
    )
