"""Database models for the parking backend."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel


class VehicleType(str, Enum):
    """Enumerated vehicle types supported for tariff differentiation."""

    passenger = "passenger"
    truck = "truck"
    bus = "bus"
    motorcycle = "motorcycle"
    special = "special"


class Camera(SQLModel, table=True):
    """Registered camera sources."""

    id: UUID = Field(default_factory=uuid4, primary_key=True, nullable=False)
    name: str
    stream_url: str
    is_active: bool = Field(default=True)
    last_heartbeat: datetime | None = None
    location: str | None = None

    parking_sessions: list["ParkingSession"] = Relationship(back_populates="camera")


class Tariff(SQLModel, table=True):
    """Tariff rules per vehicle type and schedule."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str
    vehicle_type: VehicleType = Field(sa_column_kwargs={"nullable": False})
    base_rate: float  # fixed entry price
    hourly_rate: float
    daily_cap: Optional[float] = None
    currency: str = "UZS"
    grace_period_minutes: int = 15
    is_active: bool = True

    sessions: list["ParkingSession"] = Relationship(back_populates="tariff")


class ParkingSession(SQLModel, table=True):
    """Parking session triggered by ANPR detection."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    plate_number: str = Field(index=True)
    country_code: str = Field(index=True)
    vehicle_type: VehicleType = Field(sa_column_kwargs={"nullable": False})
    check_in_ts: datetime = Field(default_factory=datetime.utcnow, index=True)
    check_out_ts: datetime | None = Field(default=None, index=True)
    confidence: float = Field(default=0.0)
    status: str = Field(default="open", index=True)

    camera_id: UUID | None = Field(default=None, foreign_key="camera.id")
    tariff_id: UUID | None = Field(default=None, foreign_key="tariff.id")

    camera: Camera | None = Relationship(back_populates="parking_sessions")
    tariff: Tariff | None = Relationship(back_populates="sessions")
    payments: list["Payment"] = Relationship(back_populates="session")


class PaymentMethod(str, Enum):
    """Supported payment methods."""

    cash = "cash"
    card = "card"
    qr = "qr"
    integration = "integration"


class Payment(SQLModel, table=True):
    """Payment records tied to parking sessions."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(foreign_key="parkingsession.id")
    amount: float
    currency: str = "UZS"
    method: PaymentMethod
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    receipt_number: str | None = Field(default=None, index=True)
    fiscal_payload: str | None = None
    status: str = Field(default="pending")

    session: ParkingSession = Relationship(back_populates="payments")


class ReportChannel(str, Enum):
    """Channels supported for distributing reports."""

    server = "server"
    email = "email"
    telegram = "telegram"


class ReportJob(SQLModel, table=True):
    """Scheduled reporting jobs."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str
    channel: ReportChannel
    cron_expr: str = Field(description="Cron schedule, e.g. '0 8 * * *'")
    destination: str
    last_run_at: datetime | None = None
    enabled: bool = True


class SyncEvent(SQLModel, table=True):
    """Buffered events awaiting synchronization to central server."""

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    entity: str
    payload: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    retries: int = 0
    next_retry_at: datetime | None = None
    status: str = Field(default="pending", index=True)
