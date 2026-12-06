import uuid
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Text, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from app.models.mixins import SoftDeleteMixin, TimeStampMixin
from db.session import Base

class ApplicationFile(Base, SoftDeleteMixin, TimeStampMixin):
    __tablename__ = "application_files"

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    application_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False
    )

    field_name: Mapped[str] = mapped_column(String(255), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str] = mapped_column(String(255))
    size: Mapped[int] = mapped_column(Integer)

    def __init__(
        self,
        application_id: uuid.UUID,
        field_name: str,
        url: str,
        content_type: str | None = None,
        size: int | None = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.application_id = application_id
        self.field_name = field_name
        self.url = url
        self.content_type = content_type
        self.size = size

__all__ = ["ApplicationFile"]