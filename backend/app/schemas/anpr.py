"""Schemas related to ANPR processing."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class FrameIngest(BaseModel):
    """Payload for submitting frame to ANPR service."""

    camera_id: UUID
    image_bytes: bytes
    timestamp: datetime | None = None


class ANPRResult(BaseModel):
    """Result of plate recognition."""

    plate_number: str
    country_code: str
    confidence: float = Field(ge=0.0, le=1.0)
    vehicle_type_prediction: str | None = None
    processing_time_ms: float | None = None
