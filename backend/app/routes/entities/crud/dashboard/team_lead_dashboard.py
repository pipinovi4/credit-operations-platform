from __future__ import annotations

from datetime import datetime

from app.schemas.entities.users.teamlead_schema import TeamLeadPaginatedApplicationsOut, TeamLeadPaginatedWorkersOut
from app.services.auth.invite_service import InviteService
from app.models.entities.marketing.promotion import PromotionEnum
from app.services.entities.promotion.promotion_service import PromotionService
from app.schemas.entities.marketings.promotion_schema import PromotionOut
from typing import Optional, List
from uuid import UUID

from fastapi import Query, Body, Response, HTTPException, status, Depends, APIRouter
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth.invite_schema import InviteIn, InviteOut
from app.routes.entities.crud.dashboard.types import (
    WorkerApplicationListOutFilter,
    SimpleIntOut,
)
from db.session import get_async_db

from app.permissions.checker import require_role
from app.permissions.enums import PermissionRole
from app.models.entities.users.user import User

from app.services.entities.teamlead.teamlead_dashboard import TeamLeadDashboardService
from app.services.entities.teamlead.teamlead_pagination import TeamLeadServicePagination

from app.services.entities.credit.credit_service import CreditService, CreditStatus
from app.services.entities.credit_payment_item.credit_payment_item_service import (
    CreditPaymentItemService,
)

from app.services.entities.types import DeletedFilter

from app.schemas.entities.applications.application_schema import (
    ApplicationWorkerOut,
    WorkerPaginatedApplicationsOut,
    ApplicationWorkerOutFilter,
)

from app.schemas.entities.credits.credit_schema import (
    CreditOut,
    WorkerPaginatedCreditsOut,
    CreditShort,
    CreditsCountByStatusOut,
)

from app.schemas.entities.credits.credit_payment_item import CreditPaymentItemOut
from app.schemas.entities.users.worker_schema import WorkerSchema


async def get_current_teamlead_id(
    user: User = Depends(require_role(PermissionRole.TEAM_LEAD)),
) -> UUID:
    return user.id


router = APIRouter(
    tags=["teamlead:dashboard"],
    dependencies=[Depends(require_role(PermissionRole.TEAM_LEAD))],
)


# -----------------------------------------------------------
# TEAMLEAD BASIC STATS
# -----------------------------------------------------------

@router.get("/workers/count", response_model=SimpleIntOut)
async def teamlead_workers_count(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await TeamLeadDashboardService(db).get_workers_count(team_lead_id)
    return {"value": total}


@router.get("/credits/total/system_commission", response_model=SimpleIntOut)
async def teamlead_total_credits_sum(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await TeamLeadDashboardService(db).get_total_sum_credits(team_lead_id)
    return {"value": total}


@router.get("/credits/month/system_commission", response_model=SimpleIntOut)
async def teamlead_month_credits_sum(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await TeamLeadDashboardService(db).get_month_sum_credits(team_lead_id)
    return {"value": total}


@router.get("/credits/count", response_model=SimpleIntOut)
async def teamlead_credits_count(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await TeamLeadDashboardService(db).get_credits_count(team_lead_id)
    return {"value": total}


@router.get("/applications/count", response_model=SimpleIntOut)
async def teamlead_applications_count(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await TeamLeadDashboardService(db).get_applications_count(team_lead_id)
    return {"value": total}


@router.get("/credits/count/by-status", response_model=CreditsCountByStatusOut)
async def teamlead_credits_count_by_status(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    counts = await TeamLeadDashboardService(db).get_credits_count_by_status(team_lead_id)
    return CreditsCountByStatusOut(counts=counts)


# -----------------------------------------------------------
# TEAM WORKERS READ-ONLY
# -----------------------------------------------------------

@router.get("/workers", response_model=list[WorkerSchema.Short])
async def teamlead_list_workers(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    workers = await TeamLeadDashboardService(db).get_workers(team_lead_id)
    return [WorkerSchema.Short.model_validate(worker) for worker in workers]


# -----------------------------------------------------------
# GET APPLICATION BY ID
# -----------------------------------------------------------

@router.get("/application/{application_id}", response_model=ApplicationWorkerOutFilter)
async def teamlead_get_application(
    application_id: UUID,
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadDashboardService(db)

    application = await service.get_application(
        team_lead_id=team_lead_id,
        application_id=application_id,
    )

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    return ApplicationWorkerOutFilter.model_validate(application)


# -----------------------------------------------------------
# LIST APPLICATIONS
# -----------------------------------------------------------

@router.get("/applications", response_model=WorkerPaginatedApplicationsOut)
async def teamlead_list_applications(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    search: Optional[str] = Query(default=None),
    deleted: DeletedFilter = Query(default="active"),
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadServicePagination(db)

    items, total = await service.applications_paginated(
        team_lead_id=team_lead_id,
        skip=skip,
        limit=limit,
        search=search,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )

    return WorkerPaginatedApplicationsOut(
        applications=[ApplicationWorkerOut.model_validate(application) for application in items],
        total=total,
    )


@router.get("/application/filter/bucket", response_model=WorkerApplicationListOutFilter)
async def teamlead_filter_bucket_applications(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(6, ge=1, le=100),
    email: str | None = Query(None),
    phone: str | None = Query(None),
    full_name: str | None = Query(None),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadDashboardService(db)

    applications, total = await service.filter_bucket_applications(
        team_lead_id=team_lead_id,
        skip=skip,
        limit=limit,
        email=email,
        phone=phone,
        full_name=full_name,
    )

    return {
        "applications": applications,
        "total": total,
    }


# -----------------------------------------------------------
# LIST CREDITS
# -----------------------------------------------------------

@router.get("/credits", response_model=WorkerPaginatedCreditsOut)
async def teamlead_list_credits(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    statuses: Optional[List[CreditStatus]] = Query(None),
    deleted: DeletedFilter = Query(default="active"),
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadServicePagination(db)

    items, total = await service.credits_paginated(
        team_lead_id=team_lead_id,
        skip=skip,
        limit=limit,
        statuses=statuses,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )

    return WorkerPaginatedCreditsOut(
        credits=[CreditShort.model_validate(credit) for credit in items],
        total=total,
    )


# -----------------------------------------------------------
# GET CREDIT BY ID
# -----------------------------------------------------------

@router.get("/credit/{credit_id}", response_model=CreditOut)
async def teamlead_get_credit(
    credit_id: UUID,
    teamlead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    credit = await CreditService(db).get_for_teamlead(
        db=db,
        credit_id=credit_id,
        teamlead_id=teamlead_id,
    )

    return CreditOut.model_validate(credit)


# -----------------------------------------------------------
# GET CREDIT PAYMENT ITEMS
# -----------------------------------------------------------

@router.get(
    "/credit/{credit_id}/payment-items",
    response_model=list[CreditPaymentItemOut],
)
async def teamlead_list_payment_items(
    credit_id: UUID,
    teamlead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditPaymentItemService(db)

    items = await service.list_for_teamlead(
        credit_id=credit_id,
        teamlead_id=teamlead_id,
    )

    return [CreditPaymentItemOut.model_validate(item) for item in items]


# -----------------------------------------------------------
# CHART DATA
# -----------------------------------------------------------

@router.get("/credits/sum/monthly")
async def teamlead_get_credits_for_month(
    month: str = Query(..., example="2025-06"),
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadDashboardService(db)

    total = await service.get_credits_for_month(
        team_lead_id=team_lead_id,
        month=month,
    )

    return {"value": total}


@router.get("/credits/sum/yearly")
async def teamlead_get_credits_for_year(
    year: int = Query(..., example=2025),
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadDashboardService(db)

    data = await service.get_credits_for_year(
        team_lead_id=team_lead_id,
        year=year,
    )

    return {"items": data}

@router.get(
    "/applications/filter/bucket/",
    response_model=TeamLeadPaginatedApplicationsOut,
    summary="Paginated list of team lead applications with filters",
)
async def filter_bucket_applications_of_team_lead(
    team_lead_id: UUID = Depends(get_current_teamlead_id),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
    email: str | None = Query(None, description="Email fragment"),
    phone: str | None = Query(None, description="Phone number fragment"),
    full_name: str | None = Query(None, description="Full-name fragment"),
    is_deleted: bool | None = Query(
        None,
        description="true for deleted, false for active, None for all",
    ),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadDashboardService(db)

    applications, total = await service.filter_bucket_applications(
        team_lead_id=team_lead_id,
        skip=skip,
        limit=limit,
        email=email,
        phone=phone,
        full_name=full_name,
        is_deleted=is_deleted,
    )

    return {
        "applications": applications,
        "total": total,
    }


@router.post("/create-invite", response_model=InviteOut)
async def create_invite(
    data: InviteIn,
    db: AsyncSession = Depends(get_async_db),
):
    if data.role != PermissionRole.WORKER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can create invites only for workers",
        )

    raw = await InviteService(db).create_invite(
        role=data.role,
        expires_at=data.expires_at,
    )

    return {"raw": raw}

@router.get("/promotions", response_model=list[PromotionOut], tags=["admin:promotions"])
async def list_promotions(
    is_active: bool | None = Query(None),
    ptype: PromotionEnum | None = Query(None),
    limit: int = Query(8, ge=1, le=200),
    db: AsyncSession = Depends(get_async_db),
):
    return await PromotionService.list(
        db,
        limit=limit,
        ptype=(ptype.value if ptype else None),
        is_active=is_active,
        include_deleted=False,
    )
