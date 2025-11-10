"""Payment schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from ..models import PaymentMethod
from .common import ORMBase


class PaymentCreate(BaseModel):
    """Payload to register payment attempt."""

    session_id: UUID
    amount: float = Field(ge=0)
    currency: str = "UZS"
    method: PaymentMethod
    receipt_number: str | None = None
    fiscal_payload: str | None = None


class PaymentUpdate(BaseModel):
    """Partial update for payment status."""

    status: str | None = None
    receipt_number: str | None = None
    fiscal_payload: str | None = None


class PaymentRead(ORMBase):
    """Payment representation."""

    id: UUID
    session_id: UUID
    amount: float
    currency: str
    method: PaymentMethod
    processed_at: datetime
    receipt_number: str | None
    fiscal_payload: str | None
    status: str
