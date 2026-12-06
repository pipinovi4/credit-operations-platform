from __future__ import annotations

from typing import Protocol, Type, runtime_checkable, Optional, Any
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import InstrumentedAttribute


@runtime_checkable
class HasId(Protocol):
    id: InstrumentedAttribute


@runtime_checkable
class HasSoftDelete(Protocol):
    is_deleted: InstrumentedAttribute  #


ModelWithId = Type[HasId]


async def ensure_entity_exists(
    *,
    db: AsyncSession,
    model: ModelWithId,
    entity_id: UUID,
    detail: str = "Not found",
) -> None:
    stmt = select(model.id).where(model.id == entity_id)

    if isinstance(model, HasSoftDelete) or hasattr(model, "is_deleted"):
        stmt = stmt.where(model.is_deleted.is_(False))  # type: ignore[attr-defined]

    res = await db.execute(stmt)
    if res.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
        )