"""Parking sessions API."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..database import get_session
from ..models import ParkingSession
from ..schemas.parking import SessionCharge, SessionClose, SessionCreate, SessionRead
from ..services.tariff import compute_session_charge

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post("", response_model=SessionRead, status_code=status.HTTP_201_CREATED)
async def create_session(
    payload: SessionCreate,
    session: AsyncSession = Depends(get_session),
) -> ParkingSession:
    """Create a new parking session, usually after ANPR detection."""

    # Prevent duplicate open sessions for the same plate
    statement = (
        select(ParkingSession)
        .where(ParkingSession.plate_number == payload.plate_number)
        .where(ParkingSession.status == "open")
    )
    existing = (await session.execute(statement)).scalars().first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Active session already exists for this plate",
        )

    parking_session = ParkingSession.model_validate(
        payload,
        update={
            "status": "open",
            "check_in_ts": datetime.utcnow(),
        },
    )
    session.add(parking_session)
    await session.commit()
    await session.refresh(parking_session)
    return parking_session


@router.get("", response_model=list[SessionRead])
async def list_sessions(
    status_filter: str | None = Query(None, description="Filter by status"),
    session: AsyncSession = Depends(get_session),
) -> list[ParkingSession]:
    """List parking sessions."""

    statement = select(ParkingSession).order_by(ParkingSession.check_in_ts.desc())
    if status_filter:
        statement = statement.where(ParkingSession.status == status_filter)

    result = await session.execute(statement)
    return list(result.scalars().all())


@router.get("/{session_id}", response_model=SessionRead)
async def get_session(
    session_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> ParkingSession:
    """Fetch specific session."""

    parking_session = await session.get(ParkingSession, session_id)
    if not parking_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return parking_session


@router.post("/{session_id}/close", response_model=SessionCharge)
async def close_session(
    session_id: UUID,
    payload: SessionClose,
    session: AsyncSession = Depends(get_session),
) -> SessionCharge:
    """Close parking session and compute final charge."""

    parking_session = await session.get(ParkingSession, session_id)
    if not parking_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if parking_session.status != "open":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session already closed",
        )

    check_out_ts = payload.check_out_ts or datetime.utcnow()
    parking_session.check_out_ts = check_out_ts
    parking_session.status = "closed"

    if payload.tariff_id:
        parking_session.tariff_id = payload.tariff_id

    session.add(parking_session)
    await session.commit()
    await session.refresh(parking_session)

    amount, tariff = await compute_session_charge(parking_session, session)
    if payload.manual_adjustment is not None:
        amount = round(payload.manual_adjustment, 2)

    return SessionCharge(
        session=SessionRead.model_validate(parking_session),
        amount=amount,
        currency=tariff.currency if tariff else "UZS",
        tariff_id=tariff.id if tariff else parking_session.tariff_id,
    )
