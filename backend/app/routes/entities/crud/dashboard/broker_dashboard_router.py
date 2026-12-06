from __future__ import annotations

from fastapi import Query, HTTPException, status
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from app.services.entities.broker.broker_pagination import BrokerServicePagination
from db.session import get_async_db
from app.services.entities.broker.broker_dashboard import BrokerDashboard
from app.services.entities.credit.credit_service import CreditService, CreditStatus
from app.services.entities.types import DeletedFilter

from app.schemas.entities.applications.application_schema import (
    ApplicationAdminOut,
    BrokerApplicationNewToday,
    BrokerPaginatedApplicationsOut,
    ApplicationBrokerOut,
    ApplicationBrokerOutFilter,
)
from app.schemas.entities.credits.credit_schema import (
    CreditOut,
    CreditStatusUpdate,
    CreditCommentIn,
    DashboardCreditShort, DashboardBrokerPaginatedCreditsOut,
    CreditsCountByStatusOut,
)
from app.routes.entities.crud.dashboard.types import (
    SimpleIntOut,
    SimpleFloatOut,
    StatusMessage,
    BrokerApplicationListOut,
    BrokerApplicationListOutFilter,
)
from app.schemas.entities.credits.credit_payment_item import CreditPaymentItemOut
from app.services.entities.credit_payment_item.credit_payment_item_service import (
    CreditPaymentItemService,
)
from fastapi import APIRouter, Depends
from app.permissions.checker import require_role
from app.permissions.enums import PermissionRole
from app.models.entities.users.user import User

async def get_current_broker_id(
    user: User = Depends(require_role(PermissionRole.BROKER)),
) -> UUID:
    return user.id


router = APIRouter(
    tags=["broker:dashboard"],
    dependencies=[Depends(require_role(PermissionRole.BROKER))],
)


# ────────────────────────────────────────────────
# 📌 1. TOTAL / MONTH / ACTIVE / COMPLETED CREDITS
# ────────────────────────────────────────────────


@router.get("/credits/count/total", response_model=SimpleIntOut)
async def credits_total(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    count = await BrokerDashboard(db).get_total_credits_count(broker_id)
    return SimpleIntOut(value=count)


@router.get("/credits/count/month", response_model=SimpleIntOut)
async def credits_month(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    count = await BrokerDashboard(db).get_month_credits_count(broker_id)
    return SimpleIntOut(value=count)


@router.get("/credits/count/by-status", response_model=CreditsCountByStatusOut)
async def credits_count_by_status(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    counts = await BrokerDashboard(db).get_credits_count_by_status(broker_id)
    return CreditsCountByStatusOut(counts=counts)


@router.get("/credits/count/active", response_model=SimpleIntOut)
async def credits_active(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    count = await BrokerDashboard(db).get_count_active_credits(broker_id)
    return SimpleIntOut(value=count)


@router.get("/credits/count/completed", response_model=SimpleIntOut)
async def credits_completed(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    count = await BrokerDashboard(db).get_count_completed_credits(broker_id)
    return SimpleIntOut(value=count)


# ────────────────────────────────────────────────
# 📌 2. APPLICATIONS STATS
# ────────────────────────────────────────────────


@router.get("/assigned/sum", response_model=SimpleIntOut)
async def applications_assigned_sum(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_sum_signed_applications(broker_id)
    return SimpleIntOut(value=total)


# ────────────────────────────────────────────────
# 📌 3. PAGINATED APPLICATION BUCKETS
# ────────────────────────────────────────────────


@router.get("/assigned/bucket", response_model=dict)
async def assigned_bucket(
    broker_id: UUID = Depends(get_current_broker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(8, ge=1),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    applications = await service.get_bucket_signed_applications(
        broker_id, skip=skip, limit=limit
    )
    total = await service.get_sum_signed_applications(broker_id)

    return {
        "applications": [ApplicationAdminOut.model_validate(a) for a in applications],
        "total": total,
    }


@router.get("/unassigned/bucket", response_model=dict)
async def unassigned_bucket(
    broker_id: UUID = Depends(get_current_broker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(8, ge=1),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    applications = await service.get_bucket_unsigned_applications(
        broker_id, skip=skip, limit=limit
    )

    return {
        "applications": [ApplicationAdminOut.model_validate(a) for a in applications],
        "total": len(applications),
    }


# ────────────────────────────────────────────────
# 📌 4. SINGLE APPLICATION
# ────────────────────────────────────────────────


@router.get("/application/{application_id}", response_model=ApplicationBrokerOutFilter)
async def broker_get_application(
    application_id: UUID,
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    app = await BrokerDashboard(db).get_application(
        broker_id=broker_id, application_id=application_id
    )
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationBrokerOutFilter.model_validate(app)


# ────────────────────────────────────────────────
# 📌 5. ASSIGN / UNASSIGN APPLICATION
# ────────────────────────────────────────────────


@router.patch("/assign/{app_id}", response_model=StatusMessage)
async def assign(
    app_id: UUID,
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    await BrokerDashboard(db).assign_application(app_id, broker_id)
    return {"status": "assigned"}


@router.patch("/unassign/{app_id}", response_model=StatusMessage)
async def unassign(app_id: UUID, db: AsyncSession = Depends(get_async_db)):
    await BrokerDashboard(db).unassign_application(app_id)
    return {"status": "unassigned"}


# ────────────────────────────────────────────────
# 📌 6. CREATE CREDIT FROM APPLICATION
# ────────────────────────────────────────────────


@router.post("/credit/{app_id}", response_model=CreditOut)
async def create_credit(
    app_id: UUID,
    broker_id: UUID = Depends(get_current_broker_id),
    amount: float = Query(..., gt=0),
    db: AsyncSession = Depends(get_async_db),
):
    credit = await BrokerDashboard(db).create_credit(app_id, broker_id, amount)
    return CreditOut.model_validate(credit)


# ────────────────────────────────────────────────
# 📌 7. TODAY / YESTERDAY METRICS
# ────────────────────────────────────────────────


@router.get("/new-today/count", response_model=SimpleIntOut)
async def count_today(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_sum_today_new_applications(broker_id)
    return SimpleIntOut(value=total)


@router.get("/new-yesterday/count", response_model=SimpleIntOut)
async def count_yesterday(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_sum_yesterday_new_applications(broker_id)
    return SimpleIntOut(value=total)


@router.get("/new-today", response_model=list[BrokerApplicationNewToday])
async def today_list(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    return await BrokerDashboard(db).get_today_new_applications(broker_id)


# ────────────────────────────────────────────────
# 📌 8. COMMISSIONS SUMS
# ────────────────────────────────────────────────


@router.get("/credits/sum/total/commission", response_model=SimpleFloatOut)
async def sum_total(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_sum_commissions(broker_id)
    return SimpleFloatOut(value=total)

@router.get("/credits/sum/total/broker_commission", response_model=SimpleFloatOut)
async def sum_total(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_sum_broker_commissions(broker_id)
    return SimpleFloatOut(value=total)

@router.get("/credits/sum/month/commission", response_model=SimpleFloatOut)
async def sum_month(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_month_commissions(broker_id)
    return SimpleFloatOut(value=total)

@router.get("/credits/sum/month/broker_commission", response_model=SimpleFloatOut)
async def sum_month(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    total = await BrokerDashboard(db).get_month_broker_commissions(broker_id)
    return SimpleFloatOut(value=total)

# ────────────────────────────────────────────────
# 📌 9. CREDITS LIST FOR BROKER (PAGINATED)
# ────────────────────────────────────────────────


@router.get("/credit/{credit_id}", response_model=CreditOut)
async def credit_get(
    credit_id: UUID,
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    credit = await CreditService(db).get_for_broker(credit_id, broker_id)
    return CreditOut.model_validate(credit)


# 16. Get client by filters
@router.get("/application/filter/bucket", response_model=BrokerApplicationListOutFilter)
async def filter_bucket_applications_of_worker(
    broker_id: UUID = Depends(get_current_broker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(6, ge=1, le=100),
    email: str | None = Query(None),
    phone: str | None = Query(None),
    full_name: str | None = Query(None),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    applications, total = await service.filter_bucket_applications(
        broker_id=broker_id,
        skip=skip,
        limit=limit,
        email=email,
        phone=phone,
        full_name=full_name,
    )
    return {"applications": applications, "total": total}


# ───────────────────────────────────────────────
# BROKER: CREDITS (view & limited updates)
# ───────────────────────────────────────────────
@router.get("/credits", response_model=DashboardBrokerPaginatedCreditsOut)
async def broker_list_credits(
    broker_id: UUID = Depends(get_current_broker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    statuses: Optional[List[CreditStatus]] = Query(None),
    deleted: DeletedFilter = Query(default="active"),  # active | only | all
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    """
    A broker can view only their own credits. Includes filters and pagination.
    """
    service = BrokerServicePagination(db)
    items, total = await service.credits_paginated(
        broker_id=broker_id,
        skip=skip,
        limit=limit,
        statuses=statuses,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )
    return DashboardBrokerPaginatedCreditsOut(
        credits=[DashboardCreditShort.model_validate(c) for c in items],
        total=total,
    )


@router.patch("/credit/{credit_id}/status", response_model=CreditOut)
async def broker_change_status(
    credit_id: UUID,
    payload: CreditStatusUpdate,
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Allowed broker values: APPROVED / TREATMENT / REJECTED.
    """
    service = CreditService(db)

    await service.get_for_broker(credit_id, broker_id)

    updated = await service.broker_update_status(credit_id, payload.status)
    return CreditOut.model_validate(updated)


@router.post("/credit/{credit_id}/comment", response_model=CreditOut)
async def broker_add_comment(
    credit_id: UUID,
    comment: CreditCommentIn,
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = CreditService(db)

    await service.get_for_broker(credit_id, broker_id)

    updated = await service.add_comment(credit_id, comment.text)
    return CreditOut.model_validate(updated)


@router.get("/applications", response_model=BrokerPaginatedApplicationsOut)
async def broker_list_applications(
    broker_id: UUID = Depends(get_current_broker_id),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    search: Optional[str] = Query(default=None),
    deleted: DeletedFilter = Query(default="active"),
    created_from: Optional[datetime] = Query(default=None),
    created_to: Optional[datetime] = Query(default=None),
    db: AsyncSession = Depends(get_async_db),
):
    """
    A broker can view only their own applications (clients). Includes pagination and filters.
    """

    service = BrokerServicePagination(db)

    items, total = await service.applications_paginated(
        broker_id=broker_id,
        skip=skip,
        limit=limit,
        search=search,
        deleted=deleted,
        created_from=created_from,
        created_to=created_to,
    )

    return BrokerPaginatedApplicationsOut(
        applications=[ApplicationBrokerOut.model_validate(a) for a in items],
        total=total,
    )


# 19. Get credits for month
@router.get("/credits/sum/monthly")
async def get_credits_for_month(
    month: str = Query(..., example="2025-06"),
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    total = await service.get_credits_for_month(broker_id, month)
    return {"value": total}


# 20. Get credits for year
@router.get("/credits/sum/yearly")
async def get_credits_for_year(
    year: int = Query(..., example=2025),
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    data = await service.get_credits_for_year(broker_id, year)
    return {"items": data}


@router.get("/signed/bucket", response_model=BrokerApplicationListOut)
async def get_signed_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(8, ge=1),
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    signed_applications = await service.get_bucket_signed_clients(
        broker_id, skip=skip, limit=limit
    )
    total = len(signed_applications)
    return {
        "applications": [
            ApplicationBrokerOut.model_validate(c) for c in signed_applications
        ],
        "total": total,
    }


# 7. Paginated unsigned clients
@router.get("/unsigned/bucket", response_model=BrokerApplicationListOut)
async def get_unsigned_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(8, ge=1),
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    unsigned_applications = await service.get_bucket_unsigned_clients(
        broker_id, skip=skip, limit=limit
    )
    total = len(unsigned_applications)
    return {
        "applications": [
            ApplicationBrokerOut.model_validate(c) for c in unsigned_applications
        ],
        "total": total,
    }


# 13. Count new clients taken yesterday
@router.get("/new-yesterday/sum", response_model=SimpleIntOut)
async def get_sum_yesterday_new_clients(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    total = await service.get_sum_yesterday_new_applications(broker_id)
    return SimpleIntOut(value=total)


# 14. New clients taken today by broker
@router.get("/new-today", response_model=list[BrokerApplicationNewToday])
async def get_today_new_clients(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    return await service.get_today_new_applications(broker_id)


# 18. Completed credits
@router.get("/credits/sum/completed", response_model=SimpleFloatOut)
async def get_completed_credits_sum(
    broker_id: UUID = Depends(get_current_broker_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = BrokerDashboard(db)
    count = await service.get_sum_completed_credits(broker_id)
    return SimpleFloatOut(value=count)


@router.get(
    "/credit/{credit_id}/payment-items", response_model=list[CreditPaymentItemOut]
)
async def broker_list_payment_items(
    credit_id: UUID,
    user: User = Depends(require_role(PermissionRole.BROKER)),
    db: AsyncSession = Depends(get_async_db),
):
    if not user:
        raise HTTPException(status_code=403, detail="Broker profile not found")

    svc = CreditPaymentItemService(db)
    items = await svc.list_for_broker(credit_id=credit_id, broker_id=user.id)
    return [CreditPaymentItemOut.model_validate(x) for x in items]