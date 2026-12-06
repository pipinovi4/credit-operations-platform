from __future__ import annotations

from uuid import UUID

from app.models.entities.users.worker import Worker
from typing import Sequence
from fastapi import HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities.credits.credit import Credit
from app.models.entities.credits.credit_payment_item import CreditPaymentItem
from app.schemas.entities.credits.credit_payment_item import (
    CreditPaymentItemCreate,
    CreditPaymentItemUpdate,
)
from app.utils.decorators import handle_exceptions


class CreditPaymentItemService:
    def __init__(self, db: AsyncSession):
        self.db = db

    @handle_exceptions()
    async def _ensure_credit_exists(self, credit_id: UUID) -> None:
        res = await self.db.execute(select(Credit.id).where(Credit.id == credit_id))
        if res.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Credit not found",
            )

    @handle_exceptions()
    async def list(self, credit_id: UUID) -> Sequence[CreditPaymentItem]:
        await self._ensure_credit_exists(credit_id)
        res = await self.db.execute(
            select(CreditPaymentItem)
            .where(CreditPaymentItem.credit_id == credit_id)
            .order_by(
                CreditPaymentItem.order_idx.asc(),
                CreditPaymentItem.bank_payment_date.asc(),
            )
        )
        return res.scalars().all()

    @handle_exceptions()
    async def create(
            self, credit_id: UUID, data: CreditPaymentItemCreate
    ) -> CreditPaymentItem:
        await self._ensure_credit_exists(credit_id)

        item = CreditPaymentItem(
            credit_id=credit_id,
            bank_name=data.bank_name,
            bank_approved_amount=data.bank_approved_amount,
            bank_monthly_payment=data.bank_monthly_payment,
            bank_payment_date=data.bank_payment_date,
            order_idx=data.order_idx,
        )
        self.db.add(item)
        await self.db.commit()
        await self.db.refresh(item)
        return item

    @handle_exceptions()
    async def patch(
            self, credit_id: UUID, item_id: UUID, data: CreditPaymentItemUpdate
    ) -> CreditPaymentItem:
        await self._ensure_credit_exists(credit_id)

        res = await self.db.execute(
            select(CreditPaymentItem).where(
                CreditPaymentItem.id == item_id,
                CreditPaymentItem.credit_id == credit_id,
            )
        )
        item = res.scalar_one_or_none()
        if item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment item not found",
            )

        patch = data.model_dump(exclude_unset=True)
        for k, v in patch.items():
            setattr(item, k, v)

        await self.db.commit()
        await self.db.refresh(item)
        return item

    @handle_exceptions()
    async def delete(self, credit_id: UUID, item_id: UUID) -> None:
        await self._ensure_credit_exists(credit_id)

        res = await self.db.execute(
            delete(CreditPaymentItem)
            .where(
                CreditPaymentItem.id == item_id,
                CreditPaymentItem.credit_id == credit_id,
            )
            .returning(CreditPaymentItem.id)
        )
        deleted_id = res.scalar_one_or_none()
        if deleted_id is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment item not found",
            )

        await self.db.commit()

    @handle_exceptions()
    async def _ensure_broker_can_access_credit(
            self, credit_id: UUID, broker_id: UUID
    ) -> None:
        res = await self.db.execute(
            select(Credit.broker_id).where(Credit.id == credit_id)
        )
        owner_broker_id = res.scalar_one_or_none()
        if owner_broker_id is None:
            raise HTTPException(status_code=404, detail="Credit not found")
        if owner_broker_id != broker_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Access denied"
            )

    @handle_exceptions()
    async def _ensure_worker_can_access_credit(
            self, credit_id: UUID, worker_id: UUID
    ) -> None:
        res = await self.db.execute(
            select(Credit.worker_id).where(Credit.id == credit_id)
        )
        owner_worker_id = res.scalar_one_or_none()

        if owner_worker_id is None:
            raise HTTPException(status_code=404, detail="Credit not found")

        if owner_worker_id != worker_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied",
            )

    @handle_exceptions()
    async def _ensure_teamlead_can_access_credit(
            self,
            credit_id: UUID,
            teamlead_id: UUID,
    ) -> None:
        exists_res = await self.db.execute(
            select(Credit.id)
            .where(Credit.id == credit_id)
            .limit(1)
        )

        if exists_res.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Credit not found",
            )

        access_res = await self.db.execute(
            select(Credit.id)
            .join(Worker, Credit.worker_id == Worker.id)
            .where(
                Credit.id == credit_id,
                Worker.team_lead_id == teamlead_id,
            )
            .limit(1)
        )

        if access_res.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied",
            )

    # ---------- BROKER READ ----------
    @handle_exceptions()
    async def list_for_broker(
            self, credit_id: UUID, broker_id: UUID
    ) -> Sequence[CreditPaymentItem]:
        await self._ensure_broker_can_access_credit(credit_id, broker_id)
        res = await self.db.execute(
            select(CreditPaymentItem)
            .where(CreditPaymentItem.credit_id == credit_id)
            .order_by(
                CreditPaymentItem.order_idx.asc(),
                CreditPaymentItem.bank_payment_date.asc(),
            )
        )
        return res.scalars().all()

    @handle_exceptions()
    async def list_for_worker(
            self, credit_id: UUID, worker_id: UUID
    ) -> Sequence[CreditPaymentItem]:
        await self._ensure_worker_can_access_credit(credit_id, worker_id)

        res = await self.db.execute(
            select(CreditPaymentItem)
            .where(CreditPaymentItem.credit_id == credit_id)
            .order_by(
                CreditPaymentItem.order_idx.asc(),
                CreditPaymentItem.bank_payment_date.asc(),
            )
        )

        return res.scalars().all()

    @handle_exceptions()
    async def list_for_teamlead(
            self, credit_id: UUID, teamlead_id: UUID
    ) -> Sequence[CreditPaymentItem]:
        await self._ensure_teamlead_can_access_credit(credit_id, teamlead_id)

        res = await self.db.execute(
            select(CreditPaymentItem)
            .where(CreditPaymentItem.credit_id == credit_id)
            .order_by(
                CreditPaymentItem.order_idx.asc(),
                CreditPaymentItem.bank_payment_date.asc(),
            )
        )

        return res.scalars().all()
