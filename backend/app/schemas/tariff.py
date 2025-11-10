"""Tariff schemas."""

from uuid import UUID

from pydantic import BaseModel, Field

from ..models import VehicleType
from .common import ORMBase


class TariffBase(BaseModel):
    name: str
    vehicle_type: VehicleType
    base_rate: float = Field(ge=0)
    hourly_rate: float = Field(ge=0)
    daily_cap: float | None = Field(default=None, ge=0)
    currency: str = "UZS"
    grace_period_minutes: int = Field(default=15, ge=0)


class TariffCreate(TariffBase):
    """Payload for creating tariff."""

    is_active: bool = True


class TariffUpdate(BaseModel):
    """Payload for updating tariff."""

    name: str | None = None
    vehicle_type: VehicleType | None = None
    base_rate: float | None = Field(default=None, ge=0)
    hourly_rate: float | None = Field(default=None, ge=0)
    daily_cap: float | None = Field(default=None, ge=0)
    currency: str | None = None
    grace_period_minutes: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class TariffRead(ORMBase):
    """Tariff representation."""

    id: UUID
    name: str
    vehicle_type: VehicleType
    base_rate: float
    hourly_rate: float
    daily_cap: float | None
    currency: str
    grace_period_minutes: int
    is_active: bool
