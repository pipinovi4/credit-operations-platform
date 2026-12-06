from __future__ import annotations

from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload

from app.models.entities.users.teamlead import TeamLead
from app.models.entities.users.worker import Worker
from app.models.entities.auth.teamlead_join_request import TeamLeadJoinRequest
from app.types.entities.teamlead import TeamLeadJoinRequestStatus


class TeamLeadJoinRequestService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def lookup_team_lead_by_code(self, public_code: str) -> TeamLead:
        stmt = select(TeamLead).where(TeamLead.public_code == public_code)

        result = await self.db.execute(stmt)
        team_lead = result.scalar_one_or_none()

        if team_lead is None:
            raise HTTPException(status_code=404, detail="TeamLead not found by public code")

        return team_lead

    async def create_change_request(
            self,
            worker_id: UUID,
            public_code: str,
    ) -> TeamLeadJoinRequest:
        team_lead = await self.lookup_team_lead_by_code(public_code)

        worker_stmt = select(Worker).where(Worker.id == worker_id)
        worker_result = await self.db.execute(worker_stmt)
        worker = worker_result.scalar_one_or_none()

        if worker is None:
            raise HTTPException(status_code=404, detail="Worker not found")

        if worker.team_lead_id is None:
            raise HTTPException(
                status_code=409,
                detail="Worker does not belong to any TeamLead yet. Use create request endpoint instead.",
            )

        if worker.team_lead_id == team_lead.id:
            raise HTTPException(
                status_code=409,
                detail="Worker already belongs to this TeamLead",
            )

        existing_stmt = select(TeamLeadJoinRequest).where(
            TeamLeadJoinRequest.worker_id == worker_id,
            TeamLeadJoinRequest.team_lead_id == team_lead.id,
            TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.PENDING,
        )

        existing_result = await self.db.execute(existing_stmt)
        existing_request = existing_result.scalar_one_or_none()

        if existing_request is not None:
            raise HTTPException(
                status_code=409,
                detail="Worker already has a pending request to this TeamLead",
            )

        await self.db.execute(
            update(TeamLeadJoinRequest)
            .where(
                TeamLeadJoinRequest.worker_id == worker_id,
                TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.PENDING,
            )
            .values(status=TeamLeadJoinRequestStatus.CANCELLED)
        )

        join_request = TeamLeadJoinRequest(
            worker_id=worker_id,
            team_lead_id=team_lead.id,
            status=TeamLeadJoinRequestStatus.PENDING,
        )

        self.db.add(join_request)
        await self.db.commit()

        return await self.get_worker_request_by_id(
            worker_id=worker_id,
            request_id=join_request.id,
        )

    async def get_worker_requests(
            self,
            worker_id: UUID,
    ) -> list[TeamLeadJoinRequest]:
        stmt = (
            select(TeamLeadJoinRequest)
            .options(selectinload(TeamLeadJoinRequest.team_lead))
            .where(TeamLeadJoinRequest.worker_id == worker_id)
            .order_by(TeamLeadJoinRequest.created_at.desc())
        )

        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_worker_request_by_id(
            self,
            worker_id: UUID,
            request_id: UUID,
    ) -> TeamLeadJoinRequest:
        stmt = (
            select(TeamLeadJoinRequest)
            .options(selectinload(TeamLeadJoinRequest.team_lead))
            .where(
                TeamLeadJoinRequest.id == request_id,
                TeamLeadJoinRequest.worker_id == worker_id,
            )
        )

        result = await self.db.execute(stmt)
        join_request = result.scalar_one_or_none()

        if join_request is None:
            raise HTTPException(status_code=404, detail="Join request not found")

        return join_request

    async def cancel_request(
            self,
            worker_id: UUID,
            request_id: UUID,
    ) -> TeamLeadJoinRequest:
        join_request = await self.get_worker_request_by_id(
            worker_id=worker_id,
            request_id=request_id,
        )

        if join_request.status != TeamLeadJoinRequestStatus.PENDING:
            raise HTTPException(
                status_code=409,
                detail="Only pending request can be cancelled",
            )

        join_request.status = TeamLeadJoinRequestStatus.CANCELLED

        await self.db.commit()
        await self.db.refresh(join_request)

        return join_request

    async def get_incoming_requests(
            self,
            team_lead_id: UUID,
            status: TeamLeadJoinRequestStatus | None = None,
            skip: int = 0,
            limit: int = 5,
    ) -> tuple[list[TeamLeadJoinRequest], int]:
        filters = [
            TeamLeadJoinRequest.team_lead_id == team_lead_id,
        ]

        if status is not None:
            filters.append(TeamLeadJoinRequest.status == status)

        where_clause = and_(*filters)

        total_stmt = (
            select(func.count(TeamLeadJoinRequest.id))
            .where(where_clause)
        )

        total = (await self.db.execute(total_stmt)).scalar_one()

        stmt = (
            select(TeamLeadJoinRequest)
            .options(
                selectinload(TeamLeadJoinRequest.worker),
            )
            .where(where_clause)
            .order_by(TeamLeadJoinRequest.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(stmt)

        return list(result.scalars().all()), total

    async def approve_request(
            self,
            team_lead_id: UUID,
            request_id: UUID,
    ) -> TeamLeadJoinRequest:
        join_request = await self._get_incoming_request_or_404(
            team_lead_id=team_lead_id,
            request_id=request_id,
        )

        if join_request.status != TeamLeadJoinRequestStatus.PENDING:
            raise HTTPException(
                status_code=409,
                detail="Only pending request can be approved",
            )

        worker_stmt = select(Worker).where(Worker.id == join_request.worker_id)
        worker_result = await self.db.execute(worker_stmt)
        worker = worker_result.scalar_one_or_none()

        if worker is None:
            raise HTTPException(status_code=404, detail="Worker not found")

        if worker.team_lead_id == team_lead_id:
            join_request.status = TeamLeadJoinRequestStatus.APPROVED
            await self.db.commit()

            return await self._get_incoming_request_or_404(
                team_lead_id=team_lead_id,
                request_id=request_id,
            )

        previous_team_lead_id = worker.team_lead_id

        worker.team_lead_id = team_lead_id
        join_request.status = TeamLeadJoinRequestStatus.APPROVED

        await self.db.execute(
            update(TeamLeadJoinRequest)
            .where(
                TeamLeadJoinRequest.worker_id == worker.id,
                TeamLeadJoinRequest.id != join_request.id,
                TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.PENDING,
            )
            .values(status=TeamLeadJoinRequestStatus.CANCELLED)
        )

        if previous_team_lead_id is not None:
            await self.db.execute(
                update(TeamLeadJoinRequest)
                .where(
                    TeamLeadJoinRequest.worker_id == worker.id,
                    TeamLeadJoinRequest.team_lead_id == previous_team_lead_id,
                    TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.APPROVED,
                )
                .values(status=TeamLeadJoinRequestStatus.CANCELLED)
            )

        await self.db.commit()

        return await self._get_incoming_request_or_404(
            team_lead_id=team_lead_id,
            request_id=request_id,
        )

    async def reject_request(
            self,
            team_lead_id: UUID,
            request_id: UUID,
    ) -> TeamLeadJoinRequest:
        join_request = await self._get_incoming_request_or_404(
            team_lead_id=team_lead_id,
            request_id=request_id,
        )

        if join_request.status != TeamLeadJoinRequestStatus.PENDING:
            raise HTTPException(
                status_code=409,
                detail="Only pending request can be rejected",
            )

        join_request.status = TeamLeadJoinRequestStatus.REJECTED

        await self.db.commit()
        await self.db.refresh(join_request)

        return join_request

    async def _get_incoming_request_or_404(
            self,
            team_lead_id: UUID,
            request_id: UUID,
    ) -> TeamLeadJoinRequest:
        stmt = (
            select(TeamLeadJoinRequest)
            .options(selectinload(TeamLeadJoinRequest.worker))
            .where(
                TeamLeadJoinRequest.id == request_id,
                TeamLeadJoinRequest.team_lead_id == team_lead_id,
            )
        )

        result = await self.db.execute(stmt)
        join_request = result.scalar_one_or_none()

        if join_request is None:
            raise HTTPException(status_code=404, detail="Join request not found")

        return join_request

    async def remove_worker_from_team(
            self,
            team_lead_id: UUID,
            worker_id: UUID,
    ) -> Worker:
        worker_stmt = (
            select(Worker)
            .where(
                Worker.id == worker_id,
                Worker.team_lead_id == team_lead_id,
            )
        )

        worker_result = await self.db.execute(worker_stmt)
        worker = worker_result.scalar_one_or_none()

        if worker is None:
            raise HTTPException(
                status_code=404,
                detail="Worker not found in your team",
            )

        worker.team_lead_id = None

        await self.db.execute(
            update(TeamLeadJoinRequest)
            .where(
                TeamLeadJoinRequest.worker_id == worker_id,
                TeamLeadJoinRequest.team_lead_id == team_lead_id,
                TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.APPROVED,
            )
            .values(status=TeamLeadJoinRequestStatus.CANCELLED)
        )

        await self.db.commit()
        await self.db.refresh(worker)

        return worker

    async def create_request(
            self,
            worker_id: UUID,
            public_code: str,
    ) -> TeamLeadJoinRequest:
        team_lead = await self.lookup_team_lead_by_code(public_code)

        worker_stmt = select(Worker).where(Worker.id == worker_id)
        worker_result = await self.db.execute(worker_stmt)
        worker = worker_result.scalar_one_or_none()

        if worker is None:
            raise HTTPException(status_code=404, detail="Worker not found")

        if worker.team_lead_id is not None:
            raise HTTPException(
                status_code=409,
                detail="Worker already belongs to a TeamLead. Use change request endpoint.",
            )

        existing_stmt = select(TeamLeadJoinRequest).where(
            TeamLeadJoinRequest.worker_id == worker_id,
            TeamLeadJoinRequest.status == TeamLeadJoinRequestStatus.PENDING,
        )

        existing_result = await self.db.execute(existing_stmt)
        existing_request = existing_result.scalar_one_or_none()

        if existing_request is not None:
            raise HTTPException(
                status_code=409,
                detail="Worker already has a pending TeamLead join request",
            )

        join_request = TeamLeadJoinRequest(
            worker_id=worker_id,
            team_lead_id=team_lead.id,
            status=TeamLeadJoinRequestStatus.PENDING,
        )

        self.db.add(join_request)
        await self.db.commit()

        return await self.get_worker_request_by_id(
            worker_id=worker_id,
            request_id=join_request.id,
        )
