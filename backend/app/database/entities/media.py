from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import Base

if TYPE_CHECKING:
    from .media_configuration import MediaConfiguration
    from .original_file import OriginalFile
    from .processed_file import ProcessedFile


class Media(Base):
    __tablename__ = 'media'

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default='NIEZATWIERDZONY')

    original_file: Mapped[OriginalFile | None] = relationship(
        back_populates='media',
        cascade='all, delete-orphan',
        lazy='selectin',
        uselist=False,
    )
    processed_file: Mapped[ProcessedFile | None] = relationship(
        back_populates='media',
        cascade='all, delete-orphan',
        lazy='selectin',
        uselist=False,
    )
    media_configuration: Mapped[MediaConfiguration | None] = relationship(
        back_populates='media',
        cascade='all, delete-orphan',
        lazy='selectin',
        uselist=False,
    )
