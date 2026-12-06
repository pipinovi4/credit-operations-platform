from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_async_db

from app.models.entities.users.user import User
from app.permissions.checker import require_role
from app.permissions.enums import PermissionRole
from app.types.entities.teamlead import TeamLeadJoinRequestStatus

from app.services.entities.teamlead.teamlead_join_request_service import (
    TeamLeadJoinRequestService,
)

from app.schemas.auth.teamlead_join_request import (
    TeamLeadLookupOut,
    TeamLeadJoinRequestCreateIn,
    WorkerJoinRequestOut,
    TeamLeadIncomingJoinRequestOut,
    TeamLeadPaginatedIncomingJoinRequestsOut
)

router = APIRouter(
    prefix="/team_lead/join",
    tags=["teamlead:join-requests"],
    # dependencies=[Depends(require_role([PermissionRole.WORKER, PermissionRole.TEAM_LEAD]))],
)


async def get_current_worker_id(
        user: User = Depends(require_role(PermissionRole.WORKER)),
) -> UUID:
    return user.id


async def get_current_team_lead_id(
        user: User = Depends(require_role(PermissionRole.TEAM_LEAD)),
) -> UUID:
    return user.id


# -----------------------------------------------------------
# WORKER: LOOKUP TEAMLEAD BY PUBLIC CODE
# -----------------------------------------------------------

@router.get(
    "/lookup/{public_code}",
    response_model=TeamLeadLookupOut,
)
async def lookup_team_lead_by_code(
        public_code: str,
        _: UUID = Depends(get_current_worker_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)
    team_lead = await service.lookup_team_lead_by_code(public_code)
    return TeamLeadLookupOut.model_validate(team_lead)


# -----------------------------------------------------------
# WORKER: CREATE JOIN REQUEST
# -----------------------------------------------------------

@router.get(
    "/incoming",
    response_model=TeamLeadPaginatedIncomingJoinRequestsOut,
    summary="Paginated list of incoming team lead requests",
)
async def get_incoming_team_lead_join_requests(
    status: TeamLeadJoinRequestStatus | None = Query(
        default=None,
        description="Filter by request status",
    ),
    skip: int = Query(
        0,
        ge=0,
        description="Number of records to skip",
    ),
    limit: int = Query(
        20,
        ge=1,
        le=100,
        description="Number of records to return",
    ),
    team_lead_id: UUID = Depends(get_current_team_lead_id),
    db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    requests, total = await service.get_incoming_requests(
        team_lead_id=team_lead_id,
        status=status,
        skip=skip,
        limit=limit,
    )

    return {
        "requests": [
            TeamLeadIncomingJoinRequestOut.model_validate(item)
            for item in requests
        ],
        "total": total,
    }

# -----------------------------------------------------------
# WORKER: MY REQUESTS
# -----------------------------------------------------------

@router.get(
    "/requests/me",
    response_model=list[WorkerJoinRequestOut],
)
async def get_my_team_lead_join_requests(
        worker_id: UUID = Depends(get_current_worker_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)
    requests = await service.get_worker_requests(worker_id)
    return [WorkerJoinRequestOut.model_validate(item) for item in requests]


# -----------------------------------------------------------
# WORKER: CANCEL REQUEST
# -----------------------------------------------------------

@router.patch(
    "/requests/{request_id}/cancel",
    response_model=WorkerJoinRequestOut,
)
async def cancel_my_team_lead_join_request(
        request_id: UUID,
        worker_id: UUID = Depends(get_current_worker_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    join_request = await service.cancel_request(
        worker_id=worker_id,
        request_id=request_id,
    )

    return WorkerJoinRequestOut.model_validate(join_request)


# -----------------------------------------------------------
# TEAMLEAD: INCOMING REQUESTS
# -----------------------------------------------------------

@router.get(
    "/incoming",
    response_model=list[TeamLeadIncomingJoinRequestOut],
)
async def get_incoming_team_lead_join_requests(
        status: TeamLeadJoinRequestStatus | None = Query(default=None),
        team_lead_id: UUID = Depends(get_current_team_lead_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    requests = await service.get_incoming_requests(
        team_lead_id=team_lead_id,
        status=status,
    )

    return [TeamLeadIncomingJoinRequestOut.model_validate(item) for item in requests]


# -----------------------------------------------------------
# TEAMLEAD: APPROVE REQUEST
# -----------------------------------------------------------

@router.patch(
    "/incoming/{request_id}/approve",
    response_model=TeamLeadIncomingJoinRequestOut,
)
async def approve_team_lead_join_request(
        request_id: UUID,
        team_lead_id: UUID = Depends(get_current_team_lead_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    join_request = await service.approve_request(
        team_lead_id=team_lead_id,
        request_id=request_id,
    )

    return TeamLeadIncomingJoinRequestOut.model_validate(join_request)


# -----------------------------------------------------------
# TEAMLEAD: REJECT REQUEST
# -----------------------------------------------------------

@router.patch(
    "/incoming/{request_id}/reject",
    response_model=TeamLeadIncomingJoinRequestOut,
)
async def reject_team_lead_join_request(
        request_id: UUID,
        team_lead_id: UUID = Depends(get_current_team_lead_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    join_request = await service.reject_request(
        team_lead_id=team_lead_id,
        request_id=request_id,
    )

    return TeamLeadIncomingJoinRequestOut.model_validate(join_request)


@router.post(
    "/requests/change",
    response_model=WorkerJoinRequestOut,
    status_code=201,
)
async def create_team_lead_change_request(
        payload: TeamLeadJoinRequestCreateIn,
        worker_id: UUID = Depends(get_current_worker_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    join_request = await service.create_change_request(
        worker_id=worker_id,
        public_code=payload.public_code,
    )

    return WorkerJoinRequestOut.model_validate(join_request)


@router.patch(
    "/workers/{worker_id}/remove",
)
async def remove_worker_from_my_team(
        worker_id: UUID,
        team_lead_id: UUID = Depends(get_current_team_lead_id),
        db: AsyncSession = Depends(get_async_db),
):
    service = TeamLeadJoinRequestService(db)

    worker = await service.remove_worker_from_team(
        team_lead_id=team_lead_id,
        worker_id=worker_id,
    )

    return {
        "status": 200,
        "message": "Worker removed from TeamLead",
        "worker_id": worker.id,
        "team_lead_id": worker.team_lead_id,
    }
