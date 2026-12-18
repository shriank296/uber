from collections.abc import Iterable

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories.driver import DriverFactory
from tests.factories.rider import RiderFactory
from uber.models.driver import Driver
from uber.models.rider import Rider
from uber.repository.outbox_event import OutboxEventRepository
from uber.repository.ride import RideRepository
from uber.repository.rider import RiderRepository


@pytest.fixture
def ride_repository(session: AsyncSession) -> RideRepository:
    return RideRepository(session)


@pytest.fixture
def ride_repository2(session2: AsyncSession) -> RideRepository:
    return RideRepository(session2)


@pytest_asyncio.fixture
async def create_rider(session: AsyncSession) -> Rider:
    rider = RiderFactory.build()
    async with session.begin():
        session.add(rider)
        await session.flush()
    return rider


@pytest_asyncio.fixture
async def create_driver(session: AsyncSession):
    async def _create_driver(**kwargs) -> Driver:
        driver = DriverFactory.build(**kwargs)
        async with session.begin():
            session.add(driver)
            await session.flush()
        return driver

    return _create_driver


@pytest_asyncio.fixture
async def create_multiple_riders(session: AsyncSession) -> Iterable[Rider]:
    riders = RiderFactory.build_batch(5)
    async with session.begin():
        session.add_all(riders)
        await session.flush()
    return riders


@pytest.fixture
def rider_repository(session: AsyncSession) -> RiderRepository:
    return RiderRepository(session)


@pytest.fixture
def outbox_event_repository(session: AsyncSession) -> OutboxEventRepository:
    return OutboxEventRepository(session)
