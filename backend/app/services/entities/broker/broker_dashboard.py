from __future__ import annotations
from datetime import datetime, UTC, timedelta, date
from typing import Sequence, Any, Coroutine
from uuid import UUID

from sqlalchemy import select, func, update, extract, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.entities.applications.application import Application
from app.models.entities.credits.credit import Credit, CreditStatus
from app.schemas.entities.applications.application_schema import (
    BrokerApplicationNewToday,
    ApplicationAdminOut,
    ApplicationBrokerOut,
)
from app.utils.decorators import handle_exceptions


class BrokerDashboard:
    """
    NEW VERSION — broker dashboard works ONLY with APPLICATION.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─────────────────────────────────────────
    # 📌 BASIC CREDIT METRICS
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_total_credits_count(self, broker_id: UUID) -> int:
        stmt = select(func.count(Credit.id)).where(
            Credit.broker_id == broker_id, Credit.is_deleted == False, Credit.status == "completed"
        )
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_month_credits_count(self, broker_id: UUID) -> int:
        now = datetime.now(UTC)
        stmt = select(func.count(Credit.id)).where(
            Credit.broker_id == broker_id,
            extract("year", Credit.issued_at) == now.year,
            extract("month", Credit.issued_at) == now.month,
            Credit.status == "completed",
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()

    # ─────────────────────────────────────────
    # 📌 APPLICATIONS STAT
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_sum_signed_applications(self, broker_id: UUID) -> int:
        stmt = select(func.count(Application.id)).where(
            Application.broker_id == broker_id,
            Application.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()

    # ─────────────────────────────────────────
    # 📦 PAGINATED LISTS
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_bucket_signed_applications(
        self, broker_id: UUID, skip: int = 0, limit: int = 8
    ) -> Sequence[Application]:
        """
        Applications that HAVE broker assigned.
        """
        stmt = (
            select(Application)
            .options(selectinload(Application.worker), selectinload(Application.broker))
            .where(
                Application.broker_id == broker_id,
                Application.is_deleted == False,
            )
            .order_by(Application.taken_at_broker.asc())
            .offset(skip)
            .limit(limit)
        )
        return (await self.db.execute(stmt)).scalars().all()

    @handle_exceptions()
    async def get_bucket_unsigned_applications(
        self, broker_id: UUID, skip: int = 0, limit: int = 8
    ) -> Sequence[Application]:
        """
        Applications WITHOUT worker assigned yet.
        """
        stmt = (
            select(Application)
            .where(
                Application.broker_id == broker_id,
                Application.worker_id.is_(None),
                Application.is_deleted == False,
            )
            .order_by(Application.taken_at_broker.asc())
            .offset(skip)
            .limit(limit)
        )
        return (await self.db.execute(stmt)).scalars().all()

    # ─────────────────────────────────────────
    # 📌 SINGLE APPLICATION
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_application(
        self,
        broker_id: UUID,
        application_id: UUID,
    ) -> ApplicationAdminOut | None:
        stmt = (
            select(Application)
            .where(
                Application.id == application_id,
                Application.broker_id == broker_id,
                Application.is_deleted.is_(False),
            )
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )

        app = (await self.db.execute(stmt)).scalar_one_or_none()
        return ApplicationAdminOut.model_validate(app) if app else None

    @handle_exceptions()
    async def get_application_without_broker_id(
        self, application_id: UUID
    ) -> ApplicationAdminOut | None:
        stmt = (
            select(Application)
            .where(
                Application.id == application_id,
                Application.is_deleted == False,
            )
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )
        app = (await self.db.execute(stmt)).scalar_one_or_none()
        if not app:
            return None
        return ApplicationAdminOut.model_validate(app)

    # ─────────────────────────────────────────
    # ASSIGN / UNASSIGN
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def assign_application(self, app_id: UUID, broker_id: UUID) -> None:
        """
        Broker takes an application.
        """
        await self.db.execute(
            update(Application)
            .where(Application.id == app_id, Application.is_deleted == False)
            .values(
                broker_id=broker_id,
                taken_at_broker=datetime.utcnow(),
            )
        )
        await self.db.commit()

    @handle_exceptions()
    async def unassign_application(self, app_id: UUID) -> None:
        """
        Remove broker from application.
        """
        await self.db.execute(
            update(Application)
            .where(
                Application.id == app_id,
                Application.is_deleted == False,
            )
            .values(
                broker_id=None,
                taken_at_broker=None,
            )
        )
        await self.db.commit()

    # ─────────────────────────────────────────
    # CREATE CREDIT FROM APPLICATION
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def create_credit(
        self, app_id: UUID, broker_id: UUID, amount: float
    ) -> Credit:
        credit = Credit(
            application_id=app_id,
            broker_id=broker_id,
            amount=amount,
        )
        self.db.add(credit)
        await self.db.commit()
        await self.db.refresh(credit)
        return credit

    # ─────────────────────────────────────────
    # TODAY / YESTERDAY NEW APPS
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_sum_today_new_applications(self, broker_id: UUID) -> int:
        today_start = datetime.utcnow().replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        stmt = select(func.count(Application.id)).where(
            Application.broker_id == broker_id,
            Application.taken_at_broker >= today_start,
            Application.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_sum_yesterday_new_applications(self, broker_id: UUID) -> int:
        now = datetime.utcnow()
        y_start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(
            days=1
        )
        y_end = y_start + timedelta(days=1)

        stmt = select(func.count(Application.id)).where(
            Application.broker_id == broker_id,
            Application.taken_at_broker >= y_start,
            Application.taken_at_broker < y_end,
            Application.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_today_new_applications(
        self, broker_id: UUID
    ) -> list[BrokerApplicationNewToday]:
        today_start = datetime.utcnow().replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        stmt = select(Application).where(
            Application.broker_id == broker_id,
            Application.taken_at_broker >= today_start,
            Application.is_deleted == False,
        )
        apps = (await self.db.execute(stmt)).scalars().all()
        return [
            BrokerApplicationNewToday(id=a.id, taken_at_broker=a.taken_at_broker)
            for a in apps
        ]

    @handle_exceptions()
    async def get_sum_completed_credits(self, broker_id: UUID) -> int:
        """
        Sum completed credits (status='completed') assigned to the broker.
        """
        stmt = select(func.sum(Credit.total_amount)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one() or 0.0

    # ─────────────────────────────────────────
    # COMMISSIONS
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_sum_commissions(self, broker_id: UUID) -> float:
        stmt = select(func.sum(Credit.total_amount)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one() or 0.0

    @handle_exceptions()
    async def get_sum_broker_commissions(self, broker_id: UUID) -> float:
        stmt = select(func.sum(Credit.broker_amount)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one() or 0.0

    @handle_exceptions()
    async def get_month_commissions(self, broker_id: UUID) -> float:
        now = datetime.now(UTC)
        stmt = select(func.sum(Credit.total_amount)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            extract("year", Credit.issued_at) == now.year,
            extract("month", Credit.issued_at) == now.month,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one() or 0.0

    @handle_exceptions()
    async def get_month_broker_commissions(self, broker_id: UUID) -> float:
        now = datetime.now(UTC)
        stmt = select(func.sum(Credit.broker_amount)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            extract("year", Credit.issued_at) == now.year,
            extract("month", Credit.issued_at) == now.month,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one() or 0.0

    # ─────────────────────────────────────────
    # MONTHLY BY DAYS
    # ─────────────────────────────────────────
    @handle_exceptions()
    async def get_credits_for_month(
        self, broker_id: UUID, month: str
    ) -> list[dict[str, Any]]:
        """
        Return earnings per day for a specific month (YYYY-MM).
        """
        try:
            year, month_num = map(int, month.split("-"))
            start_date = date(year, month_num, 1)
            if month_num == 12:
                end_date = date(year + 1, 1, 1)
            else:
                end_date = date(year, month_num + 1, 1)
        except Exception:
            raise ValueError("Invalid month format. Expected YYYY-MM.")

        # Fetch all earnings in that month
        stmt = (
            select(func.date(Credit.issued_at), func.sum(Credit.approved_amount))
            .where(
                Credit.broker_id == broker_id,
                Credit.issued_at >= start_date,
                Credit.issued_at < end_date,
                Credit.status == CreditStatus.COMPLETED,
                Credit.is_deleted == False,
            )
            .group_by(Credit.issued_at)
        )

        result = await self.db.execute(stmt)
        credits_map = {row[0]: float(row[1]) for row in result.all()}

        # Fill all days with 0 if missing
        total_days = (end_date - start_date).days
        earnings_per_day = []

        for i in range(total_days):
            current_date = start_date + timedelta(days=i)
            earnings_per_day.append(
                {
                    "date": current_date.isoformat(),
                    "amount": round(credits_map.get(current_date, 0.0), 2),
                }
            )

        return earnings_per_day

    @handle_exceptions()
    async def get_credits_for_year(
        self, broker_id: UUID, year: int
    ) -> list[dict[str, Any]]:
        """
        Return earnings per month for a specific year.
        """
        # ⛔ safety check
        if year < 1900:
            raise ValueError("Invalid year format. Must be 4 digits, e.g. 2025")

        start_date = date(year, 1, 1)
        end_date = date(year + 1, 1, 1)

        stmt = (
            select(
                extract("month", Credit.issued_at).label("month"),
                func.sum(Credit.approved_amount),
            )
            .where(
                Credit.broker_id == broker_id,
                Credit.issued_at >= start_date,
                Credit.issued_at < end_date,
                Credit.status == CreditStatus.COMPLETED,
                Credit.is_deleted == False,
            )
            .group_by("month")
            .order_by("month")
        )

        result = await self.db.execute(stmt)
        credits_map = {int(row[0]): float(row[1]) for row in result.all()}

        earnings_per_month = []
        for month in range(1, 13):
            earnings_per_month.append(
                {
                    "month": f"{year}-{month:02}",
                    "amount": round(credits_map.get(month, 0.0), 2),
                }
            )

        return earnings_per_month

    @handle_exceptions()
    async def get_bucket_signed_clients(
        self, broker_id: UUID, skip: int = 0, limit: int = 8
    ) -> Sequence[Application]:
        """
        Return paginated list of broker's clients that have been signed by a worker.
        """
        stmt = (
            select(Application)
            .where(Application.broker_id == broker_id, Application.is_deleted == False)
            .order_by(Application.taken_at_broker.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    @handle_exceptions()
    async def get_bucket_unsigned_clients(
        self, broker_id: UUID, skip: int = 0, limit: int = 8
    ) -> Sequence[Application]:
        """
        Return paginated list of broker's clients that are not yet signed by a worker.
        """
        stmt = (
            select(Application)
            .where(Application.broker_id == broker_id, Application.is_deleted == False)
            .order_by(Application.taken_at_broker.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    @handle_exceptions()
    async def filter_bucket_applications(
        self,
        broker_id: UUID,
        skip: int = 0,
        limit: int = 6,
        *,
        email: str | None = None,
        phone: str | None = None,
        full_name: str | None = None,
    ) -> ValueError | tuple[list[ApplicationBrokerOut], Any]:
        """
        Return an application list and total for a specific broker,
        matching the filters, with pagination.
        """

        # conditions = [Application.broker_id == broker_id]
        conditions = [Application.is_deleted == False]

        if not broker_id:
            return ValueError("Invalid data broker_id is none")

        conditions.append(Application.broker_id == broker_id)

        if email:
            conditions.append(Application.data["email"].astext.ilike(f"%{email}%"))
        if phone:
            conditions.append(Application.data["phone"].astext.ilike(f"%{phone}%"))
        if full_name:
            conditions.append(
                Application.data["full_name"].astext.ilike(f"%{full_name}%")
            )

        where_clause = and_(*conditions)

        # total
        total_stmt = select(func.count()).select_from(Application).where(where_clause)
        total = (await self.db.execute(total_stmt)).scalar_one()

        # page data
        data_stmt = (
            select(Application)
            .where(where_clause)
            .order_by(
                Application.created_at.desc()
            )  # or full_name, but it is stored in JSON; created_at is preferable
            .offset(skip)
            .limit(limit)
        )

        applications: Sequence[Application] = (
            (await self.db.execute(data_stmt)).scalars().all()
        )

        return [ApplicationBrokerOut.model_validate(a) for a in applications], total

    @handle_exceptions()
    async def get_credits_count_by_status(self, broker_id: UUID) -> dict:
        stmt = (
            select(Credit.status, func.count(Credit.id))
            .where(Credit.broker_id == broker_id, Credit.is_deleted == False)
            .group_by(Credit.status)
        )
        rows = (await self.db.execute(stmt)).all()

        out = {s: 0 for s in CreditStatus}  # all enum values
        for status, cnt in rows:
            out[status] = int(cnt)
        return out

    @handle_exceptions()
    async def get_count_active_credits(self, broker_id: UUID) -> int:
        stmt = select(func.count(Credit.id)).where(
            Credit.broker_id == broker_id,
            Credit.status != CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()

    @handle_exceptions()
    async def get_count_completed_credits(self, broker_id: UUID) -> int:
        stmt = select(func.count(Credit.id)).where(
            Credit.broker_id == broker_id,
            Credit.status == CreditStatus.COMPLETED,
            Credit.is_deleted == False,
        )
        return (await self.db.execute(stmt)).scalar_one()