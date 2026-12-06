"""
Access code validator integrated with ValidationRepository.

Validation logic:
    - call ValidationRepository.validate_access_code(code)
    - backend endpoint (via repo):
        GET /entities/worker/validate/<code>
    - expected backend result: {"valid": true/false}
"""

from typing import Tuple
from .base import ok, error
from repository.validation import ValidationRepository

# Use lazy initialization if dependency injection is needed
_repo = ValidationRepository()


async def validate_access_code(value: str | None):
    if value is None:
        return ok(None)

    value = value.strip()

    if not value:
        return ok(None)

    try:
        resp = await _repo.validate_access_code(value)
        is_valid = resp.get("valid", False)
    except Exception:
        return error("access_code.unavailable")

    if not is_valid:
        return error("access_code.invalid")

    return ok(value)



__all__ = ["validate_access_code"]
