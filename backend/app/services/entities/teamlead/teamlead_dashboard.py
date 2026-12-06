from __future__ import annotations

from datetime import datetime, date, timedelta, timezone
from uuid import UUID
import re
from sqlalchemy import select, extract, func, and_, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.entities.applications.application import Application
from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.users.worker import Worker
from app.schemas.entities.applications.application_schema import ApplicationWorkerOut
from app.utils.decorators import handle_exceptions


def to_naive_utc(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt



def _next_month_start(now: datetime) -> datetime:
    """First moment of the month after `now` (handles December)."""
    if now.month == 12:
        return datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
    return datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)


class TeamLeadDashboardService:
    """
    Read-only TeamLead dashboard service.

    A team lead does not modify applications, credits, or workers.
    They can only view statistics and worker data
    for workers assigned through Worker.team_lead_id.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------------------------------------------
    # TEAM WORKERS
    # -------------------------------------------------------------

    @handle_exceptions()
    async def get_workers(self, team_lead_id: UUID):
        stmt = (
            select(Worker)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
            )
            .order_by(Worker.username)
        )

        result = await self.db.execute(stmt)
        return result.scalars().all()

    @handle_exceptions()
    async def get_workers_count(self, team_lead_id: UUID) -> int:
        stmt = (
            select(func.count(Worker.id))
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
            )
        )

        result = await self.db.execute(stmt)
        return result.scalar_one()

    # -------------------------------------------------------------
    # BASIC COUNTS
    # -------------------------------------------------------------

    @handle_exceptions()
    async def get_applications_count(self, team_lead_id: UUID) -> int:
        stmt = (
            select(func.count(Application.id))
            .join(Worker, Application.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Application.is_deleted == False,
            )
        )

        result = await self.db.execute(stmt)
        return result.scalar_one()

    @handle_exceptions()
    async def get_credits_count(self, team_lead_id: UUID) -> int:
        stmt = (
            select(func.count(Credit.id))
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.is_deleted == False,
                Credit.status == CreditStatus.COMPLETED,
            )
        )

        result = await self.db.execute(stmt)
        return result.scalar_one()

    @handle_exceptions()
    async def get_total_sum_credits(
            self,
            team_lead_id: UUID,
            date_from: datetime | None = None,
            date_to: datetime | None = None,
    ) -> float:
        stmt = (
            select(func.coalesce(func.sum(Credit.total_amount), 0.0))
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.status == CreditStatus.COMPLETED,
                Credit.is_deleted == False,
            )
        )

        if date_from:
            stmt = stmt.where(Credit.issued_at >= date_from)

        if date_to:
            stmt = stmt.where(Credit.issued_at < date_to)

        result = await self.db.execute(stmt)
        return float(result.scalar_one() or 0.0)

    @handle_exceptions()
    async def get_month_sum_credits(self, team_lead_id: UUID) -> float:
        now = datetime.now(timezone.utc)

        date_from = datetime(now.year, now.month, 1, tzinfo=timezone.utc)

        if now.month == 12:
            date_to = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
        else:
            date_to = _next_month_start(now)

        df = to_naive_utc(date_from)
        dt = to_naive_utc(date_to)

        stmt = (
            select(func.coalesce(func.sum(Credit.total_amount), 0.0))
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.issued_at >= df,
                Credit.issued_at < dt,
                Credit.status == CreditStatus.COMPLETED,
                Credit.is_deleted == False,
            )
        )

        result = await self.db.execute(stmt)
        return float(result.scalar_one() or 0.0)

    # -------------------------------------------------------------
    # SINGLE APPLICATION
    # -------------------------------------------------------------

    @handle_exceptions()
    async def get_application(
            self,
            team_lead_id: UUID,
            application_id: UUID,
    ):
        stmt = (
            select(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Application.id == application_id,
                Application.is_deleted == False,
            )
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )

        result = await self.db.execute(stmt)
        app = result.scalar_one_or_none()

        return ApplicationWorkerOut.model_validate(app) if app else None

    # -------------------------------------------------------------
    # FILTER BUCKET APPLICATIONS
    # -------------------------------------------------------------

    @handle_exceptions()
    async def filter_bucket_applications(
            self,
            team_lead_id: UUID,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            phone: str | None = None,
            full_name: str | None = None,
    ) -> tuple[list[ApplicationWorkerOut], int]:
        filters = [
            Worker.team_lead_id == team_lead_id,
            Worker.is_deleted == False,
            Application.is_deleted == False,
        ]

        if email:
            filters.append(Application.data["email"].astext.ilike(f"%{email}%"))

        if phone:
            filters.append(Application.data["phone"].astext.ilike(f"%{phone}%"))

        if full_name:
            filters.append(Application.data["full_name"].astext.ilike(f"%{full_name}%"))

        where_clause = and_(*filters)

        total_stmt = (
            select(func.count(Application.id))
            .select_from(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(where_clause)
        )

        total = (await self.db.execute(total_stmt)).scalar_one()

        stmt = (
            select(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(where_clause)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
            .order_by(Application.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        apps = (await self.db.execute(stmt)).scalars().all()

        return [ApplicationWorkerOut.model_validate(app) for app in apps], total

    # -------------------------------------------------------------
    # CREDIT STATUS AGGREGATION
    # -------------------------------------------------------------

    @handle_exceptions()
    async def get_credits_count_by_status(self, team_lead_id: UUID) -> dict:
        stmt = (
            select(Credit.status, func.count(Credit.id))
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.is_deleted == False,
            )
            .group_by(Credit.status)
        )

        rows = (await self.db.execute(stmt)).all()

        out = {status: 0 for status in CreditStatus}

        for status, count in rows:
            out[status] = int(count)

        return out

    # -------------------------------------------------------------
    # CHART DATA
    # -------------------------------------------------------------

    @handle_exceptions()
    async def get_credits_for_month(self, team_lead_id: UUID, month: str):
        year, month_num = map(int, month.split("-"))

        start = date(year, month_num, 1)

        if month_num == 12:
            end = date(year + 1, 1, 1)
        else:
            end = date(year, month_num + 1, 1)

        stmt = (
            select(
                func.date(Credit.issued_at).label("day"),
                func.coalesce(func.sum(Credit.approved_amount), 0.0),
            )
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.issued_at >= start,
                Credit.issued_at < end,
                Credit.status == CreditStatus.APPROVED,
                Credit.is_deleted == False,
            )
            .group_by("day")
        )

        rows = (await self.db.execute(stmt)).all()
        credits_map = {row.day: float(row[1] or 0.0) for row in rows}

        days = (end - start).days

        return [
            {
                "date": (start + timedelta(days=i)).isoformat(),
                "amount": round(
                    credits_map.get(start + timedelta(days=i), 0.0),
                    2,
                ),
            }
            for i in range(days)
        ]

    @handle_exceptions()
    async def get_credits_for_year(self, team_lead_id: UUID, year: int):
        start = date(year, 1, 1)
        end = date(year + 1, 1, 1)

        stmt = (
            select(
                extract("month", Credit.issued_at).label("month"),
                func.coalesce(func.sum(Credit.approved_amount), 0.0),
            )
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Worker.team_lead_id == team_lead_id,
                Worker.is_deleted == False,
                Credit.issued_at >= start,
                Credit.issued_at < end,
                Credit.status == CreditStatus.APPROVED,
                Credit.is_deleted == False,
            )
            .group_by("month")
            .order_by("month")
        )

        rows = (await self.db.execute(stmt)).all()
        credits_map = {int(row[0]): float(row[1] or 0.0) for row in rows}

        return [
            {
                "month": f"{year}-{month:02}",
                "amount": round(credits_map.get(month, 0.0), 2),
            }
            for month in range(1, 13)
        ]

    @handle_exceptions()
    async def filter_bucket_applications(
            self,
            team_lead_id: UUID,
            skip: int = 0,
            limit: int = 6,
            *,
            email: str | None = None,
            phone: str | None = None,
            full_name: str | None = None,
            is_deleted: bool | None = None,
    ) -> tuple[list[ApplicationWorkerOut], int]:
        """
        Return applications from workers assigned to the current team lead.

        Guard:
            Worker.team_lead_id == team_lead_id
        """

        full_name_expr = Application.data.op("->>")("full_name")
        email_expr = Application.data.op("->>")("email")
        phone_expr = Application.data.op("->>")("phone")

        conditions = [
            Worker.team_lead_id == team_lead_id,
            Worker.is_deleted.is_(False),
        ]

        if email:
            conditions.append(email_expr.ilike(f"%{email}%"))

        if full_name:
            conditions.append(full_name_expr.ilike(f"%{full_name}%"))

        if phone:
            conditions.append(phone_expr.ilike(f"%{phone}%"))

            digits = re.sub(r"\D", "", phone)
            if digits:
                phone_norm = func.regexp_replace(phone_expr, r"[^0-9]", "", "g")
                conditions.append(phone_norm.ilike(f"%{digits}%"))

        if is_deleted is not None:
            conditions.append(Application.is_deleted.is_(is_deleted))

        where_clause = and_(*conditions)

        total_stmt = (
            select(func.count(Application.id))
            .select_from(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(where_clause)
        )

        total = (await self.db.execute(total_stmt)).scalar_one()

        data_stmt = (
            select(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(where_clause)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
            .order_by(Application.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        apps: Sequence[Application] = (
            await self.db.execute(data_stmt)
        ).scalars().all()

        return (
            [ApplicationWorkerOut.model_validate(app) for app in apps],
            total,
        )
