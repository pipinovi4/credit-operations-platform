"""
Date range validator.

Expected format:
    DD.MM.YYYY - DD.MM.YYYY

Checks:
    • correct format of both dates
    • start <= end
    • year range reasonable (1900–2100)
"""

import re
from datetime import datetime
from typing import Tuple
from .base import ok, error


DATE_RE = re.compile(
    r"^\s*(\d{2}\.\d{2}\.\d{4})\s*[-–]\s*(\d{2}\.\d{2}\.\d{4})\s*$"
)


async def validate_date_range(value: str) -> Tuple[bool, str]:
    m = DATE_RE.match(value)
    if not m:
        return error("Enter dates in the format DD.MM.YYYY - DD.MM.YYYY")

    start_s, end_s = m.groups()

    try:
        start = datetime.strptime(start_s, "%d.%m.%Y")
        end = datetime.strptime(end_s, "%d.%m.%Y")
    except ValueError:
        return error("Invalid date. Check the entered value.")

    if start.year < 1900 or end.year > 2100:
        return error("The year must be between 1900 and 2100.")

    if start > end:
        return error("The start date cannot be later than the end date.")

    return ok(value)


__all__ = ["validate_date_range"]
