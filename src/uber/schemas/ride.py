from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from uber.models.enums import RideStatus


class RequestRideSchema(BaseModel):
    rider_id: UUID
    pickup_latitude: Annotated[float, Field(ge=-90.0, le=90.0, allow_inf_nan=False)]
    pickup_longitude: Annotated[float, Field(ge=-180.0, le=180.0, allow_inf_nan=False)]
    drop_latitude: Annotated[float, Field(ge=-90.0, le=90.0, allow_inf_nan=False)]
    drop_longitude: Annotated[float, Field(ge=-180.0, le=180.0, allow_inf_nan=False)]

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
    )


class ResponseRideSchema(BaseModel):
    id: UUID
    rider_id: UUID
    driver_id: UUID | None
    pickup_latitude: Annotated[float, Field(ge=-90.0, le=90.0, allow_inf_nan=False)]
    pickup_longitude: Annotated[float, Field(ge=-180.0, le=180.0, allow_inf_nan=False)]
    drop_latitude: Annotated[float, Field(ge=-90.0, le=90.0, allow_inf_nan=False)]
    drop_longitude: Annotated[float, Field(ge=-180.0, le=180.0, allow_inf_nan=False)]
    status: RideStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        serialize_by_alias=True,
    )
