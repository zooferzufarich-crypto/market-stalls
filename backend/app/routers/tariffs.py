"""Tariff management API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..database import get_session
from ..models import Tariff
from ..schemas.tariff import TariffCreate, TariffRead, TariffUpdate

router = APIRouter(prefix="/tariffs", tags=["Tariffs"])


@router.post("", response_model=TariffRead, status_code=status.HTTP_201_CREATED)
async def create_tariff(
    payload: TariffCreate,
    session: AsyncSession = Depends(get_session),
) -> Tariff:
    """Create new tariff rule."""

    tariff = Tariff.model_validate(payload)
    session.add(tariff)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await session.refresh(tariff)
    return tariff


@router.get("", response_model=list[TariffRead])
async def list_tariffs(session: AsyncSession = Depends(get_session)) -> list[Tariff]:
    """Return all tariffs."""

    result = await session.execute(select(Tariff))
    return list(result.scalars().all())


@router.get("/{tariff_id}", response_model=TariffRead)
async def get_tariff(
    tariff_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> Tariff:
    """Fetch tariff by id."""

    tariff = await session.get(Tariff, tariff_id)
    if not tariff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tariff not found")
    return tariff


@router.patch("/{tariff_id}", response_model=TariffRead)
async def update_tariff(
    tariff_id: UUID,
    payload: TariffUpdate,
    session: AsyncSession = Depends(get_session),
) -> Tariff:
    """Update tariff fields."""

    tariff = await session.get(Tariff, tariff_id)
    if not tariff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tariff not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(tariff, key, value)

    session.add(tariff)
    await session.commit()
    await session.refresh(tariff)
    return tariff


@router.delete("/{tariff_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tariff(
    tariff_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete tariff."""

    tariff = await session.get(Tariff, tariff_id)
    if not tariff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tariff not found")

    await session.delete(tariff)
    await session.commit()
