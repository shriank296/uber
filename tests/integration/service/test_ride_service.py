import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from tests.factories.ride import RideFactory
from tests.factories.rider import RiderFactory
from uber.models.enums import EventStatus, EventType, RideStatus
from uber.repository.outbox_event import OutboxEventRepository
from uber.repository.ride import RideRepository
from uber.repository.rider import RiderRepository
from uber.schemas.ride import RequestRideSchema
from uber.services.ride import RideService


@pytest.fixture
def ride_service(
    ride_repository: RideRepository,
    rider_repository: RiderRepository,
    outbox_event_repository: OutboxEventRepository,
    session: AsyncSession,
):
    return RideService(
        ride_repository, rider_repository, outbox_event_repository, session
    )


async def test_ride_create(
    ride_service: RideService,
    session: AsyncSession,
    clean_database: None,
):
    rider = RiderFactory.build()
    session.add(rider)
    await session.commit()
    ride_obj = RideFactory.build(rider_id=rider.id)
    ride_in = RequestRideSchema.model_validate(
        {
            "rider_id": ride_obj.rider_id,
            "pickup_latitude": ride_obj.pickup_latitude,
            "pickup_longitude": ride_obj.pickup_longitude,
            "drop_latitude": ride_obj.drop_latitude,
            "drop_longitude": ride_obj.drop_longitude,
        }
    )
    response = await ride_service.create(ride_in)
    outbox_events = await ride_service.outbox_event_repository.get_by_aggregate_id(
        response.id
    )
    result = filter(lambda x: x.event_type == EventType.RIDE_REQUESTED, outbox_events)
    event = next(result)
    assert response.pickup_latitude == float(ride_obj.pickup_latitude)
    assert response.status == RideStatus.REQUESTED
    assert event.aggregate_id == response.id
    assert event.status == EventStatus.PENDING
    assert event.payload["ride_id"] == str(response.id)
    assert event.published_at is None
    assert event.locked_by is None
    assert event.locked_until is None
