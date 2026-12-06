from typing import Tuple, Any

from services.validators.base import error, ok

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
}

MAX_SIZE_MB = 10

async def validate_document(value: Any) -> Tuple[bool, Any]:
    """
    value:
    {
        file_id,
        mime_type,
        file_size
    }
    """

    def validate_one(f: dict):
        if "file_id" not in f:
            return error("file.invalid")

        mime = f.get("mime_type")
        size = f.get("file_size")

        # ✅ type
        if mime and mime not in ALLOWED_TYPES:
            return error(f"file.invalid_type:{mime}")

        # ✅ size
        if size and size > MAX_SIZE_MB * 1024 * 1024:
            return error("file.too_large")

        return ok(f)

    # ONE
    if isinstance(value, dict):
        return validate_one(value)

    # MULTI
    if isinstance(value, list):
        if not value:
            return error("files.empty")

        for f in value:
            valid, err = validate_one(f)
            if not valid:
                return valid, err

        return ok(value)

    return error("file.invalid_format")