from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import Base

if TYPE_CHECKING:
    from .media import Media


class ProcessedFile(Base):
    __tablename__ = 'processed_files'

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    media_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey('media.id', ondelete='CASCADE'),
        unique=True,
        nullable=False,
    )
    path: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)

    media: Mapped[Media] = relationship(back_populates='processed_file')
