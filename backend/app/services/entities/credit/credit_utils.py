from fastapi import HTTPException, status
from uuid import UUID

from app.models.entities.credits.credit import Credit
from app.services.entities.worker.worker_service import WorkerService
from sqlalchemy.ext.asyncio import AsyncSession


def ensure_broker_access(credit: Credit, broker_id: UUID):
    if credit.broker_id != broker_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

def ensure_worker_access(credit: Credit, worker_id: UUID):
    if credit.worker_id != worker_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

async def ensure_teamlead_access(db: AsyncSession, credit: Credit, teamlead_id: UUID):
    service = WorkerService(db)
    worker = await service.get_by_id(credit.worker_id)
    if worker is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Worker not found"
        )

    if worker.team_lead_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    if worker.team_lead_id != teamlead_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )