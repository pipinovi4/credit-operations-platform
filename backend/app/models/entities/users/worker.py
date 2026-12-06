from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID as PGUUID
import uuid
import enum
import random
import string

from app.models.entities.users.user import User
from app.models.mixins import TimeStampAuthMixin, DynamicLinkAuthMixin
from app.permissions import PermissionRole

def generate_public_code(length: int = 10) -> str:
    """
    Generate a random alphanumeric code:
    - uppercase letters
    - lowercase letters
    - digits
    """
    alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits
    return ''.join(random.choices(alphabet, k=length))

class DepartmentEnum(enum.Enum):
    ALPHA = "Alpha"
    BETA = "Beta"

class Worker(User, TimeStampAuthMixin, DynamicLinkAuthMixin):
    """
    SQLAlchemy model representing a system worker (internal employee).

    Workers are responsible for managing application applications via the admin panel.
    They have full access to applications they oversee and may receive credits
    based on performance.

    Inherits:
    - User: Base user model with core fields (ID, role, etc.)
    - TimeStampAuthMixin: Adds tracking of `last_login_at` timestamp
    - DynamicLinkAuthMixin: Enables temporary access via a secure dynamic link
    """

    __tablename__ = "workers"

    # Primary key UUID, inherited from User table (joined-table inheritance)
    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    public_code: Mapped[str] = mapped_column(
        String(16),
        unique=True,
        nullable=False,
        index=True,
        default=lambda: generate_public_code(10)
    )

    # One-to-many relationship: this worker can manage multiple applications
    applications: Mapped[list["Application"]] = relationship(
        "Application",
        back_populates="worker",
        foreign_keys="Application.worker_id",
        cascade="save-update, merge",
        passive_deletes=True,
    )

    department: Mapped[DepartmentEnum] = mapped_column(
        Enum(DepartmentEnum, name="department_enum"),
        nullable=True,
    )

    credits: Mapped[list["Credit"]] = relationship(
        "Credit",
        back_populates="worker",
        foreign_keys="Credit.worker_id",
        cascade="all",
        passive_deletes=True,
    )

    team_lead_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("team_leads.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    team_lead: Mapped["TeamLead | None"] = relationship(
        "TeamLead",
        back_populates="workers",
        foreign_keys=[team_lead_id],
    )

    team_lead_join_requests: Mapped[list["TeamLeadJoinRequest"]] = relationship(
        "TeamLeadJoinRequest",
        back_populates="worker",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # Used to identify this subclass in SQLAlchemy polymorphic queries
    __mapper_args__ = {
        "inherit_condition": (id == User.id),
        "polymorphic_identity": PermissionRole.WORKER,
    }

    def __repr__(self) -> str:
        """
        Developer-friendly string representation.
        """
        return f"Worker(id={self.id}, username={self.username})"
