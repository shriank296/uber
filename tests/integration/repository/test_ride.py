from datetime import UTC, datetime
from uuid import uuid4

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories.driver import DriverFactory
from tests.factories.ride import RideFactory
from tests.factories.rider import RiderFactory
from uber.models.enums import DriverStatus
from uber.models.ride import Ride
from uber.repository.ride import RideRepository


async def test_get_by_id_returns_when_ride_exists(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    ride = RideFactory.build()

    session.add(ride)
    await session.flush()

    result = await ride_repository.get_by_id(ride_id=ride.id)

    assert result is not None
    assert result.id == ride.id


async def test_create_rider_success(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    ride = RideFactory.build()
    result = await ride_repository.create(ride)
    row_returned = await session.get(Ride, result.id)
    assert row_returned is not None
    assert result is row_returned


async def test_get_rides_by_rider(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    rider = RiderFactory.build()
    rides = RideFactory.build_batch(3, rider=rider)
    other_ride = RideFactory.build()

    session.add_all([*rides, other_ride])
    await session.flush()

    result = await ride_repository.get_rides_by_rider(rider.id)

    assert len(result) == 3
    assert {ride.id for ride in rides} == {ride.id for ride in result}


async def test_get_rides_by_rider_returns_empty_list(
    session: AsyncSession, ride_repository: RideRepository
) -> None:

    result = await ride_repository.get_rides_by_rider(uuid4())

    assert result == []


async def test_get_available_driver(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    # control the creation time by passing the created at explicitly
    driver1 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    )

    driver2 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 11, 0, tzinfo=UTC),
    )

    session.add_all([driver1, driver2])
    await session.flush()

    result = await ride_repository.get_available_driver()
    assert result is driver1


async def test_get_available_driver_with_same_created_at(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    driver1 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    )

    driver2 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    )

    session.add_all([driver1, driver2])
    await session.flush()

    result = await ride_repository.get_available_driver()
    expected_driver = min(driver1, driver2, key=lambda driver: driver.id)

    assert result is expected_driver


async def test_get_available_driver_with_no_driver_available(
    session: AsyncSession, ride_repository: RideRepository
) -> None:
    driver1 = DriverFactory.build(
        status=DriverStatus.ON_TRIP,
    )

    driver2 = DriverFactory.build(
        status=DriverStatus.OFFLINE,
    )

    session.add_all([driver1, driver2])
    await session.flush()

    result = await ride_repository.get_available_driver()

    assert result is None


@pytest_asyncio.fixture
async def skip_lock_test_data(session):
    driver1 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 11, 0, tzinfo=UTC),
    )

    driver2 = DriverFactory.build(
        status=DriverStatus.AVAILABLE,
        created_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
    )

    session.add_all([driver1, driver2])
    await session.commit()
    return [driver1, driver2]


async def test_get_available_driver_with_skip_lock(
    session: AsyncSession,
    session2: AsyncSession,
    ride_repository: RideRepository,
    ride_repository2: RideRepository,
    skip_lock_test_data,
) -> None:
    async with session.begin():
        result1 = await ride_repository.get_available_driver()

        async with session2.begin():
            result2 = await ride_repository2.get_available_driver()

    assert result1.id != result2.id
    assert result1.first_name == skip_lock_test_data[1].first_name
    assert result1.last_name == skip_lock_test_data[1].last_name
    assert result1.latitude == skip_lock_test_data[1].latitude
    assert result1.longitude == skip_lock_test_data[1].longitude
    assert result2.first_name == skip_lock_test_data[0].first_name
    assert result2.last_name == skip_lock_test_data[0].last_name
    assert result2.latitude == skip_lock_test_data[0].latitude
    assert result2.longitude == skip_lock_test_data[0].longitude
