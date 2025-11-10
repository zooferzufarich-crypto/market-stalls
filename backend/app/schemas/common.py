"""Common schema utilities."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ORMBase(BaseModel):
    """Base schema with orm_mode enabled."""

    model_config = ConfigDict(from_attributes=True)


class IdentifiedSchema(ORMBase):
    """Schema that includes an identifier."""

    id: UUID


class TimestampedSchema(IdentifiedSchema):
    """Schema that includes timestamps."""

    created_at: datetime | None = None
    updated_at: datetime | None = None
