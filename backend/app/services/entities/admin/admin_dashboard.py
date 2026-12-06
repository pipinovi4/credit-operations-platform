from __future__ import annotations

import re
from datetime import datetime, UTC, timedelta, date

from typing import Sequence, Any, Mapping, Optional, Tuple
from uuid import UUID
from sqlalchemy import (
    select,
    func,
    extract,
    update,
    and_,
    or_,
    cast,
    literal_column,
    exists,
    desc,
    delete
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from datetime import timezone

from app.services.entities.credit import CreditService
from app.services.entities.types import DeletedFilter
from app.models.entities.applications.application import Application
from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.users.user import User
from app.models.entities.users.worker import Worker, DepartmentEnum
from app.models.entities.users.broker import Broker
from app.utils.decorators import handle_exceptions
from app.models.entities.users.teamlead import TeamLead
from app.schemas.entities.applications.application_schema import (
    ApplicationAdminOut,
    WorkerApplicationNewToday,
    BrokerApplicationNewToday,
    ApplicationNewToday,
    ApplicationAdminAnalyzeOut,
)
from app.schemas.entities.users.worker_schema import WorkerAdminOut
from app.schemas.entities.users.broker_schema import BrokerAdminOut
from app.schemas.entities.marketings.promotion_schema import (
    PromotionCreate,
    PromotionUpdate,
    PromotionSummaryOut,
    TopWorkerOut,
)
from app.schemas.entities.users.teamlead_schema import TeamLeadAdminOut
from app.models.entities.marketing.promotion import Promotion, PromotionEnum
from app.services.resolve_identity import resolve_id_by_email_or_username


def to_naive_utc(dt: datetime) -> datetime:
    # aware -> naive UTC
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt  # already naive


def _next_month_start(now: datetime) -> datetime:
    """First moment of the month after `now` (handles December)."""
    if now.month == 12:
        return datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
    return datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)


class AdminDashboard:
    """
    NEW version — Application-centric system.
    Everything now works on:
        Application + Credit + User(Worker/Broker)
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─────────────────────────────
    # 📊 GLOBAL AGGREGATES (OK)
    # ─────────────────────────────

    @handle_exceptions()
    async def get_total_commission(
            self,
    ) -> float:
        stmt = select(func.coalesce(func.sum(Credit.total_amount), 0.0)).where(
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_total_broker_commission(
            self,
    ) -> float:
        stmt = select(func.coalesce(func.sum(Credit.broker_amount), 0.0)).where(
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_total_system_commission(
            self,
    ) -> float:
        stmt = select(func.coalesce(func.sum(Credit.approved_amount), 0.0)).where(
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_month_commission(self) -> float:
        now = datetime.now(timezone.utc)
        date_from = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        date_to = _next_month_start(now)

        df = to_naive_utc(date_from)
        dt = to_naive_utc(date_to)

        stmt = select(func.coalesce(func.sum(Credit.total_amount), 0.0)).where(
            Credit.issued_at >= df,
            Credit.issued_at < dt,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_month_broker_commission(self) -> float:
        now = datetime.now(timezone.utc)
        date_from = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        date_to = _next_month_start(now)

        df = to_naive_utc(date_from)
        dt = to_naive_utc(date_to)

        stmt = select(func.coalesce(func.sum(Credit.broker_amount), 0.0)).where(
            Credit.issued_at >= df,
            Credit.issued_at < dt,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_month_system_commission(self) -> float:
        now = datetime.now(timezone.utc)
        date_from = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
        date_to = _next_month_start(now)

        df = to_naive_utc(date_from)
        dt = to_naive_utc(date_to)

        stmt = select(func.coalesce(func.sum(Credit.approved_amount), 0.0)).where(
            Credit.issued_at >= df,
            Credit.issued_at < dt,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )

        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_sum_users(self) -> int:
        stmt = select(func.count(User.id))
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_sum_applications(self) -> int:
        stmt = select(func.count(Application.id))
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_sum_brokers(self) -> int:
        stmt = select(func.count(Broker.id))
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_sum_workers(self) -> int:
        stmt = select(func.count(Worker.id))
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_count_credits(self) -> int:
        stmt = select(func.count(Credit.id)).where(
            Credit.status == "completed", Credit.is_deleted == False
        )
        return (await self.db.execute(stmt)).scalar_one()

    # ─────────────────────────────
    # 📅 DATE RANGE
    # ─────────────────────────────

    @handle_exceptions()
    async def get_sum_credits_by_date(self, date_from: date, date_to: date) -> float:
        stmt = select(func.coalesce(func.sum(Credit.approved_amount), 0.0)).where(
            Credit.issued_at.between(date_from, date_to)
        )
        return (await self.db.execute(stmt)).scalar_one()

    # ─────────────────────────────
    # 👷 WORKER NEW TODAY/YESTERDAY (Applications)
    # ─────────────────────────────

    @handle_exceptions()
    async def get_today_new_applications_worker(
            self,
    ) -> list[WorkerApplicationNewToday]:
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = select(Application).where(Application.taken_at_worker >= today_start)
        apps = (await self.db.execute(stmt)).scalars().all()
        return [
            WorkerApplicationNewToday(id=a.id, taken_at_worker=a.taken_at_worker)
            for a in apps
        ]

    @handle_exceptions()
    async def get_yesterday_new_applications_worker(
            self,
    ) -> list[WorkerApplicationNewToday]:
        now = datetime.now(UTC)
        y_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=1
        )
        y_end = y_start + timedelta(days=1)

        stmt = select(Application).where(
            Application.taken_at_worker >= y_start, Application.taken_at_worker < y_end
        )
        apps = (await self.db.execute(stmt)).scalars().all()
        return [
            WorkerApplicationNewToday(id=a.id, taken_at_worker=a.taken_at_worker)
            for a in apps
        ]

    # ─────────────────────────────
    # 🧑‍💼 BROKER NEW TODAY/YESTERDAY
    # ─────────────────────────────

    @handle_exceptions()
    async def get_today_new_applications_broker(
            self,
    ) -> list[BrokerApplicationNewToday]:
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        stmt = select(Application).where(Application.taken_at_broker >= today_start)
        apps = (await self.db.execute(stmt)).scalars().all()
        return [
            BrokerApplicationNewToday(id=a.id, taken_at_broker=a.taken_at_broker)
            for a in apps
        ]

    @handle_exceptions()
    async def get_yesterday_new_applications_broker(
            self,
    ) -> list[BrokerApplicationNewToday]:
        now = datetime.now(UTC)
        y_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=1
        )
        y_end = y_start + timedelta(days=1)

        stmt = select(Application).where(
            Application.taken_at_broker >= y_start, Application.taken_at_broker < y_end
        )
        apps = (await self.db.execute(stmt)).scalars().all()
        return [
            BrokerApplicationNewToday(id=a.id, taken_at_broker=a.taken_at_broker)
            for a in apps
        ]

    # ─────────────────────────────
    # 👨‍💻 NEW WORKERS / BROKERS
    # ─────────────────────────────

    @handle_exceptions()
    async def get_today_new_workers(self) -> list[ApplicationNewToday]:
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = select(Worker).where(Worker.created_at >= today_start)
        workers = (await self.db.execute(stmt)).scalars().all()
        return [ApplicationNewToday(id=w.id, created_at=w.created_at) for w in workers]

    @handle_exceptions()
    async def get_yesterday_new_workers(self) -> list[ApplicationNewToday]:
        now = datetime.now(UTC)
        y_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=1
        )
        y_end = y_start + timedelta(days=1)

        stmt = select(Worker).where(
            Worker.created_at >= y_start, Worker.created_at < y_end
        )
        workers = (await self.db.execute(stmt)).scalars().all()
        return [ApplicationNewToday(id=w.id, created_at=w.created_at) for w in workers]

    @handle_exceptions()
    async def get_today_new_brokers(self) -> list[ApplicationNewToday]:
        today_start = datetime.now(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = select(Broker).where(Broker.created_at >= today_start)
        brokers = (await self.db.execute(stmt)).scalars().all()
        return [ApplicationNewToday(id=b.id, created_at=b.created_at) for b in brokers]

    @handle_exceptions()
    async def get_yesterday_new_brokers(self) -> list[ApplicationNewToday]:
        now = datetime.now(UTC)
        y_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=1
        )
        y_end = y_start + timedelta(days=1)

        stmt = select(Broker).where(
            Broker.created_at >= y_start, Broker.created_at < y_end
        )
        brokers = (await self.db.execute(stmt)).scalars().all()
        return [ApplicationNewToday(id=b.id, created_at=b.created_at) for b in brokers]

    # ─────────────────────────────
    # 📦 BUCKET APPLICATIONS
    # ─────────────────────────────

    @handle_exceptions()
    async def get_bucket_applications(
            self,
            skip: int = 0,
            limit: int = 20,
            search: Optional[str] = None,
            deleted: DeletedFilter = "all",
    ) -> Tuple[list[ApplicationAdminOut], int]:
        where_clause = self._applications_search_clause(search)

        # deleted filter
        if deleted == "active":
            deleted_clause = Application.is_deleted.is_(False)
        elif deleted == "only":
            deleted_clause = Application.is_deleted.is_(True)
        else:
            deleted_clause = None

        final = where_clause
        if deleted_clause is not None:
            final = and_(final, deleted_clause) if final is not None else deleted_clause

        # Count
        count_stmt = select(func.count()).select_from(Application)
        if final is not None:
            count_stmt = count_stmt.where(final)
        total = (await self.db.execute(count_stmt)).scalar_one()

        # Data
        stmt = select(Application)
        if final is not None:
            stmt = stmt.where(final)

        stmt = stmt.order_by(Application.created_at.desc()).offset(skip).limit(limit)

        apps = (await self.db.execute(stmt)).scalars().all()
        return [ApplicationAdminOut.model_validate(a) for a in apps], total

    @handle_exceptions()
    async def get_bucket_brokers(
            self, skip: int = 0, limit: int = 20, deleted: DeletedFilter = "all"
    ) -> Tuple[list[BrokerAdminOut], int]:
        rows, total = await self._paginate_with_total(
            Broker,
            skip=skip,
            limit=limit,
            where_clause=None,
            order_by=Broker.created_at.desc(),
            deleted=deleted,  # ⟵ new
        )
        return [BrokerAdminOut.model_validate(r) for r in rows], total

    @handle_exceptions()
    async def get_bucket_workers(
            self, skip: int = 0, limit: int = 20, deleted: DeletedFilter = "all"
    ) -> Tuple[list[WorkerAdminOut], int]:
        rows, total = await self._paginate_with_total(
            Worker,
            skip=skip,
            limit=limit,
            where_clause=None,
            order_by=Worker.created_at.desc(),
            deleted=deleted,  # ⟵ new
        )
        return [WorkerAdminOut.model_validate(r) for r in rows], total

    # ─────────────────────────────
    # SINGLE ENTITY FETCH
    # ─────────────────────────────

    @handle_exceptions()
    async def get_application(self, application_id: UUID) -> ApplicationAdminAnalyzeOut:
        stmt = (
            select(Application)
            .where(Application.id == application_id)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )
        app = (await self.db.execute(stmt)).scalar_one_or_none()
        if not app:
            raise HTTPException(status_code=404, detail="Application not found")
        return ApplicationAdminAnalyzeOut.model_validate(app)

    @handle_exceptions()
    async def get_worker(self, worker_id: UUID):
        stmt = (
            select(Worker)
            .where(Worker.id == worker_id)
            .options(selectinload(Worker.applications))
        )
        worker = (await self.db.execute(stmt)).scalar_one_or_none()
        if not worker:
            raise HTTPException(status_code=404, detail="Worker not found")
        return WorkerAdminOut.model_validate(worker)

    @handle_exceptions()
    async def get_broker(self, broker_id: UUID):
        stmt = (
            select(Broker)
            .where(Broker.id == broker_id)
            .options(selectinload(Broker.applications))
        )
        broker = (await self.db.execute(stmt)).scalar_one_or_none()
        if not broker:
            raise HTTPException(status_code=404, detail="Broker not found")
        return BrokerAdminOut.model_validate(broker)

    # ─────────────────────────────
    # USER DELETE / RESTORE
    # ─────────────────────────────

    @handle_exceptions()
    async def delete_user(self, user_id: UUID) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_deleted=True, deleted_at=datetime.now(UTC))
        )
        await self.db.commit()

    @handle_exceptions()
    async def delete_application(self, application_id: UUID) -> None:
        res = await self.db.execute(
            update(Application)
            .where(Application.id == application_id)
            .values(is_deleted=True, deleted_at=datetime.now(UTC))
        )
        if res.rowcount == 0:
            raise HTTPException(404, "Application not found or already deleted")

        await self.db.commit()

    @handle_exceptions()
    async def hard_delete_application(self, application_id: UUID) -> None:
        result = await self.db.execute(
            delete(Application)
            .where(Application.id == application_id)
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Application not found"
            )

        await self.db.commit()

    @handle_exceptions()
    async def restore_user(self, user_id: UUID, *, reactivate: bool = False) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_deleted=False, deleted_at=None)
        )
        await self.db.commit()

    @handle_exceptions()
    async def restore_application(
            self, application_id: UUID, *, reactivate: bool = False
    ) -> None:
        values = {
            "is_deleted": False,
            "deleted_at": None,
        }

        if reactivate:
            values["is_active"] = True

        result = await self.db.execute(
            update(Application).where(Application.id == application_id).values(**values)
        )

        if result.rowcount == 0:
            raise ValueError("Application not found or already restored")

        await self.db.commit()

    # ─────────────────────────────
    # REASSIGNMENTS
    # ─────────────────────────────

    @handle_exceptions()
    async def worker_assign_application(
            self, application_id: UUID, identifier: str | None
    ):
        new_worker_id = None

        if identifier is not None:
            ident = identifier.strip()
            if ident:  # search when non-empty
                new_worker_id = await resolve_id_by_email_or_username(
                    self.db, model=Worker, identifier=ident
                )
                if not new_worker_id:
                    raise HTTPException(404, "Invalid name or email")

        await self.db.execute(
            update(Application)
            .where(Application.id == application_id)
            .values(
                worker_id=new_worker_id,
                taken_at_worker=datetime.now(UTC) if new_worker_id else None,
            )
        )
        await self.db.commit()

    @handle_exceptions()
    async def broker_assign_application(
            self, application_id: UUID, identifier: str | None
    ):
        new_broker_id = None

        if identifier is not None:
            ident = identifier.strip()
            if ident:
                new_broker_id = await resolve_id_by_email_or_username(
                    self.db, model=Broker, identifier=ident
                )
                if not new_broker_id:
                    raise HTTPException(404, "Invalid name or email")

        await self.db.execute(
            update(Application)
            .where(Application.id == application_id)
            .values(
                broker_id=new_broker_id,
                taken_at_broker=datetime.now(UTC) if new_broker_id else None,
            )
        )
        await self.db.commit()

    # ─────────────────────────────
    # 📈 CREDIT STATS — COUNT ACTIVE, COMPLETED
    # ─────────────────────────────
    @handle_exceptions()
    async def get_credits_count_by_status(self) -> dict:
        stmt = (
            select(Credit.status, func.count(Credit.id))
            .where(Credit.is_deleted == False)
            .group_by(Credit.status)
        )
        rows = (await self.db.execute(stmt)).all()

        out = {s: 0 for s in CreditStatus}
        for status, cnt in rows:
            out[status] = int(cnt)
        return out

    # ─────────────────────────────
    # 📅 MONTHLY & YEARLY SUMMARIES (Application-based)
    # ─────────────────────────────

    def _dialect(self) -> str:
        return (self.db.bind and self.db.bind.dialect.name) or "postgresql"

    @handle_exceptions()
    async def get_credits_for_month(self, month: str) -> list[dict[str, Any]]:
        """
        month example: "2025-03"
        Returns list: [{date, amount}]
        """
        try:
            year, m = map(int, month.split("-"))
            start_date = date(year, m, 1)
            end_date = date(year + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1)
        except Exception:
            raise ValueError("Invalid month format. Expected YYYY-MM")

        # Day-key differs for sqlite
        if self._dialect() == "sqlite":
            day_key = func.strftime("%Y-%m-%d", Credit.issued_at)
        else:
            day_key = func.date(Credit.issued_at)

        stmt = (
            select(
                day_key.label("day"),
                func.coalesce(func.sum(Credit.total_amount), 0.0).label("total"),
            )
            .where(
                Credit.is_deleted.is_(False),
                Credit.status == CreditStatus.COMPLETED,  # ✅ IMPORTANT
                Credit.issued_at >= start_date,
                Credit.issued_at < end_date,
            )
            .group_by(day_key)
            .order_by(day_key)
        )

        rows = (await self.db.execute(stmt)).all()

        totals = {}
        for day_value, total in rows:
            d = (
                date.fromisoformat(day_value)
                if isinstance(day_value, str)
                else day_value
            )
            totals[d] = float(total)

        out = []
        for i in range((end_date - start_date).days):
            cur = start_date + timedelta(days=i)
            out.append(
                {"date": cur.isoformat(), "amount": round(totals.get(cur, 0.0), 2)}
            )
        return out

    @handle_exceptions()
    async def get_credits_for_year(self, year: int) -> list[dict[str, Any]]:
        """
        Returns: list of 12 items:
            [{"month": "01", "amount": ...}, ...]
        """
        if self._dialect() == "sqlite":
            month_key = func.cast(func.strftime("%m", Credit.issued_at), int)
            year_cond = func.strftime("%Y", Credit.issued_at) == str(year)
        else:
            month_key = extract("month", Credit.issued_at)
            year_cond = extract("year", Credit.issued_at) == year

        stmt = (
            select(
                month_key.label("month"),
                func.coalesce(func.sum(Credit.total_amount), 0.0).label("total"),
            )
            .where(
                Credit.is_deleted.is_(False),
                Credit.status == CreditStatus.COMPLETED,  # ✅ IMPORTANT
                year_cond,
            )
            .group_by(month_key)
            .order_by(month_key)
        )

        rows = (await self.db.execute(stmt)).all()
        totals = {int(m): float(total) for m, total in rows}

        out = []
        for m in range(1, 13):
            out.append(
                {
                    "month": f"{m:02d}",
                    "amount": round(totals.get(m, 0.0), 2),
                }
            )
        return out

    # ─────────────────────────────
    # 🏆 TOP WORKERS BY CREDIT COUNT
    # ─────────────────────────────

    @handle_exceptions()
    async def top_workers_by_sum_amount(self, *, limit: int = 3) -> list[TopWorkerOut]:
        total = func.coalesce(func.sum(Credit.approved_amount), 0).label(
            "credits_sum_amount"
        )
        cnt = func.count(Credit.id).label("credits_count")

        stmt = (
            select(
                Credit.worker_id.label("worker_id"),
                Worker.username.label("username"),
                total,
                cnt,
            )
            .join(Worker, Worker.id == Credit.worker_id)
            .where(
                Credit.worker_id.isnot(None),
                Credit.is_deleted.is_(False),
                Credit.status == CreditStatus.COMPLETED,  # for issued credits
            )
            .group_by(Credit.worker_id, Worker.username)
            .order_by(desc(total), desc(cnt))  # 1) by amount; use count as the tie-breaker
            .limit(limit)
        )

        rows = (await self.db.execute(stmt)).all()

        return [
            TopWorkerOut(
                worker_id=r.worker_id,
                username=r.username,
                credits_sum_amount=float(r.credits_sum_amount),
                credits_count=int(r.credits_count),
            )
            for r in rows
        ]

    # ─────────────────────────────
    # 🎯 PROMOTIONS — CRUD & SUMMARY
    # ─────────────────────────────

    @handle_exceptions()
    async def create_promotion(self, payload: PromotionCreate) -> Promotion:
        promo = Promotion(**payload.model_dump())
        self.db.add(promo)
        await self.db.commit()
        await self.db.refresh(promo)
        return promo

    @handle_exceptions()
    async def update_promotion(
            self, promo_id: UUID, payload: PromotionUpdate
    ) -> Promotion:
        promo = await self.db.get(Promotion, promo_id)
        if not promo:
            raise HTTPException(404, "Promotion not found")

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(promo, k, v)

        await self.db.commit()
        await self.db.refresh(promo)
        return promo

    @handle_exceptions()
    async def deactivate_promotion(self, promo_id: UUID) -> None:
        promo = await self.db.get(Promotion, promo_id)
        if not promo:
            raise HTTPException(404, "Promotion not found")

        promo.is_active = False
        await self.db.commit()

    @handle_exceptions()
    async def activate_promotion(
            self, promo_id: UUID, *, deactivate_others_same_type: bool = False
    ) -> Promotion:
        promo = await self.db.get(Promotion, promo_id)
        if not promo:
            raise HTTPException(404, "Promotion not found")

        if deactivate_others_same_type:
            await self.db.execute(
                update(Promotion)
                .where(
                    Promotion.id != promo_id,
                    Promotion.promotion_type == promo.promotion_type,
                    Promotion.is_active.is_(True),
                )
                .values(is_active=False)
            )

        promo.is_active = True
        await self.db.commit()
        await self.db.refresh(promo)
        return promo

    @handle_exceptions()
    async def list_promotions(
            self,
            *,
            is_active: bool | None = None,
            ptype: PromotionEnum | None = None,
            limit: int = 50,
    ) -> list[Promotion]:
        stmt = select(Promotion).order_by(Promotion.created_at.desc()).limit(limit)
        if is_active is not None:
            stmt = stmt.where(Promotion.is_active.is_(is_active))
        if ptype is not None:
            stmt = stmt.where(Promotion.promotion_type == ptype)

        return list((await self.db.execute(stmt)).scalars().all())

    @handle_exceptions()
    async def list_promotions_summary(
            self, *, ptype: PromotionEnum | None = None, limit: int = 12
    ) -> list[PromotionSummaryOut]:
        promos = await self.list_promotions(is_active=True, ptype=ptype, limit=limit)
        return [
            PromotionSummaryOut(
                id=p.id,
                promotion_type=p.promotion_type,
                is_active=p.is_active,
                created_at=p.created_at,
                description=p.description,
            )
            for p in promos
        ]

    @handle_exceptions()
    async def get_promotion(self, promo_id: UUID) -> Promotion:
        promo = await self.db.get(Promotion, promo_id)
        if not promo:
            raise HTTPException(404, "Promotion not found")
        return promo

    # ─────────────────────────────
    # 📦 BUCKET — WORKERS (with filters)
    # ─────────────────────────────

    # ---------- search builder for clients ----------
    # ---------- search builder for applications ----------
    @staticmethod
    def _applications_search_clause(search: str):
        if not search:
            return None

        terms = [t.strip() for t in re.split(r"[\s,]+", search) if t.strip()]
        if not terms:
            return None

        # JSONB fields (text)
        full_name = Application.data.op("->>")("full_name")
        email = Application.data.op("->>")("email")
        phone = Application.data.op("->>")("phone")
        reg_address = Application.data.op("->>")("reg_address")
        fact_address = Application.data.op("->>")("fact_address")  # when present
        telegram_id_txt = cast(Application.telegram_id, func.text)

        phone_norm = func.regexp_replace(phone, r"[^0-9]", "", "g")

        and_groups = []
        for t in terms:
            like = f"%{t}%"
            digits = re.sub(r"\D", "", t)

            disj = [
                full_name.ilike(like),
                email.ilike(like),
                phone.ilike(like),
                reg_address.ilike(like),
                fact_address.ilike(like),
                telegram_id_txt.ilike(like),
            ]

            if digits:
                disj.append(phone_norm.ilike(f"%{digits}%"))

            # exact UUID match (application id)
            try:
                uid = UUID(t)
                disj.append(Application.id == uid)
            except Exception:
                pass

            and_groups.append(or_(*disj))

        return and_(*and_groups)

    # ---------- buckets with TRUE totals ----------
    @handle_exceptions()
    async def get_bucket_applications(
            self,
            skip: int = 0,
            limit: int = 20,
            search: Optional[str] = None,
            deleted: DeletedFilter = "all",
    ) -> Tuple[list["ApplicationAdminOut"], int]:
        where_clause = self._applications_search_clause(search) if search else None

        rows, total = await self._paginate_with_total(
            Application,
            skip=skip,
            limit=limit,
            where_clause=where_clause,
            order_by=Application.created_at.desc(),
            deleted=deleted,
        )
        return [ApplicationAdminOut.model_validate(r) for r in rows], total

    @handle_exceptions()
    async def get_bucket_brokers(
            self, skip: int = 0, limit: int = 20, deleted: DeletedFilter = "all"
    ) -> Tuple[list[BrokerAdminOut], int]:
        rows, total = await self._paginate_with_total(
            Broker,
            skip=skip,
            limit=limit,
            where_clause=None,
            order_by=Broker.created_at.desc(),
            deleted=deleted,  # ⟵ new
        )
        return [BrokerAdminOut.model_validate(r) for r in rows], total

    @handle_exceptions()
    async def get_bucket_workers(
            self, skip: int = 0, limit: int = 20, deleted: DeletedFilter = "all"
    ) -> Tuple[list[WorkerAdminOut], int]:
        rows, total = await self._paginate_with_total(
            Worker,
            skip=skip,
            limit=limit,
            where_clause=None,
            order_by=Worker.created_at.desc(),
            deleted=deleted,  # ⟵ new
        )
        return [WorkerAdminOut.model_validate(r) for r in rows], total

    # ─────────────────────────────
    # 🔧 EDIT USER + APPLICATION / BROKER / WORKER
    # ─────────────────────────────

    async def _edit_user_and_entity(
            self, model, entity_id: UUID, fields: Mapping[str, Any]
    ) -> None:
        """
        Generic updater that edits User table + model table (Application/Broker/Worker).
        """
        if not fields:
            return

        # user fields (email, is_active, username)
        user_fields = {}
        for key in ("email", "is_active", "username"):
            if key in fields:
                user_fields[key] = fields[key]

        model_fields = dict(fields)
        model_fields = {
            k: v for k, v in model_fields.items() if k in model.__table__.columns
        }
        for k in user_fields:
            model_fields.pop(k, None)

        # Update User
        if user_fields:
            await self.db.execute(
                update(User).where(User.id == entity_id).values(**user_fields)
            )

        # Update model (Application / Broker / Worker)
        if model_fields:
            await self.db.execute(
                update(model).where(model.id == entity_id).values(**model_fields)
            )

        await self.db.commit()

    @handle_exceptions()
    async def edit_application_data(
            self, app_id: UUID, fields: Mapping[str, Any]
    ) -> None:
        await self._edit_user_and_entity(Application, app_id, fields)

    @handle_exceptions()
    async def edit_broker_data(
            self, broker_id: UUID, fields: Mapping[str, Any]
    ) -> None:
        await self._edit_user_and_entity(Broker, broker_id, fields)

    @handle_exceptions()
    async def edit_worker_data(
            self, worker_id: UUID, fields: Mapping[str, Any]
    ) -> None:
        await self._edit_user_and_entity(Worker, worker_id, fields)

    # ─────────────────────────────
    # 🔧 CREDIT CONTROL
    # ─────────────────────────────

    @handle_exceptions()
    async def force_complete_credit(self, credit_id: UUID) -> None:
        """
        Mark credits fully paid + set completed.
        """
        await self.db.execute(
            update(Credit)
            .where(Credit.id == credit_id)
            .values(
                paid_amount=Credit.total_amount,
                status=CreditStatus.COMPLETED,
                last_payment_at=datetime.now(UTC),
            )
        )
        await self.db.commit()

    @handle_exceptions()
    async def change_credit_status(self, credit_id: UUID, status: str) -> None:
        """
        Direct status override.
        """
        await self.db.execute(
            update(Credit).where(Credit.id == credit_id).values(status=status)
        )
        await self.db.commit()

    # ─────────────────────────────
    # 📊 SIGNED / UNSIGNED APPLICATIONS
    # ─────────────────────────────

    @handle_exceptions()
    async def get_count_signed_applications_by_worker(self, worker_id: UUID) -> int:
        stmt = select(func.count(Application.id)).where(
            Application.worker_id == worker_id
        )
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_count_unsigned_applications(self) -> int:
        stmt = select(func.count(Application.id)).where(Application.worker_id.is_(None))
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_total_count_signed_applications(self) -> int:
        stmt = select(func.count(Application.id)).where(
            Application.worker_id.isnot(None)
        )
        return (await self.db.execute(stmt)).scalar_one()

    # ─────────────────────────────
    # 📦 UNIVERSAL PAGINATION
    # ─────────────────────────────

    async def _paginate_with_total(
            self,
            model,
            *,
            skip: int = 0,
            limit: int = 20,
            where_clause=None,
            options: tuple = (),
            order_by=None,
            deleted: DeletedFilter = "all",
    ) -> Tuple[list, int]:
        # deleted filter
        if deleted == "active":
            deleted_clause = model.is_deleted.is_(False)
        elif deleted == "only":
            deleted_clause = model.is_deleted.is_(True)
        else:
            deleted_clause = None

        if deleted_clause is not None:
            final_where = (
                and_(where_clause, deleted_clause) if where_clause else deleted_clause
            )
        else:
            final_where = where_clause

        # Count
        stmt_count = select(func.count()).select_from(model)
        if final_where is not None:
            stmt_count = stmt_count.where(final_where)
        total = (await self.db.execute(stmt_count)).scalar_one()

        # Data
        stmt = select(model)
        if final_where is not None:
            stmt = stmt.where(final_where)

        if order_by is not None:
            stmt = stmt.order_by(order_by)
        else:
            stmt = stmt.order_by(model.created_at.desc())

        stmt = stmt.offset(skip).limit(limit)

        if options:
            stmt = stmt.options(*options)

        rows = (await self.db.execute(stmt)).scalars().all()
        return rows, total

    @staticmethod
    def _applications_search_clause(search: str):
        if not search:
            return None

        terms = [t.strip() for t in re.split(r"[\s,]+", search) if t.strip()]
        if not terms:
            return None

        and_groups = []

        for t in terms:
            like = f"%{t}%"

            disj = [
                Application.data["full_name"].astext.ilike(like),
                Application.data["email"].astext.ilike(like),
                Application.data["phone_number"].astext.ilike(like),
                Application.data["address"].astext.ilike(like),
            ]

            # normalized phone
            disj.append(
                func.replace(Application.data["phone_number"].astext, "-", "").ilike(
                    f"%{t.replace('-', '')}%"
                )
            )

            # UUID exact match
            try:
                uid = UUID(t)
                disj.append(Application.id == uid)
            except Exception:
                pass

            and_groups.append(or_(*disj))

        return and_(*and_groups)

    @handle_exceptions()
    async def filter_bucket_applications(
            self,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            phone: str | None = None,
            full_name: str | None = None,
            reg_address: str | None = None,
            telegram_id: int | None = None,
            application_id: UUID | None = None,
            is_deleted: bool | None = None,  # or deleted: DeletedFilter if used by the caller
    ) -> tuple[list["ApplicationAdminOut"], int]:
        """
        Return an application list and total with filters and pagination.

        Client fields are stored in Application.data (JSONB):
          - full_name
          - email
          - phone
          - reg_address
        """

        # JSONB -> text expressions
        full_name_expr = Application.data.op("->>")("full_name")
        email_expr = Application.data.op("->>")("email")
        phone_expr = Application.data.op("->>")("phone")
        reg_addr_expr = Application.data.op("->>")("reg_address")

        conditions = []

        if application_id:
            conditions.append(Application.id == application_id)

        if telegram_id is not None:
            conditions.append(Application.telegram_id == telegram_id)

        if email:
            conditions.append(email_expr.ilike(f"%{email}%"))

        if full_name:
            conditions.append(full_name_expr.ilike(f"%{full_name}%"))

        if reg_address:
            conditions.append(reg_addr_expr.ilike(f"%{reg_address}%"))

        if phone:
            # 1) text match
            conditions.append(phone_expr.ilike(f"%{phone}%"))

            # 2) digits-only matching so “097-08” matches “0970848...”
            digits = re.sub(r"\D", "", phone)
            if digits:
                phone_norm = func.regexp_replace(phone_expr, r"[^0-9]", "", "g")
                conditions.append(phone_norm.ilike(f"%{digits}%"))

        if is_deleted is not None and hasattr(Application, "is_deleted"):
            conditions.append(Application.is_deleted.is_(is_deleted))

        where_clause = and_(*conditions) if conditions else True

        # total
        total_stmt = select(func.count()).select_from(Application).where(where_clause)
        total = (await self.db.execute(total_stmt)).scalar_one()

        # data
        data_stmt = (
            select(Application)
            .options(selectinload(Application.worker), selectinload(Application.broker))
            .where(where_clause)
            .order_by(Application.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        apps: Sequence[Application] = (await self.db.execute(data_stmt)).scalars().all()

        return ([ApplicationAdminOut.model_validate(a) for a in apps], total)

    @handle_exceptions()
    async def filter_bucket_workers(
            self,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            username: str | None = None,
            is_deleted: bool | None = None,
    ) -> tuple[list[WorkerAdminOut], int]:
        """
        Return a worker list and total with filters and pagination.
        """
        conditions = []
        if email:
            conditions.append(Worker.email.ilike(f"%{email}%"))
        if username:
            conditions.append(Worker.username.ilike(f"%{username}%"))
        if is_deleted is not None:
            conditions.append(Worker.is_deleted.is_(is_deleted))

        where_clause = and_(*conditions) if conditions else True

        total_stmt = select(func.count()).select_from(Worker).where(where_clause)
        total_res = await self.db.execute(total_stmt)
        total: int = total_res.scalar_one()

        data_stmt = (
            select(Worker)
            .where(where_clause)
            .order_by(Worker.username.asc())
            .offset(skip)
            .limit(limit)
        )

        data_res = await self.db.execute(data_stmt)
        workers: Sequence[Worker] = data_res.scalars().all()

        return (
            [WorkerAdminOut.model_validate(c) for c in workers],
            total,
        )

    @handle_exceptions()
    async def filter_bucket_brokers(
            self,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            company_name: str | None = None,
            region: str | None = None,
            is_deleted: bool | None = None,
    ) -> tuple[list[BrokerAdminOut], int]:
        """
        Return a broker list and total with filters and pagination.
        """
        conditions = []
        if email:
            conditions.append(Broker.email.ilike(f"%{email}%"))
        if company_name:
            conditions.append(Broker.company_name.ilike(f"%{company_name}%"))
        if region:
            subquery = (
                select(literal_column("1"))
                .where(literal_column("region_item").ilike(f"%{region}%"))
                .select_from(func.unnest(Broker.region).alias("region_item"))
            )
            conditions.append(exists(subquery))
        if is_deleted is not None:
            conditions.append(Broker.is_deleted.is_(is_deleted))

        where_clause = and_(*conditions) if conditions else True

        total_stmt = select(func.count()).select_from(Broker).where(where_clause)
        total_res = await self.db.execute(total_stmt)
        total: int = total_res.scalar_one()

        data_stmt = (
            select(Broker)
            .where(where_clause)
            .order_by(Broker.company_name.asc())
            .offset(skip)
            .limit(limit)
        )

        data_res = await self.db.execute(data_stmt)
        brokers: Sequence[Broker] = data_res.scalars().all()

        return (
            [BrokerAdminOut.model_validate(c) for c in brokers],
            total,
        )

    @handle_exceptions()
    async def filter_bucket_teamleads(
            self,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            username: str | None = None,
            departament: DepartmentEnum | None = None,
            public_code: str | None = None,
            is_deleted: bool | None = None,
    ) -> tuple[list[WorkerAdminOut], int]:
        """
        Return a worker list and total with filters and pagination.
        """
        conditions = []
        if email:
            conditions.append(TeamLead.email.ilike(f"%{email}%"))
        if username:
            conditions.append(TeamLead.username.ilike(f"%{username}%"))
        if departament:
            conditions.append(TeamLead.department.ilike(f"%{departament}%"))
        if public_code:
            conditions.append(TeamLead.public_code.ilike(f"%{public_code}%"))
        if is_deleted is not None:
            conditions.append(TeamLead.is_deleted.is_(is_deleted))

        where_clause = and_(*conditions) if conditions else True

        total_stmt = select(func.count()).select_from(TeamLead).where(where_clause)
        total_res = await self.db.execute(total_stmt)
        total: int = total_res.scalar_one()

        data_stmt = (
            select(TeamLead)
            .where(where_clause)
            .order_by(TeamLead.username.asc())
            .offset(skip)
            .limit(limit)
        )

        data_res = await self.db.execute(data_stmt)
        workers: Sequence[Worker] = data_res.scalars().all()

        return (
            [TeamLeadAdminOut.model_validate(c) for c in workers],
            total,
        )

    async def update_broker_amount(
            self,
            credit_id: UUID,
            broker_amount: float | None,
    ):
        credit = await CreditService(self.db).get_by_id(credit_id)
        if not credit:
            raise HTTPException(status_code=404, detail="Credit not found")

        if broker_amount is not None:
            if broker_amount < 0:
                raise HTTPException(
                    status_code=400,
                    detail="broker_amount cannot be negative",
                )

            if credit.approved_amount is not None and broker_amount > credit.approved_amount:
                raise HTTPException(
                    status_code=400,
                    detail="broker_amount cannot be greater than approved_amount",
                )

        credit.broker_amount = broker_amount

        await self.db.commit()
        await self.db.refresh(credit)
