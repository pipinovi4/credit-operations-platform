from __future__ import annotations

from datetime import datetime
from typing import Optional, Sequence, TypeVar, Type, cast as tcast
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.decorators import handle_exceptions
from app.models.entities.credits.credit import Credit, CreditStatus
from app.models.entities.applications.application import Application
from app.schemas.entities.credits.credit_schema import CreditCreate, CreditUpdate
from .credit_utils import ensure_broker_access, ensure_worker_access, ensure_teamlead_access

CreditT = TypeVar("CreditT", bound=Credit)


class CreditService:
    """
    Async credits service.
    Fully Application-based (no Client model).
    """

    def __init__(self, db: AsyncSession, model: Type[CreditT] = Credit):
        self.db = db
        self.model = model

    # ─────────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────────
    @handle_exceptions(raise_404=True)
    async def get_by_id(self, credit_id: UUID) -> Credit:
        stmt = (
            select(Credit)
            .where(Credit.id == credit_id)
            .options(
                selectinload(Credit.application),
                selectinload(Credit.payment_items),
            )
        )
        res = await self.db.execute(stmt)
        credit = res.scalar_one()
        return credit

    @handle_exceptions()
    async def list(
        self,
        *,
        status: Optional[CreditStatus] = None,
        broker_id: Optional[UUID] = None,
        application_id: Optional[UUID] = None,
        limit: Optional[int] = None,
    ) -> Sequence[CreditT]:
        stmt = select(self.model)
        if status:
            stmt = stmt.where(self.model.status == status)
        if broker_id:
            stmt = stmt.where(self.model.broker_id == broker_id)
        if application_id:
            stmt = stmt.where(self.model.application_id == application_id)

        stmt = stmt.order_by(self.model.issued_at.desc())
        if limit:
            stmt = stmt.limit(limit)

        res = await self.db.execute(stmt)
        return tcast(Sequence[CreditT], res.scalars().all())

    # ─────────────────────────────────────────────
    # CREATE / UPDATE
    # ─────────────────────────────────────────────
    async def create(self, payload: CreditCreate) -> CreditT:
        application = await self.db.get(Application, payload.application_id)
        if not application:
            raise HTTPException(status_code=404, detail="Application does not exist")

        if not application.broker_id:
            raise HTTPException(
                status_code=409, detail="The application must be assigned to a broker"
            )

        credit = self.model(
            application_id=application.id,
            broker_id=application.broker_id,
            worker_id=application.worker_id,
            status=CreditStatus.NEW,
        )

        self.db.add(credit)
        await self.db.commit()
        await self.db.refresh(credit)

        res = await self.db.execute(
            select(Credit)
            .where(Credit.id == credit.id)
            .options(
                selectinload(Credit.application),
                selectinload(Credit.payment_items),
            )
        )
        credit = res.scalar_one()

        return tcast(CreditT, credit)

    @handle_exceptions(raise_404=True)
    async def update(self, credit_id: UUID, payload: CreditUpdate) -> CreditT:
        credit = await self.get_by_id(
            credit_id
        )
        data = payload.model_dump(exclude_unset=True)

        for k, v in data.items():
            setattr(credit, k, v)

        await self.db.commit()

        stmt = (
            select(Credit)
            .where(Credit.id == credit_id)
            .options(
                selectinload(Credit.payment_items),
                selectinload(Credit.application),
            )
        )
        credit = (await self.db.execute(stmt)).scalar_one()
        return credit

    @handle_exceptions()
    async def set_financials(
        self,
        credit_id: UUID,
        *,
        approved_amount: Optional[float] = None,
        monthly_payment: Optional[float] = None,
        bank_name: Optional[str] = None,
        first_payment_date: Optional[datetime] = None,
    ) -> CreditT:
        credit = await self.get_by_id(credit_id)

        if approved_amount is not None:
            credit.approved_amount = approved_amount
        if monthly_payment is not None:
            credit.monthly_payment = monthly_payment
        if bank_name is not None:
            credit.bank_name = bank_name
        if first_payment_date is not None:
            credit.first_payment_date = first_payment_date

        await self.db.commit()
        await self.db.refresh(credit)
        return credit

    # ─────────────────────────────────────────────
    # STATUS / COMMENTS
    # ─────────────────────────────────────────────
    @handle_exceptions()
    async def change_status(self, credit_id: UUID, new_status: CreditStatus) -> CreditT:
        credit = await self.get_by_id(credit_id)
        credit.status = new_status
        await self.db.commit()
        await self.db.refresh(credit)
        return credit

    @handle_exceptions()
    async def broker_update_status(
        self, credit_id: UUID, new_status: CreditStatus
    ) -> CreditT:
        if new_status not in {
            CreditStatus.APPROVED,
            CreditStatus.TREATMENT,
            CreditStatus.REJECTED,
        }:
            raise ValueError("Broker can only set APPROVED, TREATMENT or REJECTED")

        return await self.change_status(credit_id, new_status)

    @handle_exceptions()
    async def add_comment(self, credit_id: UUID, comment_text: str) -> CreditT:
        credit = await self.get_by_id(credit_id)
        credit.comment = comment_text
        await self.db.commit()

        stmt = (
            select(Credit)
            .where(Credit.id == credit_id)
            .options(
                selectinload(Credit.payment_items),
                selectinload(Credit.application),
            )
        )

        credit = (await self.db.execute(stmt)).scalar_one()
        return credit

    @handle_exceptions()
    async def complete(self, credit_id: UUID) -> CreditT:
        credit = await self.get_by_id(credit_id)
        credit.status = CreditStatus.COMPLETED
        await self.db.commit()
        await self.db.refresh(credit)
        return credit

    # ─────────────────────────────────────────────
    # DELETE
    # ─────────────────────────────────────────────
    @staticmethod
    async def delete(session: AsyncSession, credit_id: UUID) -> None:
        result = await session.execute(select(Credit).where(Credit.id == credit_id))
        credit = result.scalar_one_or_none()

        if not credit:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Credit not found"
            )

        await session.delete(credit)
        await session.commit()

    # ─────────────────────────────────────────────
    # BROKER ACCESS HELPERS
    # ─────────────────────────────────────────────
    @handle_exceptions(raise_404=True)
    async def get_for_broker(self, credit_id: UUID, broker_id: UUID):
        credit = await self.get_by_id(credit_id)
        ensure_broker_access(credit, broker_id)
        return credit

    @handle_exceptions(raise_404=True)
    async def get_for_worker(self, credit_id: UUID, worker_id: UUID):
        credit = await self.get_by_id(credit_id)
        ensure_worker_access(credit, worker_id)
        return credit

    @handle_exceptions(raise_404=True)
    async def get_for_teamlead(self, db: AsyncSession, credit_id: UUID, teamlead_id: UUID):
        credit = await self.get_by_id(credit_id)
        ensure_teamlead_access(db, credit, teamlead_id)
        return credit