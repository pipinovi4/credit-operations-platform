# backend/app/routes/uploads/files_router.py

from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.settings import settings
from app.routes.entities.crud.types import PresignByUrlRequest, PresignByUrlResponse
from app.storage.s3 import presign_get
from typing import List
from uuid import UUID

from db.session import get_async_db
from app.storage.s3 import upload_bytes

from app.services.entities.application.application_file_service import (
    ApplicationFileService,
)
from app.schemas.entities.applications.application_files_schema import (
    ApplicationFileCreate,
    DeleteFilesRequestSchema,
    UploadFilesResponseSchema,
    DeleteFilesResponseSchema,
    ApplicationFileOut,
    ReplaceFileResponseSchema,
)

import logging

logger = logging.getLogger(__name__)

public_router = APIRouter(
    prefix="/files",
    tags=["Files"],
)

private_router = APIRouter(
    prefix="/files",
    tags=["Files"],
    # dependencies=[
    #     Depends(
    #         require_role(
    #             *(PermissionRole.ADMIN, PermissionRole.BROKER, PermissionRole.WORKER)
    #         )
    #     )
    # ],
)


# -------------------------------------------------------------------
# POST /files/upload  — upload + save metadata
# -------------------------------------------------------------------
@public_router.post(
    "/upload",
    status_code=status.HTTP_200_OK,
    response_model=UploadFilesResponseSchema,
    tags=["Upload"],
)
async def upload_files(
    application_id: UUID = Form(...),
    field_name: str = Form(...),
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_async_db),
):
    """
    Upload files to S3-compatible storage and store metadata in DB.
    Always returns list of URLs (even if 1 file).
    """
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files uploaded",
        )

    service = ApplicationFileService(db)
    urls: List[str] = []

    import os

    ALLOWED_MIME = {
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/webp": ".webp",
        "application/pdf": ".pdf",
    }

    ALLOWED_EXT = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".pdf": "application/pdf",
    }

    try:
        for file in files:
            data = await file.read()
            if not data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"File {file.filename} is empty",
                )

            filename = file.filename or "file"
            ct = (file.content_type or "").lower().strip()

            # 1) try MIME type
            ext = ALLOWED_MIME.get(ct)

            # 2) if the MIME type is invalid or unknown, fall back to the filename
            if not ext:
                guessed_ext = os.path.splitext(filename)[1].lower()
                guessed_mime = ALLOWED_EXT.get(guessed_ext)

                if guessed_mime:
                    ct = guessed_mime
                    ext = guessed_ext if guessed_ext != ".jpeg" else ".jpg"

            if not ext:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file.content_type}",
                )

            url = upload_bytes(data, filename, ct)
            urls.append(url)

            schema = ApplicationFileCreate(
                application_id=application_id,
                field_name=field_name,
                url=url,
                content_type=ct,
                size=len(data),
            )

            await service.create(schema)

        return UploadFilesResponseSchema(urls=urls)

    except Exception:
        logger.exception("Application file request failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {e}",
        )


# -------------------------------------------------------------------
# DELETE /files/delete  — soft delete by URLs
# -------------------------------------------------------------------
@private_router.delete(
    "/delete",
    status_code=status.HTTP_200_OK,
    response_model=DeleteFilesResponseSchema,
    tags=["Delete"],
)
async def delete_files(
    body: DeleteFilesRequestSchema,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Soft delete uploaded files by URLs (sets is_deleted = True).
    Does NOT remove files from S3.
    """
    if not body.urls:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No URLs provided",
        )

    service = ApplicationFileService(db)
    urls_str = [str(url) for url in body.urls]
    deleted_count = await service.soft_delete_by_urls(urls_str)

    if deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No matching files found",
        )

    return DeleteFilesResponseSchema(
        status="success",
        deleted=deleted_count,
    )


# -------------------------------------------------------------------
# GET /files/by-application/{application_id}
# -------------------------------------------------------------------
@private_router.get(
    "/{application_id}",
    status_code=status.HTTP_200_OK,
    response_model=List[ApplicationFileOut],
    tags=["Read"],
)
async def get_files_by_application(
    application_id: UUID,
    include_deleted: bool = False,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Return ALL files for application_id.
    Always returns list (may be an empty list).
    """
    service = ApplicationFileService(db)
    files = await service.get_by_application(
        application_id=application_id,
        include_deleted=include_deleted,
    )
    return files


# -------------------------------------------------------------------
# GET /files/{application_id}/{field_name}
# -------------------------------------------------------------------
@private_router.get(
    "/{application_id}/{field_name}",
    status_code=status.HTTP_200_OK,
    response_model=List[ApplicationFileOut],
    tags=["Read"],
)
async def get_files_by_application_and_field(
    application_id: UUID,
    field_name: str,
    include_deleted: bool = False,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Return ALL files for given application_id + field_name.
    Also always an array ([], [..]).
    """
    service = ApplicationFileService(db)
    files = await service.get_by_application_and_field(
        application_id=application_id,
        field_name=field_name,
        include_deleted=include_deleted,
    )

    return files


__all__ = [
    "private_router",
    "public_router",
]


@private_router.post("/presign-by-url", response_model=PresignByUrlResponse)
async def presign_by_url(body: PresignByUrlRequest):
    object_key = body.url

    if object_key.startswith("http"):
        from urllib.parse import urlparse

        parsed = urlparse(object_key)
        path = parsed.path

        marker = f"/{settings.S3_BUCKET}/"
        i = path.find(marker)
        if i != -1:
            object_key = path[i + len(marker) :]

    signed = presign_get(object_key)

    return PresignByUrlResponse(url=signed)


@private_router.patch(
    "/replace/new-file",
    status_code=status.HTTP_200_OK,
    response_model=ReplaceFileResponseSchema,
    tags=["Replace"],
)
async def replace_file(
    application_id: UUID = Form(...),
    field_name: str = Form(...),
    old_url: str = Form(...),
    index: int | None = Form(None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_async_db),
):
    file_service = ApplicationFileService(db)

    data = await file.read()

    old_url_value, new_url = await file_service.replace_file(
        application_id=application_id,
        field_name=field_name,
        old_url=old_url,
        index=index,
        filename=file.filename or "file",
        content_type=file.content_type,
        data=data,
    )

    return ReplaceFileResponseSchema(
        status="success",
        old_url=old_url_value,
        new_url=new_url,
        field_name=field_name,
        index=index,
    )