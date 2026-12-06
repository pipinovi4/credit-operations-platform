# backend/app/services/entities/application/application_file_service.py

from typing import List
from uuid import UUID

from app.storage.s3 import upload_bytes, delete_object_by_url
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
import os
from app.models.entities.applications.application_file import ApplicationFile
from app.models.entities.applications.application import Application
from app.schemas.entities.applications.application_files_schema import ApplicationFileCreate
from app.utils.decorators import handle_exceptions

import logging

logger = logging.getLogger(__name__)


class ApplicationFileService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # -------------------------------------------------------
    # CREATE FILE RECORD (metadata, S3 upload happens earlier)
    # -------------------------------------------------------
    @handle_exceptions()
    async def create(self, schema: ApplicationFileCreate) -> ApplicationFile:
        obj = ApplicationFile(
            application_id=schema.application_id,
            field_name=schema.field_name,
            url=schema.url,
            content_type=schema.content_type,
            size=schema.size,
        )

        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    # -------------------------------------------------------
    # GET FILES BY APPLICATION (ALWAYS LIST)
    # -------------------------------------------------------
    @handle_exceptions()
    async def get_by_application(
        self,
        application_id: UUID,
        include_deleted: bool = False,
    ) -> List[ApplicationFile]:
        stmt = select(ApplicationFile).where(
            ApplicationFile.application_id == application_id
        )

        if not include_deleted:
            stmt = stmt.where(ApplicationFile.is_deleted == False)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # -------------------------------------------------------
    # GET FILES BY APPLICATION + FIELD_NAME (ALWAYS LIST)
    # -------------------------------------------------------
    @handle_exceptions()
    async def get_by_application_and_field(
        self,
        application_id: UUID,
        field_name: str,
        include_deleted: bool = False,
    ) -> List[ApplicationFile]:
        stmt = select(ApplicationFile).where(
            ApplicationFile.application_id == application_id,
            ApplicationFile.field_name == field_name,
        )

        if not include_deleted:
            stmt = stmt.where(ApplicationFile.is_deleted == False)

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    # -------------------------------------------------------
    # SOFT DELETE BY URL LIST
    # -------------------------------------------------------
    @handle_exceptions()
    async def soft_delete_by_urls(self, urls: List[str]) -> int:
        if not urls:
            return 0

        stmt = select(ApplicationFile).where(ApplicationFile.url.in_(urls))

        result = await self.db.execute(stmt)
        records = list(result.scalars().all())

        if not records:
            return 0

        for r in records:
            r.is_deleted = True

        await self.db.commit()
        return len(records)

    @handle_exceptions()
    async def replace_file(
        self,
        application_id: UUID,
        field_name: str,
        old_url: str,
        index: int | None,
        filename: str,
        content_type: str | None,
        data: bytes,
    ) -> tuple[str, str]:
        if not data:
            raise HTTPException(status_code=400, detail="File is empty")

        allowed_mime = {
            "image/png": ".png",
            "image/jpeg": ".jpg",
            "image/webp": ".webp",
            "application/pdf": ".pdf",
        }

        allowed_ext = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".pdf": "application/pdf",
        }

        ct = (content_type or "").lower().strip()
        ext = allowed_mime.get(ct)

        if not ext:
            guessed_ext = os.path.splitext(filename or "file")[1].lower()
            guessed_mime = allowed_ext.get(guessed_ext)
            if guessed_mime:
                ct = guessed_mime
                ext = guessed_ext if guessed_ext != ".jpeg" else ".jpg"

        if not ext:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {content_type}",
            )

        file_stmt = select(ApplicationFile).where(
            ApplicationFile.application_id == application_id,
            ApplicationFile.field_name == field_name,
            ApplicationFile.url == old_url,
            ApplicationFile.is_deleted == False,
        )
        file_result = await self.db.execute(file_stmt)
        old_record = file_result.scalar_one_or_none()

        if not old_record:
            raise HTTPException(
                status_code=404,
                detail="Old file record not found",
            )

        app_stmt = select(Application).where(
            Application.id == application_id,
            Application.is_deleted == False,
        )
        app_result = await self.db.execute(app_stmt)
        application = app_result.scalar_one_or_none()

        if not application:
            raise HTTPException(
                status_code=404,
                detail="Application not found",
            )

        current_data = dict(application.data or {})

        if field_name not in current_data:
            raise HTTPException(
                status_code=400,
                detail=f"Field '{field_name}' not found in application data",
            )

        field_value = current_data[field_name]

        if isinstance(field_value, list):
            if index is None:
                raise HTTPException(
                    status_code=400,
                    detail="Index is required for file list replacement",
                )

            if index < 0 or index >= len(field_value):
                raise HTTPException(
                    status_code=400,
                    detail=f"Index {index} is out of range",
                )

            if field_value[index] != old_url:
                raise HTTPException(
                    status_code=400,
                    detail="Old URL does not match application.data at given index",
                )

            updated_list = list(field_value)
            updated_list[index] = "__TEMP_NEW_URL__"
            current_data[field_name] = updated_list

        elif isinstance(field_value, str):
            if field_value != old_url:
                raise HTTPException(
                    status_code=400,
                    detail="Old URL does not match application.data field value",
                )
            current_data[field_name] = "__TEMP_NEW_URL__"

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Field '{field_name}' is not a file URL or list of file URLs",
            )

        new_url = upload_bytes(data, filename or "file", ct)

        if isinstance(current_data[field_name], list):
            updated_list = list(current_data[field_name])
            updated_list[index] = new_url
            current_data[field_name] = updated_list
        else:
            current_data[field_name] = new_url

        application.data = current_data

        new_record = ApplicationFile(
            application_id=application_id,
            field_name=field_name,
            url=new_url,
            content_type=ct,
            size=len(data),
        )
        self.db.add(new_record)

        await self.db.flush()

        try:
            delete_object_by_url(old_record.url)
            await self.db.delete(old_record)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()

            try:
                delete_object_by_url(new_url)
            except HTTPException:
                raise
            except Exception:
                logger.exception("Application file operation failed")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Upload failed: {e}",
                )

        await self.db.refresh(new_record)
        return old_url, new_url

__all__ = ["ApplicationFileService"]
