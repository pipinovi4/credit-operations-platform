from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum, String, Boolean, DateTime

from app.models.mixins import UUIDMixin, TimeStampMixin, SoftDeleteMixin, AuthMixin
from app.permissions.enums import PermissionRole
from db.session import Base

class User(Base, AuthMixin, UUIDMixin, TimeStampMixin, SoftDeleteMixin):
    """
    Base user model used as a parent class for all user roles:
    Application, Worker, Broker, and Admin.

    Inherits:
    - UUIDMixin: provides UUID primary key as 'id'
    - TimeStampMixin: provides 'created_at' and 'updated_at' fields

    This class serves as a polymorphic base for role-based subclasses.
    """

    __tablename__ = 'users'

    #
    username: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )
    # Username of the user in Telegram, used for display/logging/search

    role: Mapped[PermissionRole] = mapped_column(
        Enum(PermissionRole),
        nullable=False
    )
    # Enum-based user role: defines access level and behavior (e.g., client, admin)

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
    )
    # Logical flag indicating if the user is allowed to access the system

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now(), nullable=False)

    credit_reminders: Mapped[list["CreditReminder"]] = relationship(
        "CreditReminder",
        back_populates="creator",
        foreign_keys="CreditReminder.created_by",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    
    __mapper_args__ = {
        "polymorphic_on": role,
        "polymorphic_identity": "user",
    }

    def __repr__(self):
        """
        Developer-friendly string representation for debugging/logging purposes.
        """
        return f"<User: ({self.role.value}) ID={self.id} active={self.is_active}>"
