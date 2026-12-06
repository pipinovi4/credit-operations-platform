# app/services/entities/application/application_queries.py
from __future__ import annotations

from typing import Optional

from sqlalchemy import or_, cast, String
from app.models.entities.applications.application import Application


def _json_text(col, key: str):
    """
    PostgreSQL JSON/JSONB: col['key'].astext
    cast to String so we can ilike safely.
    """
    return cast(col[key].astext, String)


def search_clause_for_application(q: str) -> Optional[object]:
    q = (q or "").strip()
    if not q:
        return None

    like = f"%{q}%"

    return or_(
        _json_text(Application.data, "full_name").ilike(like),
        _json_text(Application.data, "email").ilike(like),
        _json_text(Application.data, "phone_number").ilike(like),
    )