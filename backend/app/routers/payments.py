"""Payment handling API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..database import get_session
from ..models import ParkingSession, Payment
from ..schemas.payment import PaymentCreate, PaymentRead, PaymentUpdate

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("", response_model=PaymentRead, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payload: PaymentCreate,
    session: AsyncSession = Depends(get_session),
) -> Payment:
    """Register payment attempt."""

    parking_session = await session.get(ParkingSession, payload.session_id)
    if not parking_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    payment = Payment.model_validate(payload)
    session.add(payment)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await session.refresh(payment)
    return payment


@router.get("", response_model=list[PaymentRead])
async def list_payments(
    session_id: UUID | None = None,
    session: AsyncSession = Depends(get_session),
) -> list[Payment]:
    """List payments optionally filtered by session."""

    statement = select(Payment).order_by(Payment.processed_at.desc())
    if session_id:
        statement = statement.where(Payment.session_id == session_id)
    result = await session.execute(statement)
    return list(result.scalars().all())


@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(
    payment_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> Payment:
    """Retrieve payment by ID."""

    payment = await session.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment


@router.patch("/{payment_id}", response_model=PaymentRead)
async def update_payment(
    payment_id: UUID,
    payload: PaymentUpdate,
    session: AsyncSession = Depends(get_session),
) -> Payment:
    """Update payment status or fiscal data."""

    payment = await session.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(payment, key, value)

    session.add(payment)
    await session.commit()
    await session.refresh(payment)
    return payment
