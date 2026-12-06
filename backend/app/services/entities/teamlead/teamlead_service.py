from typing import TypeVar, cast, Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.auth import PasswordService
from app.services.entities import UserService
from app.permissions import PermissionRole
from app.models.entities.users.teamlead import TeamLead
from app.utils.decorators import handle_exceptions
from app.schemas.entities.users.teamlead_schema import TeamLeadSchema


TeamLeadT = TypeVar("TeamLeadT", bound=TeamLead)


class TeamLeadService(UserService):
    """
    TeamLeadService handles all async CRUD operations for TeamLead users.

    Inherits:
        UserService – Provides shared user logic.

    Public Methods:
        - get_by_id(teamlead_id): Fetch a specific TeamLead by UUID.
        - get_by_email(email): Fetch a TeamLead by email.
        - get_all_teamleads(): Retrieve all TeamLeads.
        - create(teamlead_data): Create a new TeamLead user.
        - update(teamlead_id, updates): Update TeamLead fields.
        - delete(teamlead_id): Permanently delete TeamLead.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.db = db

    @handle_exceptions(raise_404=True)
    async def get_by_id(self, teamlead_id: UUID) -> TeamLeadT:
        result = await self.db.execute(
            select(TeamLead).where(
                TeamLead.id == teamlead_id,
                TeamLead.is_deleted == False,
            )
        )
        return cast(TeamLeadT, result.scalar_one_or_none())

    @handle_exceptions()
    async def get_by_email(self, email: str) -> TeamLeadT | None:
        stmt = select(TeamLead).where(
            TeamLead.email == email,
            TeamLead.is_deleted == False,
        )
        result = await self.db.execute(stmt)
        return cast(TeamLeadT | None, result.scalar_one_or_none())

    @handle_exceptions()
    async def get_all_teamleads(self) -> Sequence[TeamLeadT]:
        result = await self.db.execute(
            select(TeamLead).where(
                TeamLead.role == PermissionRole.TEAM_LEAD,
                TeamLead.is_deleted == False,
            )
        )
        return cast(Sequence[TeamLeadT], result.scalars().all())

    @handle_exceptions()
    async def create(self, teamlead_data: TeamLeadSchema.Create) -> TeamLeadT:
        updated_teamlead_data = teamlead_data.model_dump()

        updated_teamlead_data["password_hash"] = PasswordService.hash(
            updated_teamlead_data.pop("password")
        )

        updated_teamlead_data["role"] = PermissionRole.TEAM_LEAD

        teamlead = TeamLead(**updated_teamlead_data)

        self.db.add(teamlead)
        await self.db.flush()
        await self.db.refresh(teamlead)

        return cast(TeamLeadT, teamlead)

    @handle_exceptions()
    async def update(
        self,
        teamlead_id: UUID,
        updates: TeamLeadSchema.Update,
    ) -> TeamLeadT:
        teamlead = await self.get_by_id(teamlead_id)

        for key, value in updates.model_dump(exclude_unset=True).items():
            if value is not None:
                setattr(teamlead, key, value)

        await self.db.commit()
        await self.db.refresh(teamlead)

        return cast(TeamLeadT, teamlead)

    @handle_exceptions()
    async def delete(self, teamlead_id: UUID) -> TeamLeadT:
        teamlead = await self.get_by_id(teamlead_id)

        await self.db.delete(teamlead)
        await self.db.commit()

        return cast(TeamLeadT, teamlead)