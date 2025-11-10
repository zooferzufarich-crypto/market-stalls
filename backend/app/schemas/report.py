"""Reporting schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ..models import ReportChannel
from .common import ORMBase


class ReportJobCreate(BaseModel):
    """Schedule new report job."""

    name: str
    channel: ReportChannel
    cron_expr: str = Field(pattern=r"^[\\d\\*\\/,\\s]+$")
    destination: str
    enabled: bool = True


class ReportJobUpdate(BaseModel):
    """Update report job fields."""

    name: str | None = None
    channel: ReportChannel | None = None
    cron_expr: str | None = Field(default=None, pattern=r"^[\\d\\*\\/,\\s]+$")
    destination: str | None = None
    enabled: bool | None = None


class ReportJobRead(ORMBase):
    """Read model."""

    id: UUID
    name: str
    channel: ReportChannel
    cron_expr: str
    destination: str
    enabled: bool
    last_run_at: datetime | None
