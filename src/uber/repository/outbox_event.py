from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from uber.models.outbox import OutboxEvent


class OutboxEventRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, event: OutboxEvent) -> OutboxEvent:
        """Create an outbox event"""
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_by_aggregate_id(
        self, aggregate_id: UUID
    ) -> Sequence[OutboxEvent] | None:
        """Get sequence of outbox events by aggregate id"""
        statement = select(OutboxEvent).where(OutboxEvent.aggregate_id == aggregate_id)
        return (await self.session.scalars(statement)).all()
