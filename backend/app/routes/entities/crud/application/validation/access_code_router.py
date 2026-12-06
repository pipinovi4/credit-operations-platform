from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_async_db

from app.services.entities.worker.worker_service import WorkerService

router = APIRouter(prefix="/application", tags=["Applications"])

@router.get("/validate-access-code/{access_code}")
async def validate_access_code(
    access_code: str,
    db: AsyncSession = Depends(get_async_db),
):
    """
    Validate access code (public_code) and return worker info.
    Used in: /auth/register/[token] step on Frontend.
    """
    service = WorkerService(db)

    try:
        worker = await service.get_by_public_code(access_code)

        return {
            "valid": True,
            "worker_id": str(worker.id),
            "username": worker.username,
            "department": worker.department.value if worker.department else None,
        }

    except Exception:
        return {"valid": False}
