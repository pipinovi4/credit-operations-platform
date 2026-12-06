"""
Yes/No validator.

Used for binary steps where only 'Yes' or 'No' buttons are allowed.
"""

from typing import Tuple
from .base import ok, error


async def validate_yes_no(value: str) -> Tuple[bool, str]:
    if value in ("Yes", "No"):
        return ok(value)

    return error("Please select the “Yes” or “No” button.")


__all__ = ["validate_yes_no"]
