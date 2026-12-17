from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PUUID
from sqlalchemy.orm import Mapped, mapped_column

from uber.models.base import Base
from uber.models.enums import EventStatus, EventType
from uber.models.mixin import TimeStampMixin


class OutboxEvent(TimeStampMixin, Base):
    __tablename__ = "outbox_events"
    id: Mapped[UUID] = mapped_column(
        PUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    event_type: Mapped[EventType] = mapped_column(
        Enum(
            EventType,
            name="outbox_event_type",
            values_callable=lambda enum_class: [member.value for member in enum_class],
        ),
    )
    aggregate_id: Mapped[UUID] = mapped_column(PUUID(as_uuid=True))
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    status: Mapped[EventStatus] = mapped_column(
        Enum(
            EventStatus,
            name="outbox_event_status",
            values_callable=lambda enum_class: [member.value for member in enum_class],
        ),
        default=EventStatus.PENDING,
        index=True,
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    locked_by: Mapped[str | None] = mapped_column(String)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
