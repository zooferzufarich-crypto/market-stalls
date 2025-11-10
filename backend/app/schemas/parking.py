"""Parking session schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ..models import VehicleType
from .common import ORMBase


class SessionCreate(BaseModel):
    """Create payload for parking session when vehicle enters."""

    plate_number: str = Field(min_length=3)
    country_code: str = Field(min_length=2, max_length=3)
    vehicle_type: VehicleType
    camera_id: UUID | None = None
    tariff_id: UUID | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class SessionClose(BaseModel):
    """Payload to close session."""

    check_out_ts: datetime | None = None
    tariff_id: UUID | None = None
    manual_adjustment: float | None = None


class SessionRead(ORMBase):
    """Session representation."""

    id: UUID
    plate_number: str
    country_code: str
    vehicle_type: VehicleType
    check_in_ts: datetime
    check_out_ts: datetime | None
    status: str
    confidence: float
    camera_id: UUID | None
    tariff_id: UUID | None


class SessionCharge(BaseModel):
    """Response payload including computed charge."""

    session: SessionRead
    amount: float
    currency: str = "UZS"
    tariff_id: UUID | None = None
