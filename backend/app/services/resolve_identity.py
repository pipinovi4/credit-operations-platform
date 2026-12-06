from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


def looks_like_email(s: str) -> bool:
    s = (s or "").strip()
    return "@" in s  # sufficient for this use case


async def resolve_id_by_email_or_username(
    db: AsyncSession,
    *,
    model,              # Worker or Broker
    identifier: str,
):
    ident = identifier.strip()

    # 1) email first
    if looks_like_email(ident):
        stmt = select(model.id).where(model.email == ident)
        found_id = (await db.execute(stmt)).scalar_one_or_none()
        if found_id:
            return found_id

        # fallback to username (in case the username contains @)
        stmt = select(model.id).where(model.username == ident)
        found_id = (await db.execute(stmt)).scalar_one_or_none()
        if found_id:
            return found_id

        return None

    # 2) username first
    stmt = select(model.id).where(model.username == ident)
    found_id = (await db.execute(stmt)).scalar_one_or_none()
    if found_id:
        return found_id

    # fallback to email
    stmt = select(model.id).where(model.email == ident)
    return (await db.execute(stmt)).scalar_one_or_none()