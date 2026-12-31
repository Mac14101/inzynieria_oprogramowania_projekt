from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .. import Base

if TYPE_CHECKING:
    from .media import Media


class MediaConfiguration(Base):
    __tablename__ = 'media_configurations'

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    media_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey('media.id', ondelete='CASCADE'),
        unique=True,
        nullable=False,
    )
    text: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    voice: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    face: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    media: Mapped[Media] = relationship(back_populates='media_configuration')
