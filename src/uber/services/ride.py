from collections.abc import Sequence
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from uber.exceptions.ride import NoAvailableDriver, RideNotFound
from uber.exceptions.rider import RiderNotFound
from uber.models.enums import DriverStatus, EventStatus, EventType, RideStatus
from uber.models.outbox import OutboxEvent
from uber.models.ride import Ride
from uber.repository.outbox_event import OutboxEventRepository
from uber.repository.ride import RideRepository
from uber.repository.rider import RiderRepository
from uber.schemas.ride import RequestRideSchema, ResponseRideSchema


class RideService:
    def __init__(
        self,
        ride_repository: RideRepository,
        rider_repository: RiderRepository,
        outbox_event_repository: OutboxEventRepository,
        session: AsyncSession,
    ):
        self.ride_repository = ride_repository
        self.rider_repository = rider_repository
        self.outbox_event_repository = outbox_event_repository
        self.session = session

    async def create(self, ride_request: RequestRideSchema) -> ResponseRideSchema:
        async with self.session.begin():
            rider = await self.rider_repository.get_by_id(ride_request.rider_id)
            if not rider:
                raise RiderNotFound(rider_id=ride_request.rider_id)
            ride = Ride(**ride_request.model_dump())
            created_ride = await self.ride_repository.create(ride)
            event = OutboxEvent(
                event_type=EventType.RIDE_REQUESTED,
                aggregate_id=created_ride.id,
                payload={"ride_id": str(created_ride.id)},
                status=EventStatus.PENDING,
            )
            await self.outbox_event_repository.create(event)
            response = ResponseRideSchema.model_validate(created_ride)
        return response

    async def get_ride(self, ride_id: UUID) -> ResponseRideSchema:
        ride = await self.ride_repository.get_by_id(ride_id)
        if ride is None:
            raise RideNotFound(ride_id)
        return ResponseRideSchema.model_validate(ride)

    async def get_rides_by_rider(self, rider_id: UUID) -> Sequence[ResponseRideSchema]:
        rider = await self.rider_repository.get_by_id(rider_id)
        if not rider:
            raise RiderNotFound(rider_id=rider_id)
        rides = await self.ride_repository.get_rides_by_rider(rider_id)
        return [ResponseRideSchema.model_validate(ride) for ride in rides]

    async def assign_driver(self, ride: Ride):
        async with self.session.begin():
            driver = await self.ride_repository.get_available_driver()
            if not driver:
                raise NoAvailableDriver()
            ride.driver_id = driver.id
            ride.status = RideStatus.ACCEPTED
            driver.status = DriverStatus.ON_TRIP
