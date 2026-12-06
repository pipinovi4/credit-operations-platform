from __future__ import annotations
from typing import Dict, Any, List
from telegram import Bot

from repository.application import ApplicationRepository
from repository.files import FileRepository
import os
from typing import Tuple
from core.logger import log


class ApplicationSubmitService:
    """
    High-level orchestrator:
    - flatten answers
    - create application (text-only)
    - upload files sequentially
    - patch application with file URLs
    """

    def __init__(self, bot: Bot):
        self.bot = bot
        self.app_repo = ApplicationRepository()
        self.files_repo = FileRepository()

    # ------------------------------------------------------------------
    # 1) Extract canonical values from wizard.answers
    #    {"first_name": {"canonical": "Alex"}, ...}
    # ------------------------------------------------------------------
    @staticmethod
    def flatten_answers(answers: Dict[str, Any]) -> Dict[str, Any]:
        result = {}
        for key, val in answers.items():
            canonical = val["canonical"]

            if key == "access_code":
                if canonical in ("SKIP", "", None):
                    result[key] = None
                else:
                    result[key] = canonical
                continue

            result[key] = canonical
        return result

    # ------------------------------------------------------------------
    # 2) Separate text and file fields
    #    file-fields → UploadFile lists
    #    text fields → string/number
    # ------------------------------------------------------------------
    @staticmethod
    def split_file_fields(flat_data: Dict[str, Any]):
        text_fields = {}
        file_fields = {}  # key -> list[dict] (telegram file refs)

        for key, value in flat_data.items():
            if (
                isinstance(value, list)
                and value
                and isinstance(value[0], dict)
                and "file_id" in value[0]
            ):
                file_fields[key] = value
            else:
                text_fields[key] = value

        return text_fields, file_fields

    # ------------------------------------------------------------------
    # 3) Main method — SUBMIT
    # ------------------------------------------------------------------
    async def submit(
        self, telegram_id: int, answers: Dict[str, Any], access_code: str | None = None
    ):
        """
        Full submit pipeline:
        1) flatten answers
        2) split files / non-files
        3) create application (no files)
        4) upload files one-by-one
        5) patch application with URLs
        """

        # 1) flatten
        flat_data = self.flatten_answers(answers)

        # 2) split into text + files
        text_fields, file_fields = self.split_file_fields(flat_data)

        # 3) CREATE application (only text)
        created = await self.app_repo.create(
            telegram_id=telegram_id, data=text_fields, access_code=access_code
        )
        app_id = created["id"]

        # 4) upload files sequentially
        patch_payload = {}

        for field_name, tg_files in file_fields.items():
            urls: List[str] = []

            for meta in tg_files:
                file_id = meta["file_id"]

                raw_filename = meta.get("name")
                raw_content_type = meta.get("mime")

                tg_file = await self.bot.get_file(file_id)
                data = bytes(await tg_file.download_as_bytearray())

                filename, content_type = self.detect_upload_meta(
                    field_name=field_name,
                    original_name=raw_filename,
                    original_mime=raw_content_type,
                    data=data,
                )

                log.debug(
                    "Uploading %s as %s (%s, %d bytes)",
                    field_name, filename, content_type, len(data),
                )

                resp = await self.files_repo.upload(
                    application_id=app_id,
                    field_name=field_name,
                    files=[(filename, data, content_type)],
                )
                urls.extend(resp["urls"])

            patch_payload[field_name] = urls
        # 5) PATCH application (attach file URLs)
        if patch_payload:
            await self.app_repo.patch(app_id, patch_payload)

        return app_id, patch_payload

    @staticmethod
    def detect_upload_meta(
        field_name: str,
        original_name: str | None,
        original_mime: str | None,
        data: bytes,
    ) -> Tuple[str, str]:
        mime = (original_mime or "").lower().strip()
        name = (original_name or "").strip()

        allowed_mime_to_ext = {
            "image/png": ".png",
            "image/jpeg": ".jpg",
            "image/webp": ".webp",
            "application/pdf": ".pdf",
        }

        allowed_ext_to_mime = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".pdf": "application/pdf",
        }

        if mime in allowed_mime_to_ext:
            ext = allowed_mime_to_ext[mime]
            if name:
                root, current_ext = os.path.splitext(name)
                if current_ext.lower() not in allowed_ext_to_mime:
                    name = f"{root or field_name}{ext}"
            else:
                name = f"{field_name}{ext}"
            return name, mime

        if name:
            ext = os.path.splitext(name)[1].lower()
            if ext in allowed_ext_to_mime:
                normalized_mime = allowed_ext_to_mime[ext]
                normalized_name = name[:-5] + ".jpg" if ext == ".jpeg" else name
                return normalized_name, normalized_mime

        # 3. Magic bytes
        if data.startswith(b"%PDF-"):
            return f"{field_name}.pdf", "application/pdf"

        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            return f"{field_name}.png", "image/png"

        if data.startswith(b"\xff\xd8\xff"):
            return f"{field_name}.jpg", "image/jpeg"

        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return f"{field_name}.webp", "image/webp"

        # 4. If nothing remains
        return f"{field_name}.bin", "application/octet-stream"
