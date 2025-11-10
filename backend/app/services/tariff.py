"""Tariff calculation utilities."""

from __future__ import annotations

from datetime import datetime
from typing import Tuple

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..models import ParkingSession, Tariff


async def _get_tariff_for_session(
    parking_session: ParkingSession,
    session: AsyncSession,
) -> Tariff | None:
    """Resolve tariff for session either via explicit reference or by vehicle type."""

    if parking_session.tariff_id:
        return await session.get(Tariff, parking_session.tariff_id)

    statement = (
        select(Tariff)
        .where(Tariff.vehicle_type == parking_session.vehicle_type)
        .where(Tariff.is_active.is_(True))
        .order_by(Tariff.base_rate.desc())
    )
    result = await session.execute(statement)
    return result.scalars().first()


def _calculate_amount(
    tariff: Tariff,
    check_in: datetime,
    check_out: datetime,
) -> float:
    """Calculate amount using tariff rules."""

    duration_hours = (check_out - check_in).total_seconds() / 3600
    duration_hours = max(duration_hours, 0.0)

    # Grace period logic
    if duration_hours * 60 <= tariff.grace_period_minutes:
        return 0.0

    amount = tariff.base_rate
    remaining_hours = max(duration_hours - (tariff.grace_period_minutes / 60), 0.0)
    amount += remaining_hours * tariff.hourly_rate

    if tariff.daily_cap is not None:
        days = (check_out.date() - check_in.date()).days + 1
        amount = min(amount, tariff.daily_cap * days)

    return round(amount, 2)


async def compute_session_charge(
    parking_session: ParkingSession,
    session: AsyncSession,
) -> Tuple[float, Tariff | None]:
    """Compute payable amount for parking session."""

    tariff = await _get_tariff_for_session(parking_session, session)
    if not tariff:
        return 0.0, None

    check_out_ts = parking_session.check_out_ts or datetime.utcnow()

    amount = _calculate_amount(
        tariff=tariff,
        check_in=parking_session.check_in_ts,
        check_out=check_out_ts,
    )
    return amount, tariff
