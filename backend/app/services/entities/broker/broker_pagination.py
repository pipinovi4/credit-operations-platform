from __future__ import annotations

from datetime import datetime
from typing import Optional, List, Tuple, cast as tcast
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entities import Broker
from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.applications.application import Application
from app.services.entities.types import DeletedFilter
from app.services.entities.utils import ensure_entity_exists

from app.services.entities.credit.credit_queries import search_clause_for_credit
from app.services.entities.application.application_queries import search_clause_for_application


class BrokerServicePagination:
    """
    Broker-scoped pagination service.

    Provides paginated access to broker-related entities:
      - credits
      - applications

    Responsibilities:
      - Validate broker existence
      - Apply filtering (status, dates, search, soft-delete)
      - Handle pagination (offset/limit)
      - Return (items, total_count)

    Designed to keep BrokerService clean and focused.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─────────────────────────────────────────────
    # PUBLIC API
    # ─────────────────────────────────────────────

    async def credits_paginated(
        self,
        *,
        broker_id: UUID,
        skip: int = 0,
        limit: int = 20,
        statuses: Optional[List[CreditStatus]] = None,
        application_id: Optional[UUID] = None,
        created_from: Optional[datetime] = None,
        created_to: Optional[datetime] = None,
        deleted: DeletedFilter = "active",
        search: Optional[str] = None,
    ) -> Tuple[List[Credit], int]:
        """
        Returns paginated list of credits for a specific broker.

        Applies:
          - broker scope
          - optional status filtering
          - optional date range filtering
          - optional search
          - soft delete filtering
        """

        # Ensure broker exists (404 if not)
        await ensure_entity_exists(
            db=self.db,
            model=Broker,  # type: ignore[attr-defined]
            entity_id=broker_id,
            detail="Broker not found"
        )

        # Build WHERE conditions
        where = self._credit_where(
            broker_id=broker_id,
            statuses=statuses,
            application_id=application_id,
            created_from=created_from,
            created_to=created_to,
            deleted=deleted,
            search=search,
        )

        # Count total rows (via subquery of IDs for performance)
        base_ids = (
            select(Credit.id)
            .join(Application, Application.id == Credit.application_id, isouter=True)
        )
        total = await self._count_total(base_ids, where)

        # Fetch paginated data
        data_stmt = (
            select(Credit)
            .join(Application, Application.id == Credit.application_id, isouter=True)
            .options(selectinload(Credit.application), selectinload(Credit.worker), selectinload(Credit.broker))  # eager load application
            .where(Credit.broker_id == broker_id)
            .order_by(Credit.issued_at.desc())
            .offset(skip)
            .limit(limit)
        )
        rows = await self._fetch_rows(data_stmt, where)

        return tcast(List[Credit], rows), total

    async def applications_paginated(
        self,
        *,
        broker_id: UUID,
        skip: int = 0,
        limit: int = 20,
        deleted: DeletedFilter = "active",
        created_from: Optional[datetime] = None,
        created_to: Optional[datetime] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[Application], int]:
        """
        Returns paginated list of applications assigned to a broker.

        Applies:
          - broker scope
          - optional date filtering
          - optional search
          - soft delete filtering
        """

        # Ensure broker exists (404 if not)
        await ensure_entity_exists(
            db=self.db,
            model=Broker,  # type: ignore[attr-defined]
            entity_id=broker_id,
            detail="Broker not found"
        )

        # Build WHERE conditions
        where = self._application_where(
            broker_id=broker_id,
            deleted=deleted,
            created_from=created_from,
            created_to=created_to,
            search=search,
        )

        # Count total
        base_ids = select(Application.id)
        total = await self._count_total(base_ids, where)

        # Fetch paginated data
        data_stmt = (
            select(Application)
            .order_by(self._application_date_field().desc())
            .offset(skip)
            .limit(limit)
        )
        rows = await self._fetch_rows(data_stmt, where)

        return tcast(List[Application], rows), total

    # ─────────────────────────────────────────────
    # PRIVATE HELPERS
    # ─────────────────────────────────────────────

    @staticmethod
    def _apply_deleted_filter(where: list, *, model, deleted: DeletedFilter) -> None:
        """
        Applies soft-delete filtering.

        Modes:
          - active → only non-deleted
          - only   → only deleted
          - all    → no filtering
        """
        if deleted == "active":
            where.append(model.is_deleted.is_(False))
        elif deleted == "only":
            where.append(model.is_deleted.is_(True))

    def _credit_where(
        self,
        *,
        broker_id: UUID,
        statuses: Optional[List[CreditStatus]],
        application_id: Optional[UUID],
        created_from: Optional[datetime],
        created_to: Optional[datetime],
        deleted: DeletedFilter,
        search: Optional[str],
    ) -> list:
        """
        Builds WHERE conditions for credits queries.
        """
        where: list = []

        self._apply_deleted_filter(where, model=Credit, deleted=deleted)

        # Always scope by broker
        where.append(Credit.broker_id == broker_id)

        if statuses:
            where.append(Credit.status.in_(statuses))

        if application_id:
            where.append(Credit.application_id == application_id)

        # Date filtering (based on issued_at)
        if created_from:
            where.append(Credit.issued_at >= created_from)
        if created_to:
            where.append(Credit.issued_at <= created_to)

        # Full-text / flexible search
        sc = search_clause_for_credit(search or "")
        if sc is not None:
            where.append(sc)

        return where

    @staticmethod
    def _application_date_field():
        """
        Returns the date field used for sorting/filtering applications.

        Adjust if your model uses a different field
        (e.g. submitted_at, created_at, etc.).
        """
        return Application.created_at

    def _application_where(
        self,
        *,
        broker_id: UUID,
        deleted: DeletedFilter,
        created_from: Optional[datetime],
        created_to: Optional[datetime],
        search: Optional[str],
    ) -> list:
        """
        Builds WHERE conditions for application queries.
        """
        where: list = []

        self._apply_deleted_filter(where, model=Application, deleted=deleted)

        # Always scope by broker
        where.append(Application.broker_id == broker_id)

        dt_field = self._application_date_field()

        if created_from:
            where.append(dt_field >= created_from)
        if created_to:
            where.append(dt_field <= created_to)

        # Search support
        sc = search_clause_for_application(search or "")
        if sc is not None:
            where.append(sc)

        return where

    async def _count_total(self, base_ids_stmt, where: list) -> int:
        """
        Executes COUNT query based on provided base query + filters.
        """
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
        """
        Executes SELECT query with filters applied.
        """
        stmt = data_stmt
        if where:
            stmt = stmt.where(and_(*where))
        return (await self.db.execute(stmt)).scalars().all()