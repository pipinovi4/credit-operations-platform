# backend/app/utils/decorators/db_errors.py
import asyncio
import logging
from functools import wraps
from typing import Any, Callable, TypeVar

from fastapi import HTTPException, status
from psycopg2 import errorcodes
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

T = TypeVar("T", bound=Callable[..., Any])
logger = logging.getLogger(__name__)


def handle_exceptions(
    *,
    default_return: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
    raise_404: bool = False,
) -> Callable[[T], T]:
    """
    Universal DB-safe decorator with:
    • automatic rollback
    • PG integrity error mapping
    • 404 raising
    • async + sync support
    """

    def decorator(func: T) -> T:  # type: ignore
        async def _async_wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)

                if raise_404 and result is None:
                    raise HTTPException(
                        status.HTTP_404_NOT_FOUND, "Not found"
                    )

                return result

            except IntegrityError as exc:
                await _rollback(args)
                _raise_integrity(exc)

            except SQLAlchemyError as exc:
                await _rollback(args)
                logger.exception("SQLAlchemy error in async %s", func.__name__)
                raise HTTPException(default_return, "Database error") from exc

        def _sync_wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)

                if raise_404 and result is None:
                    raise HTTPException(
                        status.HTTP_404_NOT_FOUND, "Not found"
                    )

                return result

            except IntegrityError as exc:
                _rollback(args, sync=True)
                _raise_integrity(exc)

            except SQLAlchemyError as exc:
                _rollback(args, sync=True)
                logger.exception("SQLAlchemy error in sync %s", func.__name__)
                raise HTTPException(default_return, "Database error") from exc

        @wraps(func)
        def wrapper(*args, **kwargs):  # type: ignore
            if asyncio.iscoroutinefunction(func):
                return _async_wrapper(*args, **kwargs)
            return _sync_wrapper(*args, **kwargs)

        return wrapper  # type: ignore

    return decorator


# ───────────────────── helpers ─────────────────────

async def _rollback(args, *, sync: bool = False):
    """Rollback if `self.db` exists."""
    db = getattr(args[0], "db", None)

    if db is None:
        return

    try:
        if sync:
            db.rollback()
        else:
            await db.rollback()
    except Exception:
        pass


def _raise_integrity(exc: IntegrityError) -> None:
    """Maps PG integrity errors into HTTP errors."""
    pgcode = getattr(getattr(exc, "orig", None), "pgcode", None)

    # UNIQUE violation (duplicate)
    if pgcode == errorcodes.UNIQUE_VIOLATION:  # 23505
        logger.warning("Unique constraint violation: %s", exc)
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "An object with this data already exists"
        ) from exc

    # FK violation
    if pgcode == errorcodes.FOREIGN_KEY_VIOLATION:  # 23503
        logger.warning("Foreign key constraint violation: %s", exc)
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Foreign key constraint violation"
        ) from exc

    # Other constraint issues
    logger.warning("Integrity constraint violation: %s", exc)
    raise HTTPException(
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "Data integrity constraint violation"
    ) from exc
