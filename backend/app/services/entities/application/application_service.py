from typing import (
    Sequence,
    TypeVar,
    Type,
    cast,
    List,
    Tuple,
    Optional,
    cast as tcast,
)
from datetime import datetime
from uuid import UUID

from sqlalchemy.orm.attributes import flag_modified
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, and_, func

from app.models.entities.applications.application import Application
from app.services.entities.application.application_queries import (
    search_clause_for_application,
)
from app.services.entities.user import UserService
from app.services.entities.types import DeletedFilter
from app.utils.decorators import handle_exceptions

ApplicationT = TypeVar("ApplicationT", bound=Application)


class ApplicationService(UserService):
    def __init__(self, db: AsyncSession, model: Type[ApplicationT] = Application):
        super().__init__(db)
        self.model = model
#
    # -------------------------------------------------------
    # GET ONE
    # -------------------------------------------------------
    @handle_exceptions(raise_404=True)
    async def get_by_id(self, application_id: UUID) -> ApplicationT:
        stmt = (
            select(self.model)
            .where(self.model.id == application_id)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )
        result = await self.db.execute(stmt)
        return cast(ApplicationT, result.scalar_one())

    @handle_exceptions()
    async def get_all_by_telegram_id(
        self,
        telegram_id: int,
        include_deleted: bool = False,
    ) -> Sequence[ApplicationT]:
        stmt = (
            select(self.model)
            .where(self.model.telegram_id == telegram_id)
            .order_by(self.model.created_at.desc())
        )
        if not include_deleted:
            stmt = stmt.where(self.model.is_deleted == False)

        result = await self.db.execute(stmt)
        return cast(Sequence[ApplicationT], result.scalars().all())

    @handle_exceptions(raise_404=True)
    async def get_by_id_for_telegram(
        self,
        telegram_id: int,
        application_id: UUID,
    ) -> ApplicationT:
        stmt = (
            select(self.model)
            .where(self.model.id == application_id)
            .where(self.model.telegram_id == telegram_id)
            .options(
                selectinload(Application.worker),
                selectinload(Application.broker),
                selectinload(Application.credit),
            )
        )
        result = await self.db.execute(stmt)
        return cast(ApplicationT, result.scalar_one())

    # -------------------------------------------------------
    # GET ALL
    # -------------------------------------------------------
    @handle_exceptions()
    async def get_all(self, include_deleted=False) -> Sequence[ApplicationT]:
        stmt = select(self.model)
        if not include_deleted:
            stmt = stmt.where(self.model.is_deleted == False)
        result = await self.db.execute(stmt)
        return cast(Sequence[ApplicationT], result.scalars().all())

    # -------------------------------------------------------
    # CREATE
    # -------------------------------------------------------
    @handle_exceptions()
    async def create(self, telegram_id: int, data: dict) -> ApplicationT:
        app = self.model(telegram_id=telegram_id, data=data)
        self.db.add(app)
        await self.db.commit()
        await self.db.refresh(app)
        return cast(ApplicationT, app)

    # -------------------------------------------------------
    # UPDATE (FULL model update)
    # -------------------------------------------------------
    @handle_exceptions()
    async def update(self, application_id: UUID, payload: dict) -> ApplicationT:

        # ---------------------------------------
        # Logging
        # ---------------------------------------
        app = await self.get_by_id(application_id)

        for k, v in payload.items():
            if k == "data":
                current = app.data or {}
                incoming = v or {}

                # 🔥 remove None values and empty strings
                incoming = {
                    kk: vv
                    for kk, vv in incoming.items()
                    if vv is not None and not (isinstance(vv, str) and vv.strip() == "")
                }

                app.data = {**current, **incoming}
                flag_modified(app, "data")
            else:
                setattr(app, k, v)

        await self.db.commit()

        return app

    # -------------------------------------------------------
    # SOFT DELETE
    # -------------------------------------------------------
    @handle_exceptions()
    async def soft_delete(self, application_id: UUID):
        app = await self.get_by_id(application_id)
        app.is_deleted = True
        await self.db.commit()
        return app

    @handle_exceptions()
    async def hard_delete(self, application_id: UUID):
        app = await self.get_by_id(application_id)
        self.db.delete(app)
        self.db.commit()
        
    @handle_exceptions()
    async def restore(self, application_id: UUID):
        app = await self.get_by_id(application_id)
        app.is_deleted = False
        await self.db.commit()
        return app

    @staticmethod
    @handle_exceptions()
    async def application_list_paginated(
        *,
        db: AsyncSession,
        model: Type[Application],
        skip: int,
        limit: int,
        broker_id: Optional[UUID],
        worker_id: Optional[UUID],
        telegram_id: Optional[int],
        created_from: Optional[datetime],
        created_to: Optional[datetime],
        deleted: DeletedFilter,
        search: Optional[str],
    ) -> Tuple[List[Application], int]:
        where = []

        # deletion
        if deleted == "active":
            where.append(model.is_deleted.is_(False))
        elif deleted == "only":
            where.append(model.is_deleted.is_(True))

        if broker_id:
            where.append(model.broker_id == broker_id)

        if worker_id:
            where.append(model.worker_id == worker_id)

        if telegram_id:
            where.append(model.telegram_id == telegram_id)

        if created_from:
            where.append(model.created_at >= created_from)
        if created_to:
            where.append(model.created_at <= created_to)

        sc = search_clause_for_application(search or "")
        if sc is not None:
            where.append(sc)

        base_ids = select(model.id)
        if where:
            base_ids = base_ids.where(and_(*where))

        total = int(
            (
                await db.execute(select(func.count()).select_from(base_ids.subquery()))
            ).scalar_one()
        )

        data_stmt = select(model)
        if where:
            data_stmt = data_stmt.where(and_(*where))

        data_stmt = (
            data_stmt.options(
                selectinload(model.worker),
                selectinload(model.broker),
                selectinload(model.credits),
            )
            .order_by(model.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        rows = (await db.execute(data_stmt)).scalars().all()
        return tcast(List[Application], rows), total