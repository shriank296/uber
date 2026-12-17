from uuid import UUID

from uber.exceptions.base import AppException


class RideNotFound(AppException):
    def __init__(self, ride_id: UUID):
        self.ride_id = ride_id
        super().__init__(
            message="Ride not found",
            code="RIDE_NOT_FOUND",
            status_code=404,
        )


class NoAvailableDriver(AppException):
    def __init__(self):
        super().__init__(
            message="No driver available currently",
            code="DRIVER_NOT_AVAILABLE",
            status_code=404,
        )
