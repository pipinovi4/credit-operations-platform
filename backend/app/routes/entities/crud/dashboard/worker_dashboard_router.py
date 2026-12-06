from __future__ import annotations

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.routes.entities.crud.dashboard.types import (
    WorkerApplicationListOutFilter,
    SimpleIntOut,
)
from db.session import get_async_db
from app.permissions.checker import require_role
from app.permissions.enums import PermissionRole
from app.models.entities.users.user import User

from app.services.entities.worker.worker_dashboard import WorkerDashboardService
from app.services.entities.worker.worker_pagination import (
    WorkerServicePagination,
)
from app.services.entities.credit.credit_service import CreditService, CreditStatus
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
from app.services.entities.credit_payment_item.credit_payment_item_service import (
    CreditPaymentItemService,
)

async def get_current_worker_id(
    user: User = Depends(require_role(PermissionRole.WORKER)),
) -> UUID:
    return user.id

router = APIRouter(
    tags=["worker:dashboard"],
    dependencies=[Depends(require_role(PermissionRole.WORKER))],
)

@router.get("/credits/total/system_commission", response_model=SimpleIntOut)
async def total_credits(worker_id = Depends(get_current_worker_id), db: AsyncSession = Depends(get_async_db)):
    total = await WorkerDashboardService(db).get_total_sum_credits(worker_id)
    return {"value": total}

@router.get("/credits/month/system_commission", response_model=SimpleIntOut)
async def month_credits(worker_id = Depends(get_current_worker_id), db: AsyncSession = Depends(get_async_db)):
    total = await WorkerDashboardService(db).get_month_sum_credits(worker_id)
    return {"value": total}

@router.get("/credits/count", response_model=SimpleIntOut)
async def credits_count(worker_id = Depends(get_current_worker_id), db: AsyncSession = Depends(get_async_db)):
    total = await WorkerDashboardService(db).get_credits_count(worker_id)
    return {"value": total}

@router.get("/applications/count", response_model=SimpleIntOut)
async def credits_count(worker_id = Depends(get_current_worker_id), db: AsyncSession = Depends(get_async_db)):
    total = await WorkerDashboardService(db).get_applications_count(worker_id)
    return {"value": total}

# -----------------------------------------------------------
# GET APPLICATION BY ID (worker)
# -----------------------------------------------------------
@router.get("/application/{application_id}", response_model=ApplicationWorkerOutFilter)
async def get_application(
    application_id: UUID,
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = WorkerDashboardService(db)
    application = await service.get_application(worker_id, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationWorkerOutFilter.model_validate(application)


@router.get("/credits/count/by-status", response_model=CreditsCountByStatusOut)
async def admin_credits_count_by_status(
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    counts = await WorkerDashboardService(db).get_credits_count_by_status(worker_id)
    return CreditsCountByStatusOut(counts=counts)


# -----------------------------------------------------------
# GET CREDIT PAYMENT ITEMS (worker)
# -----------------------------------------------------------
@router.get(
    "/credit/{credit_id}/payment-items", response_model=list[CreditPaymentItemOut]
)
async def worker_list_payment_items(
    credit_id: UUID,
    user: User = Depends(require_role(PermissionRole.WORKER)),
    db: AsyncSession = Depends(get_async_db),
):
    svc = CreditPaymentItemService(db)
    items = await svc.list_for_worker(credit_id=credit_id, worker_id=user.id)
    return [CreditPaymentItemOut.model_validate(x) for x in items]


# -----------------------------------------------------------
# LIST APPLICATIONS (worker)
# -----------------------------------------------------------
@router.get("/applications", response_model=WorkerPaginatedApplicationsOut)
async def worker_list_applications(
    worker_id: UUID = Depends(get_current_worker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    search: Optional[str] = Query(default=None),
    deleted: DeletedFilter = Query(default="active"),
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    """
    A worker can view only their own applications. Includes pagination and filters.
    """
    service = WorkerServicePagination(db)

    items, total = await service.applications_paginated(
        worker_id=worker_id,
        skip=skip,
        limit=limit,
        search=search,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )

    return WorkerPaginatedApplicationsOut(
        applications=[ApplicationWorkerOut.model_validate(a) for a in items],
        total=total,
    )


# -----------------------------------------------------------
# LIST CREDITS (worker)
# -----------------------------------------------------------
@router.get("/credits", response_model=WorkerPaginatedCreditsOut)
async def worker_list_credits(
    worker_id: UUID = Depends(get_current_worker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    statuses: Optional[List[CreditStatus]] = Query(None),
    deleted: DeletedFilter = Query(default="active"),
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    """
    A worker can view only their own credits. Includes filters and pagination.
    """
    service = WorkerServicePagination(db)
    items, total = await service.credits_paginated(
        worker_id=worker_id,
        skip=skip,
        limit=limit,
        statuses=statuses,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )
    return WorkerPaginatedCreditsOut(
        credits=[CreditShort.model_validate(c) for c in items],
        total=total,
    )


# -----------------------------------------------------------
# GET CREDIT BY ID (worker)
# -----------------------------------------------------------
@router.get("/credit/{credit_id}", response_model=CreditOut)
async def credit_get_worker(
    credit_id: UUID,
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    credit = await CreditService(db).get_for_worker(credit_id, worker_id)
    return CreditOut.model_validate(credit)


@router.get("/application/filter/bucket", response_model=WorkerApplicationListOutFilter)
async def filter_bucket_applications_of_worker(
    worker_id: UUID = Depends(get_current_worker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(6, ge=1, le=100),
    email: str | None = Query(None),
    phone: str | None = Query(None),
    full_name: str | None = Query(None),
    db: AsyncSession = Depends(get_async_db),
):
    service = WorkerDashboardService(db)
    applications, total = await service.filter_bucket_applications(
        worker_id=worker_id,
        skip=skip,
        limit=limit,
        email=email,
        phone=phone,
        full_name=full_name,
    )
    return {"applications": applications, "total": total}


@router.get("/credits/count/by-status", response_model=CreditsCountByStatusOut)
async def worker_credits_count_by_status(
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    counts = await WorkerDashboardService(db).get_credits_count_by_status(worker_id)
    return CreditsCountByStatusOut(counts=counts)

# 19. Get credits for month
@router.get("/credits/sum/monthly")
async def get_credits_for_month(
    month: str = Query(..., example="2025-06"),
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = WorkerDashboardService(db)
    total = await service.get_credits_for_month(worker_id, month)
    return {"value": total}


# 20. Get credits for year
@router.get("/credits/sum/yearly")
async def get_credits_for_year(
    year: int = Query(..., example=2025),
    worker_id: UUID = Depends(get_current_worker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = WorkerDashboardService(db)
    data = await service.get_credits_for_year(worker_id, year)
    return {"items": data}