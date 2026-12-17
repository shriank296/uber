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
