from __future__ import annotations

from fastapi import Query, Body, Response, HTTPException, status, APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, Dict, Optional, List
from datetime import date, datetime
from uuid import UUID

from db.session import get_async_db

from app.schemas.entities.credits.credit_reminder import CreditReminderShortOut
from app.schemas.entities.credits.credit_schema import AdminPaginatedCreditsWithReminderOut, \
    AdminCreditShortWithReminder
from app.dependencies.auth import get_current_admin_id
from app.schemas.entities.applications.application_schema import DashboardApplicationAdminOut, \
    DashboardAdminPaginatedApplicationsOut
from app.routes.entities.crud.dashboard.types import AdminPaginatedTeamLeadsOut
from app.models.entities.users.worker import DepartmentEnum
from app.services.entities.admin.admin_pagination import AdminServicePagination
from app.routes.entities.crud.dashboard.types import (
    SimpleIntOut,
    StatusMessage,
    AdminPaginatedWorkersOut,
    AdminPaginatedBrokersOut,
)
from app.schemas.auth.invite_schema import InviteIn, InviteOut
from app.schemas.entities.applications.application_schema import (
    ApplicationAdminOut,
    WorkerApplicationNewToday,
    BrokerApplicationNewToday,
    ApplicationNewToday,
    ApplicationAdminAnalyzeOut,
)
from app.schemas.entities.users.worker_schema import WorkerAdminOut
from app.schemas.entities.users.broker_schema import BrokerAdminOut
from app.schemas.entities.credits.credit_schema import (
    CreditOut,
    CreditCreate,
    CreditUpdate,
    CreditCommentIn,
    CreditStatusUpdate,
    CreditsCountByStatusOut,
    CreditBrokerAmountUpdate,
)
from app.schemas.entities.marketings.promotion_schema import (
    PromotionCreate,
    PromotionUpdate,
    PromotionOut,
    PromotionSummaryOut,
    TopWorkerOut,
)
from app.models.entities.marketing.promotion import PromotionEnum
from app.services.entities.promotion.promotion_service import PromotionService
from app.services.auth.invite_service import InviteService
from app.services.entities.credit.credit_service import CreditService, CreditStatus
from app.schemas.entities.applications.application_schema import (
    ApplicationUpdate,
    ApplicationOut,
    AdminPaginatedApplicationsOut,
)
from app.services.entities.application.application_service import ApplicationService
from app.services.entities.types import DeletedFilter
from app.services.entities.admin.admin_dashboard import AdminDashboard
from app.permissions.checker import require_role
from app.permissions.enums import PermissionRole
from app.services.entities.credit_payment_item.credit_payment_item_service import (
    CreditPaymentItemService,
)
from app.schemas.entities.credits.credit_payment_item import (
    CreditPaymentItemCreate,
    CreditPaymentItemUpdate,
    CreditPaymentItemOut,
)

router = APIRouter(
    tags=["admin:dashboard"],
    dependencies=[Depends(require_role(PermissionRole.ADMIN))],
)


# ───────────────────────────────────────────────
# INVITES
# ───────────────────────────────────────────────
@router.post("/create-invite", response_model=InviteOut)
async def create_invite(data: InviteIn, db: AsyncSession = Depends(get_async_db)):
    raw = await InviteService(db).create_invite(
        role=data.role, expires_at=data.expires_at
    )
    return {"raw": raw}


# ───────────────────────────────────────────────
# GLOBAL SUMMARY
# ───────────────────────────────────────────────
@router.get("/applications/total", response_model=SimpleIntOut)
async def total_applications(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_sum_applications()
    return {"value": total}


@router.get("/credits/total/commission", response_model=SimpleIntOut)
async def total_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_total_commission()
    return {"value": total}


@router.get("/credits/total/broker_commission", response_model=SimpleIntOut)
async def total_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_total_broker_commission()
    return {"value": total}


@router.get("/credits/total/system_commission", response_model=SimpleIntOut)
async def total_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_total_system_commission()
    return {"value": total}


@router.get("/credits/month/commission", response_model=SimpleIntOut)
async def month_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_month_commission()
    return {"value": total}


@router.get("/credits/month/broker_commission", response_model=SimpleIntOut)
async def month_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_month_broker_commission()
    return {"value": total}


@router.get("/credits/month/system_commission", response_model=SimpleIntOut)
async def month_credits(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_month_system_commission()
    return {"value": total}


@router.get("/users/total", response_model=SimpleIntOut)
async def total_users(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_sum_users()
    return {"value": total}


@router.get("/workers/total", response_model=SimpleIntOut)
async def total_workers(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_sum_workers()
    return {"value": total}


@router.get("/brokers/total", response_model=SimpleIntOut)
async def total_brokers(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_sum_brokers()
    return {"value": total}


@router.get("/credits/count", response_model=SimpleIntOut)
async def credits_count(db: AsyncSession = Depends(get_async_db)):
    total = await AdminDashboard(db).get_count_credits()
    return {"value": total}


# ───────────────────────────────────────────────
# DATE RANGE
# ───────────────────────────────────────────────
@router.get("/credits/range", response_model=SimpleIntOut)
async def credits_range(
        date_from: date = Query(...),
        date_to: date = Query(...),
        db: AsyncSession = Depends(get_async_db),
):
    amount = await AdminDashboard(db).get_sum_credits_by_date(date_from, date_to)
    return {"value": amount}


# ───────────────────────────────────────────────
# NEW TODAY — APPLICATIONS
# ───────────────────────────────────────────────
@router.get(
    "/workers/applications/new-today",
    response_model=list[WorkerApplicationNewToday],
)
async def today_new_apps_worker(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_today_new_applications_worker()


@router.get(
    "/workers/applications/new-yesterday",
    response_model=list[WorkerApplicationNewToday],
)
async def yesterday_new_apps_worker(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_yesterday_new_applications_worker()


@router.get(
    "/brokers/applications/new-today",
    response_model=list[BrokerApplicationNewToday],
)
async def today_new_apps_broker(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_today_new_applications_broker()


@router.get(
    "/brokers/applications/new-yesterday",
    response_model=list[BrokerApplicationNewToday],
)
async def yesterday_new_apps_broker(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_yesterday_new_applications_broker()


# ───────────────────────────────────────────────
# NEW WORKERS / BROKERS
# ───────────────────────────────────────────────
@router.get("/workers/new-today", response_model=list[ApplicationNewToday])
async def today_new_workers(db: AsyncSession = Depends(get_async_db)):
    return await AdminDashboard(db).get_today_new_workers()


@router.get(
    "/workers/new-yesterday", response_model=list[ApplicationNewToday]
)
async def yesterday_new_workers(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_yesterday_new_workers()


@router.get("/brokers/new-today", response_model=list[ApplicationNewToday])
async def today_new_brokers(db: AsyncSession = Depends(get_async_db)):
    return await AdminDashboard(db).get_today_new_brokers()


@router.get(
    "/brokers/new-yesterday", response_model=list[ApplicationNewToday]
)
async def yesterday_new_brokers(
        db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_yesterday_new_brokers()


# ───────────────────────────────────────────────
# BUCKET: APPLICATIONS
# ───────────────────────────────────────────────


@router.get("/applications", response_model=DashboardAdminPaginatedApplicationsOut)
async def bucket_applications(
        skip: int = Query(0),
        limit: int = Query(20),
        created_from: Optional[datetime] = Query(None),
        created_to: Optional[datetime] = Query(None),
        deleted: DeletedFilter = Query("active"),
        search: Optional[str] = Query(None),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminServicePagination(db)

    items, total = await service.applications_paginated(
        skip=skip,
        limit=limit,
        created_from=created_from,
        created_to=created_to,
        deleted=deleted,
        search=search,
    )
    return DashboardAdminPaginatedApplicationsOut(
        applications=[DashboardApplicationAdminOut.model_validate(c) for c in items],
        total=total,
    )


@router.get("/applications", response_model=AdminPaginatedApplicationsOut)
async def bucket_applications(
        skip: int = Query(0),
        limit: int = Query(20),
        created_from: Optional[datetime] = Query(None),
        created_to: Optional[datetime] = Query(None),
        deleted: DeletedFilter = Query("active"),
        search: Optional[str] = Query(None),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminServicePagination(db)

    items, total = await service.applications_paginated(
        skip=skip,
        limit=limit,
        created_from=created_from,
        created_to=created_to,
        deleted=deleted,
        search=search,
    )
    return AdminPaginatedApplicationsOut(
        applications=[ApplicationAdminOut.model_validate(c) for c in items],
        total=total,
    )


@router.get("/brokers", response_model=AdminPaginatedBrokersOut)
async def bucket_brokers(
        skip: int = Query(0, ge=0),
        limit: int = Query(20, ge=1),
        deleted: DeletedFilter = Query("all", description="'active' | 'only' | 'all'"),
        db: AsyncSession = Depends(get_async_db),
):
    items, total = await AdminDashboard(db).get_bucket_brokers(
        skip=skip, limit=limit, deleted=deleted
    )
    return {"brokers": items, "total": total}


@router.get("/workers", response_model=AdminPaginatedWorkersOut)
async def bucket_workers(
        skip: int = Query(0, ge=0),
        limit: int = Query(20, ge=1),
        deleted: DeletedFilter = Query("all", description="'active' | 'only' | 'all'"),
        db: AsyncSession = Depends(get_async_db),
):
    items, total = await AdminDashboard(db).get_bucket_workers(
        skip=skip, limit=limit, deleted=deleted
    )
    return {"workers": items, "total": total}


# ───────────────────────────────────────────────
# SINGLE ENTITIES
# ───────────────────────────────────────────────
@router.get("/application/{application_id}", response_model=ApplicationAdminAnalyzeOut)
async def get_application(
        application_id: UUID, db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).get_application(application_id)


@router.get("/worker/{worker_id}", response_model=WorkerAdminOut)
async def get_worker(worker_id: UUID, db: AsyncSession = Depends(get_async_db)):
    return await AdminDashboard(db).get_worker(worker_id)


@router.get("/broker/{broker_id}", response_model=BrokerAdminOut)
async def get_broker(broker_id: UUID, db: AsyncSession = Depends(get_async_db)):
    return await AdminDashboard(db).get_broker(broker_id)


# ───────────────────────────────────────────────
# DELETE / RESTORE USER
# ───────────────────────────────────────────────
@router.patch("/user/{user_id}/deactivate", response_model=StatusMessage)
async def deactivate_user(user_id: UUID, db: AsyncSession = Depends(get_async_db)):
    await AdminDashboard(db).delete_user(user_id)
    return {"status": "deactivated"}


@router.patch("/user/{user_id}/restore", response_model=StatusMessage)
async def restore_user(user_id: UUID, db: AsyncSession = Depends(get_async_db)):
    await AdminDashboard(db).restore_user(user_id, reactivate=True)
    return {"status": "restored"}


@router.patch("/application/{application_id}/deactivate", response_model=StatusMessage)
async def deactivate_application(
        application_id: UUID,
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).delete_application(application_id)
    return {"status": "deactivated"}


@router.delete("/hard/application/{application_id}", response_model=StatusMessage)
async def hard_delete_application(
        application_id: UUID,
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).hard_delete_application(application_id)
    return {"status": "deleted"}


@router.patch("/application/{application_id}/restore", response_model=StatusMessage)
async def restore_application(
        application_id: UUID,
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).restore_application(application_id)
    return {"status": "restored"}


# ───────────────────────────────────────────────
# REASSIGN APPLICATIONS
# ───────────────────────────────────────────────
@router.patch(
    "/application/{application_id}/assign-worker", response_model=StatusMessage
)
async def assign_worker(
        application_id: UUID,
        identifier: Optional[str] = Query(None),
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).worker_assign_application(application_id, identifier)
    return {"status": "reassigned", "worker_identifier": identifier}


@router.patch(
    "/application/{application_id}/assign-broker", response_model=StatusMessage
)
async def assign_broker(
        application_id: UUID,
        identifier: Optional[str] = Query(None),
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).broker_assign_application(application_id, identifier)
    return {"status": "reassigned", "broker_identifier": identifier}


# ───────────────────────────────────────────────
# CREDIT CONTROL
# ───────────────────────────────────────────────
@router.patch("/credit/{credit_id}/force-complete", response_model=StatusMessage)
async def force_complete_credit(
        credit_id: UUID, db: AsyncSession = Depends(get_async_db)
):
    await AdminDashboard(db).force_complete_credit(credit_id)
    return {"status": "completed"}


@router.patch("/credit/{credit_id}/status", response_model=StatusMessage)
async def change_credit_status(
        credit_id: UUID,
        payload: CreditStatusUpdate,
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).change_credit_status(credit_id, payload.status)
    return {"status": "updated", "new_status": payload.status}


# ───────────────────────────────────────────────
# EDIT ENTITIES
# ───────────────────────────────────────────────


@router.patch("/application/{app_id}", response_model=ApplicationOut)
async def edit_application(
        app_id: UUID,
        payload: ApplicationUpdate = Body(...),
        db: AsyncSession = Depends(get_async_db),
):
    service = ApplicationService(db)

    patch = payload.model_dump(exclude_unset=True, exclude_none=True)
    updated = await service.update(app_id, patch)

    return ApplicationOut.model_validate(updated)


@router.patch("/broker/{broker_id}", response_model=StatusMessage)
async def edit_broker(
        broker_id: UUID,
        fields: Dict[str, Any] = Body(...),
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).edit_broker_data(broker_id, fields)
    return {"status": "updated"}


@router.patch("/worker/{worker_id}", response_model=StatusMessage)
async def edit_worker(
        worker_id: UUID,
        fields: Dict[str, Any] = Body(...),
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).edit_worker_data(worker_id, fields)
    return {"status": "updated"}


# --- PROMOTIONS (unchanged) ---
@router.get(
    "/promotions/top-workers",
    response_model=list[TopWorkerOut],
    tags=["admin:promotions"],
)
async def top_workers_by_sum_amount(
        limit: int = Query(3, ge=1, le=20),
        db: AsyncSession = Depends(get_async_db),
):
    return await AdminDashboard(db).top_workers_by_sum_amount(limit=limit)


@router.get(
    "/promotions/summary",
    response_model=list[PromotionSummaryOut],
    tags=["admin:promotions"],
)
async def list_promotions_summary(
        ptype: PromotionEnum | None = Query(None),
        limit: int = Query(12, ge=1, le=200),
        db: AsyncSession = Depends(get_async_db),
):
    return await AdminDashboard(db).list_promotions_summary(ptype=ptype, limit=limit)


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


@router.post("/promotions", response_model=PromotionOut, tags=["admin:promotions"])
async def create_promotion(
        payload: PromotionCreate, db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).create_promotion(payload)


@router.get(
    "/promotions/{promo_id}", response_model=PromotionOut, tags=["admin:promotions"]
)
async def get_promotion(promo_id: UUID, db: AsyncSession = Depends(get_async_db)):
    return await AdminDashboard(db).get_promotion(promo_id)


@router.patch(
    "/promotions/{promo_id}", response_model=PromotionOut, tags=["admin:promotions"]
)
async def update_promotion(
        promo_id: UUID, payload: PromotionUpdate, db: AsyncSession = Depends(get_async_db)
):
    return await AdminDashboard(db).update_promotion(promo_id, payload)


@router.patch(
    "/promotions/{promo_id}/activate",
    response_model=PromotionOut,
    tags=["admin:promotions"],
)
async def activate_promotion(
        promo_id: UUID,
        deactivate_others_same_type: bool = Query(
            False, description="Deactivate other active promotions of the same type"
        ),
        db: AsyncSession = Depends(get_async_db),
):
    return await AdminDashboard(db).activate_promotion(
        promo_id, deactivate_others_same_type=deactivate_others_same_type
    )


@router.patch("/promotions/{promo_id}/deactivate", tags=["admin:promotions"])
async def deactivate_promotion(
        promo_id: UUID, db: AsyncSession = Depends(get_async_db)
):
    await AdminDashboard(db).deactivate_promotion(promo_id)
    return {"status": "deactivated", "id": str(promo_id)}


@router.delete("/promotions/{promotion_id}", status_code=204, tags=["admin:promotions"])
async def soft_delete_promotion(
        promotion_id: UUID, db: AsyncSession = Depends(get_async_db)
):
    await PromotionService.soft_delete(db, promotion_id)
    return Response(status_code=204)


# ───────────────────────────────────────────────
# CREDIT LIST / UPDATE / DELETE
# ───────────────────────────────────────────────


@router.post("/credit", response_model=CreditOut)
async def admin_create_credit(
        payload: CreditCreate, db: AsyncSession = Depends(get_async_db)
):
    service = CreditService(db)
    credit = await service.create(payload)
    return CreditOut.model_validate(credit)


@router.get("/credit/{credit_id}", response_model=CreditOut)
async def admin_get_credit(credit_id: UUID, db: AsyncSession = Depends(get_async_db)):
    credit = await CreditService(db).get_by_id(credit_id)
    if not credit:
        raise HTTPException(404, "Credit not found")
    return CreditOut.model_validate(credit)


@router.get(
    "/credits",
    response_model=AdminPaginatedCreditsWithReminderOut,
)
async def admin_list_credits(
        skip: int = Query(0),
        limit: int = Query(20),
        statuses: List[CreditStatus] | None = Query(None),
        created_from: Optional[datetime] = Query(None),
        created_to: Optional[datetime] = Query(None),
        deleted: DeletedFilter = Query("active"),
        search: Optional[str] = Query(None),
        admin_id: UUID = Depends(get_current_admin_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminServicePagination(db)

    items, total = await service.credits_paginated(
        skip=skip,
        limit=limit,
        admin_id=admin_id,
        statuses=statuses,
        created_from=created_from,
        created_to=created_to,
        deleted=deleted,
        search=search,
    )

    credits: list[AdminCreditShortWithReminder] = []

    for credit in items:
        data = AdminCreditShortWithReminder.model_validate(credit).model_dump()

        data["my_reminder"] = (
            CreditReminderShortOut.model_validate(credit.reminders[0])
            if credit.reminders
            else None
        )

        credits.append(AdminCreditShortWithReminder(**data))

    return AdminPaginatedCreditsWithReminderOut(
        credits=credits,
        total=total,
    )


@router.patch("/credit/{credit_id}", response_model=CreditOut)
async def admin_update_credit(
        credit_id: UUID,
        payload: CreditUpdate,
        db: AsyncSession = Depends(get_async_db),
):
    updated = await CreditService(db).update(credit_id, payload)
    return CreditOut.model_validate(updated)


@router.patch("/credit/{credit_id}/broker-amount", status_code=204)
async def admin_update_credit_broker_amount(
        credit_id: UUID,
        payload: CreditBrokerAmountUpdate,
        db: AsyncSession = Depends(get_async_db),
):
    await AdminDashboard(db).update_broker_amount(
        credit_id=credit_id,
        broker_amount=payload.broker_amount,
    )
    return Response(status_code=204)


@router.post("/credit/{credit_id}/comment", response_model=CreditOut)
async def admin_add_comment(
        credit_id: UUID,
        comment: CreditCommentIn,
        db: AsyncSession = Depends(get_async_db),
):
    updated = await CreditService(db).add_comment(credit_id, comment.text)
    return CreditOut.model_validate(updated)


@router.delete("/credit/{credit_id}", status_code=204)
async def admin_delete_credit(
        credit_id: UUID, db: AsyncSession = Depends(get_async_db)
):
    await CreditService.delete(db, credit_id)
    return Response(status_code=204)


@router.get("/credits/sum/yearly")
async def credits_sum_yearly(
        year: int = Query(..., example=2025),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)
    items = await service.get_credits_for_year(year)
    return items


@router.get("/credits/sum/monthly")
async def credits_sum_monthly(
        month: str = Query(..., example="2025-06"),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)
    items = await service.get_credits_for_month(month)
    return items


@router.get("/credits/count/by-status", response_model=CreditsCountByStatusOut)
async def admin_credits_count_by_status(db: AsyncSession = Depends(get_async_db)):
    counts = await AdminDashboard(db).get_credits_count_by_status()
    return CreditsCountByStatusOut(counts=counts)


# --- FILTER BUCKETS with is_deleted ---
@router.get(
    "/applications/filter/bucket/",
    response_model=AdminPaginatedApplicationsOut,
    summary="Paginated client list with filters",
)
async def filter_bucket_applications_of_admins(
        skip: int = Query(0, ge=0, description="Number of records to skip"),
        limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
        email: str | None = Query(None, description="Email fragment"),
        phone: str | None = Query(None, description="Phone number fragment"),
        full_name: str | None = Query(None, description="Full-name fragment"),
        is_deleted: bool | None = Query(
            None, description="true for deleted, false for active, None for all"
        ),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)
    applications, total = await service.filter_bucket_applications(
        skip=skip,
        limit=limit,
        email=email,
        phone=phone,
        full_name=full_name,
        is_deleted=is_deleted,
    )
    return {"applications": applications, "total": total}


@router.get(
    "/workers/filter/bucket/",
    response_model=AdminPaginatedWorkersOut,
    summary="Paginated worker list with filters",
)
async def filter_bucket_workers_for_admins(
        skip: int = Query(0, ge=0, description="Number of records to skip"),
        limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
        email: str | None = Query(None, description="Email fragment"),
        username: str | None = Query(None, description="Username fragment"),
        is_deleted: bool | None = Query(
            None, description="true for deleted, false for active, None for all"
        ),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)
    workers, total = await service.filter_bucket_workers(
        skip=skip, limit=limit, email=email, username=username, is_deleted=is_deleted
    )
    return {"workers": workers, "total": total}


@router.get(
    "/brokers/filter/bucket/",
    response_model=AdminPaginatedBrokersOut,
    summary="Paginated broker list with filters",
)
async def filter_bucket_brokers_for_admins(
        skip: int = Query(0, ge=0, description="Number of records to skip"),
        limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
        email: str | None = Query(None, description="Email fragment"),
        company_name: str | None = Query(None, description="Company-name fragment"),
        region: str | None = Query(None, description="Region fragment"),
        is_deleted: bool | None = Query(
            None, description="true for deleted, false for active, None for all"
        ),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)
    brokers, total = await service.filter_bucket_brokers(
        skip=skip,
        limit=limit,
        email=email,
        company_name=company_name,
        region=region,
        is_deleted=is_deleted,
    )
    return {"brokers": brokers, "total": total}

@router.get(
    "/teamleads/filter/bucket",
    response_model=AdminPaginatedTeamLeadsOut,
    summary="Paginated broker list with filters",
)
async def filter_bucket_brokers_for_admins(
        skip: int = Query(0, ge=0, description="Number of records to skip"),
        limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
        email: str | None = Query(None, description="Email fragment"),
        username: str | None = Query(None, description="Username"),
        departament: DepartmentEnum | None = Query(None, description="Department"),
        public_code: str | None = Query(None, description="Public code"),
        is_deleted: bool | None = Query(None, description="Account activity flag"),
        db: AsyncSession = Depends(get_async_db),
):
    service = AdminDashboard(db)

    teamleads, total = await service.filter_bucket_teamleads(
        skip=skip,
        limit=limit,
        email=email,
        username=username,
        departament=departament,
        public_code=public_code,
        is_deleted=is_deleted,
    )

    return {"team_leads": teamleads, "total": total}


@router.get(
    "/credit/{credit_id}/payment-items", response_model=list[CreditPaymentItemOut]
)
async def admin_list_payment_items(
        credit_id: UUID,
        db: AsyncSession = Depends(get_async_db),
):
    svc = CreditPaymentItemService(db)
    items = await svc.list(credit_id)
    return [CreditPaymentItemOut.model_validate(x) for x in items]


@router.post(
    "/credit/{credit_id}/payment-items",
    response_model=CreditPaymentItemOut,
    status_code=status.HTTP_201_CREATED,
)
async def admin_create_payment_item(
        credit_id: UUID,
        body: CreditPaymentItemCreate,
        db: AsyncSession = Depends(get_async_db),
):
    svc = CreditPaymentItemService(db)
    item = await svc.create(credit_id, body)
    return CreditPaymentItemOut.model_validate(item)


@router.patch(
    "/credit/{credit_id}/payment-items/{item_id}",
    response_model=CreditPaymentItemOut,
)
async def admin_patch_payment_item(
        credit_id: UUID,
        item_id: UUID,
        body: CreditPaymentItemUpdate,
        db: AsyncSession = Depends(get_async_db),
):
    svc = CreditPaymentItemService(db)
    item = await svc.patch(credit_id, item_id, body)
    return CreditPaymentItemOut.model_validate(item)


@router.delete(
    "/credit/{credit_id}/payment-items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def admin_delete_payment_item(
        credit_id: UUID,
        item_id: UUID,
        db: AsyncSession = Depends(get_async_db),
):
    svc = CreditPaymentItemService(db)
    await svc.delete(credit_id, item_id)
    return None
