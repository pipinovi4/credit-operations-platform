from __future__ import annotations

from datetime import datetime
from typing import Optional, Sequence
from uuid import UUID

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.entities.applications.application import Application
from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.users.worker import Worker
from app.services.entities.types import DeletedFilter
from app.utils.decorators import handle_exceptions


class TeamLeadServicePagination:
    """
    Pagination service for TeamLead read-only dashboard.

    A team lead can view only applications and credits
    belonging to workers where Worker.team_lead_id equals team_lead_id.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def _apply_deleted_filter(self, stmt, model, deleted: DeletedFilter):
        if deleted == "active":
            return stmt.where(model.is_deleted == False)

        if deleted == "deleted":
            return stmt.where(model.is_deleted == True)

        return stmt

    @handle_exceptions()
    async def applications_paginated(
        self,
        team_lead_id: UUID,
        skip: int = 0,
        limit: int = 20,
        search: Optional[str] = None,
        deleted: DeletedFilter = "active",
        created_from: Optional[datetime] = None,
        created_to: Optional[datetime] = None,
    ) -> tuple[Sequence[Application], int]:
        filters = [
            Worker.team_lead_id == team_lead_id,
            Worker.is_deleted == False,
        ]

        if created_from:
            filters.append(Application.created_at >= created_from)

        if created_to:
            filters.append(Application.created_at < created_to)

        if search:
            like = f"%{search}%"
            filters.append(
                or_(
                    Application.data["email"].astext.ilike(like),
                    Application.data["phone"].astext.ilike(like),
                    Application.data["full_name"].astext.ilike(like),
                )
            )

        count_stmt = (
            select(func.count(Application.id))
            .select_from(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(*filters)
        )

        count_stmt = self._apply_deleted_filter(count_stmt, Application, deleted)

        total = (await self.db.execute(count_stmt)).scalar_one()

        stmt = (
            select(Application)
            .join(Worker, Application.worker_id == Worker.id)
            .where(*filters)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
            .order_by(Application.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        stmt = self._apply_deleted_filter(stmt, Application, deleted)

        items = (await self.db.execute(stmt)).scalars().all()

        return items, total

    @handle_exceptions()
    async def credits_paginated(
        self,
        team_lead_id: UUID,
        skip: int = 0,
        limit: int = 20,
        statuses: Optional[list[CreditStatus]] = None,
        deleted: DeletedFilter = "active",
        created_from: Optional[datetime] = None,
        created_to: Optional[datetime] = None,
    ) -> tuple[Sequence[Credit], int]:
        filters = [
            Worker.team_lead_id == team_lead_id,
            Worker.is_deleted == False,
        ]

        if statuses:
            filters.append(Credit.status.in_(statuses))

        if created_from:
            filters.append(Credit.issued_at >= created_from)

        if created_to:
            filters.append(Credit.issued_at < created_to)

        count_stmt = (
            select(func.count(Credit.id))
            .select_from(Credit)
            .join(Worker, Credit.worker_id == Worker.id)
            .where(*filters)
        )

        count_stmt = self._apply_deleted_filter(count_stmt, Credit, deleted)

        total = (await self.db.execute(count_stmt)).scalar_one()

        stmt = (
            select(Credit)
            .join(Worker, Credit.worker_id == Worker.id)
            .where(*filters)
            .options(
                selectinload(Credit.application),
                selectinload(Credit.broker),
                selectinload(Credit.worker),
                selectinload(Credit.payment_items),
            )
            .order_by(Credit.issued_at.desc())
            .offset(skip)
            .limit(limit)
        )

        stmt = self._apply_deleted_filter(stmt, Credit, deleted)

        items = (await self.db.execute(stmt)).scalars().all()

        return items, total