"""Camera schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from .common import ORMBase


class CameraCreate(BaseModel):
    """Payload for registering a camera."""

    name: str
    stream_url: str
    location: str | None = None


class CameraUpdate(BaseModel):
    """Patch payload for camera."""

    name: str | None = None
    stream_url: str | None = None
    is_active: bool | None = None
    location: str | None = None


class CameraRead(ORMBase):
    """Camera representation."""

    id: UUID
    name: str
    stream_url: str
    is_active: bool
    last_heartbeat: datetime | None
    location: str | None = None
