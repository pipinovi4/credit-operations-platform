from __future__ import annotations

from datetime import datetime
from uuid import UUID

from app.models.entities.credits.credit_reminder import CreditReminder
from typing import Optional, List, Tuple, cast as tcast

from sqlalchemy import select, exists, and_, not_, func
from sqlalchemy.orm import selectinload, joinedload, with_loader_criteria
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.applications.application import Application
from app.services.entities.types import DeletedFilter

from app.services.entities.credit.credit_queries import search_clause_for_credit
from app.services.entities.application.application_queries import search_clause_for_application


class AdminServicePagination:
    """
    Admin-scoped pagination service.

    Provides paginated access to global entities:
      - credits (all brokers)
      - applications (all brokers)

    Responsibilities:
      - Apply filtering (status, dates, search, soft-delete)
      - Handle pagination (offset/limit)
      - Return (items, total_count)
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─────────────────────────────────────────────
    # PUBLIC API
    # ─────────────────────────────────────────────

    async def credits_paginated(
            self,
            *,
            skip: int = 0,
            limit: int = 20,
            admin_id: UUID,
            statuses: Optional[List[CreditStatus]] = None,
            created_from: Optional[datetime] = None,
            created_to: Optional[datetime] = None,
            deleted: DeletedFilter = "active",
            search: Optional[str] = None,
    ) -> Tuple[List[Credit], int]:
        where = self._credit_where(
            statuses=statuses,
            created_from=created_from,
            created_to=created_to,
            deleted=deleted,
            search=search,
        )

        base_ids = (
            select(Credit.id)
            .join(Application, Application.id == Credit.application_id, isouter=True)
        )

        total = await self._count_total(base_ids, where)

        data_stmt = (
            select(Credit)
            .options(
                joinedload(Credit.application),
                selectinload(Credit.reminders),
                joinedload(Credit.worker),
                joinedload(Credit.broker),
                with_loader_criteria(
                    CreditReminder,
                    CreditReminder.created_by == admin_id,
                    include_aliases=True,
                ),
            )
            .order_by(Credit.issued_at.desc())
            .offset(skip)
            .limit(limit)
        )

        rows = await self._fetch_rows(data_stmt, where)

        return tcast(List[Credit], rows), total

    async def applications_paginated(
            self,
            *,
            skip: int = 0,
            limit: int = 20,
            deleted: DeletedFilter = "active",
            created_from: Optional[datetime] = None,
            created_to: Optional[datetime] = None,
            search: Optional[str] = None,
    ) -> Tuple[List[Application], int]:
        """
        Returns paginated list of applications across all brokers.

        Optional filters:
          - broker_id
          - date range (created_at by default)
          - search
          - soft delete filter
        """

        where = self._application_where(
            deleted=deleted,
            created_from=created_from,
            created_to=created_to,
            search=search,
        )

        credit_exists = exists(
            select(1).where(
                and_(
                    Credit.application_id == Application.id,
                    Credit.is_deleted == False,  # active only
                )
            )
        )

        base_ids = select(Application.id)
        total = await self._count_total(base_ids, where)

        data_stmt = (
            select(Application)
            .options(
                joinedload(Application.worker),
                joinedload(Application.broker),
            )
            .where(*where)
            .where(not_(credit_exists))
            .order_by(self._application_date_field().desc())
            .offset(skip)
            .limit(limit)
        )
        rows = await self._fetch_rows(data_stmt, where)

        return rows, total

    # ─────────────────────────────────────────────
    # PRIVATE HELPERS
    # ─────────────────────────────────────────────

    @staticmethod
    def _apply_deleted_filter(where: list, *, model, deleted: DeletedFilter) -> None:
        if deleted == "active":
            where.append(model.is_deleted.is_(False))
        elif deleted == "only":
            where.append(model.is_deleted.is_(True))
        # "all" -> no filter

    def _credit_where(
            self,
            *,
            statuses: Optional[List[CreditStatus]],
            created_from: Optional[datetime],
            created_to: Optional[datetime],
            deleted: DeletedFilter,
            search: Optional[str],
    ) -> list:
        where: list = []

        self._apply_deleted_filter(where, model=Credit, deleted=deleted)

        if statuses:
            where.append(Credit.status.in_(statuses))

        if created_from:
            where.append(Credit.issued_at >= created_from)
        if created_to:
            where.append(Credit.issued_at <= created_to)

        sc = search_clause_for_credit(search or "")
        if sc is not None:
            where.append(sc)

        return where

    @staticmethod
    def _application_date_field():
        # Adjust if your model uses a different field.
        return Application.created_at

    def _application_where(
            self,
            *,
            deleted: DeletedFilter,
            created_from: Optional[datetime],
            created_to: Optional[datetime],
            search: Optional[str],
    ) -> list:
        where: list = []

        self._apply_deleted_filter(where, model=Application, deleted=deleted)

        dt_field = self._application_date_field()
        if created_from:
            where.append(dt_field >= created_from)
        if created_to:
            where.append(dt_field <= created_to)

        sc = search_clause_for_application(search or "")
        if sc is not None:
            where.append(sc)

        return where

    async def _count_total(self, base_ids_stmt, where: list) -> int:
        stmt = base_ids_stmt
        if where:
            stmt = stmt.where(and_(*where))

        total = int(
            (
                await self.db.execute(
                    select(func.count()).select_from(stmt.subquery())
                )
            ).scalar_one()
        )
        return total

    async def _fetch_rows(self, data_stmt, where: list):
        stmt = data_stmt
        if where:
            stmt = stmt.where(and_(*where))
        return (await self.db.execute(stmt)).scalars().all()
