from fastapi import (
    APIRouter, Depends, Body, status, HTTPException, Query
)
from typing import List
from uuid import UUID
from datetime import datetime, UTC
from app.schemas.entities.applications.application_schema import (
    ApplicationCreate,
    ApplicationOut,
    ApplicationUpdate,
)
from app.services.entities.application.application_service import ApplicationService
from app.services.entities.worker.worker_service import WorkerService
from pydantic import ValidationError
from db.session import get_async_db
import logging


# ---------------------------------------
# Logging
# ---------------------------------------
log = logging.getLogger("credit_ops.s3")


router = APIRouter(prefix="/application", tags=["Applications"])


def _get_service(db) -> ApplicationService:
    return ApplicationService(db)


# ============================================================
# GET BY ID
# ============================================================
@router.get("/{application_id}", response_model=ApplicationOut)
async def get_application(application_id: UUID, db=Depends(get_async_db)):
    try:
        service = _get_service(db)
        app_obj = await service.get_by_id(application_id)
        return app_obj

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Internal server error: {str(e)}")


# ============================================================
# CREATE (POST) with optional access_code
# ============================================================
@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=ApplicationOut,
)
async def create_application(
    data: ApplicationCreate = Body(...),
    db=Depends(get_async_db),
):
    """
    Create an application.

    If access_code is passed:
      - validate Worker
      - assign worker_id
      - set taken_at_worker
    """
    try:
        app_service = ApplicationService(db)
        worker_service = WorkerService(db)

        # 1. Create application (base)
        created = await app_service.create(
            data.telegram_id,
            data.data
        )

        # 2. If access_code exists — attach worker
        if data.access_code:
            try:
                worker = await worker_service.get_by_public_code(data.access_code)

                await app_service.update(
                    created.id,
                    {
                        "worker_id": worker.id,
                        "taken_at_worker": datetime.now(UTC),
                    }
                )
            except HTTPException:
                # Invalid access code → ignore silently (or raise based on your logic)
                pass

        # 3. Return with relations
        refreshed = await app_service.get_by_id(created.id)
        return ApplicationOut.model_validate(refreshed)

    except ValidationError as ve:
        raise HTTPException(400, f"Validation error: {ve.json()}")

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(500, f"Internal server error: {str(e)}")

# ============================================================
# PATCH (UPDATE)
# ============================================================
@router.patch(
    "/{application_id}",
    status_code=status.HTTP_200_OK,
    response_model=ApplicationOut,
)
async def update_application(
    application_id: UUID,
    data: ApplicationUpdate = Body(...),
    db=Depends(get_async_db),
):
    try:
        service = ApplicationService(db)

        patch = data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        log.warning(f"[PATCH] application_id={application_id}")
        log.warning(f"[PATCH] raw_body={data}")
        log.warning(f"[PATCH] parsed_patch={patch}")

        updated = await service.update(application_id, patch)

        log.warning(f"[PATCH] updated.data={getattr(updated, 'data', None)}")

        return ApplicationOut.model_validate(updated)

    except ValidationError as ve:
        log.error(f"[PATCH][VALIDATION_ERROR] {ve.json()}")
        raise HTTPException(400, f"Validation error: {ve.json()}")

    except Exception as e:
        log.exception(f"[PATCH][ERROR] application_id={application_id} error={str(e)}")
        raise HTTPException(500, f"Internal server error: {str(e)}")

PATCH_BLACKLIST = {
    "telegram_id",
    "worker_id",
    "broker_id",
    "created_at",
    "updated_at",
    "id",
}

# ============================================================
# SOFT DELETE
# ============================================================
@router.delete(
    "/soft/{application_id}",
    status_code=status.HTTP_200_OK,
)
async def soft_delete_application(application_id: UUID, db=Depends(get_async_db)):
    try:
        service = ApplicationService(db)

        await service.soft_delete(application_id)

        return {"status": "success", "message": "Application soft-deleted"}

    except Exception as e:
        raise HTTPException(500, f"Internal server error: {str(e)}")

# ============================================================
# BOT: GET ALL APPLICATIONS BY TELEGRAM_ID
# GET /api/entities/application/bot/{telegram_id}?include_deleted=false
# ============================================================
@router.get("/bot/{telegram_id}", response_model=List[ApplicationOut])
async def bot_list_applications_by_telegram_id(
    telegram_id: int,
    include_deleted: bool = Query(False),
    db=Depends(get_async_db),
):
    service = _get_service(db)
    items = await service.get_all_by_telegram_id(telegram_id, include_deleted=include_deleted)
    return [ApplicationOut.model_validate(x) for x in items]

# ============================================================
# BOT: GET ONE APPLICATION BY ID + TELEGRAM_ID (with assignment)
# GET /api/entities/application/bot/{telegram_id}/{application_id}
# ============================================================
@router.get("/bot/{telegram_id}/{application_id}", response_model=ApplicationOut)
async def bot_get_application_for_telegram_id(
    telegram_id: int,
    application_id: UUID,
    db=Depends(get_async_db),
):
    service = _get_service(db)
    obj = await service.get_by_id_for_telegram(telegram_id, application_id)
    return ApplicationOut.model_validate(obj)