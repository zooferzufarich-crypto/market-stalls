"""Camera management API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ..database import get_session
from ..models import Camera
from ..schemas.camera import CameraCreate, CameraRead, CameraUpdate

router = APIRouter(prefix="/cameras", tags=["Cameras"])


@router.post("", response_model=CameraRead, status_code=status.HTTP_201_CREATED)
async def register_camera(
    payload: CameraCreate,
    session: AsyncSession = Depends(get_session),
) -> Camera:
    """Register new camera."""

    camera = Camera.model_validate(payload, update={"last_heartbeat": None})
    session.add(camera)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await session.refresh(camera)
    return camera


@router.get("", response_model=list[CameraRead])
async def list_cameras(session: AsyncSession = Depends(get_session)) -> list[Camera]:
    """Return all cameras."""

    result = await session.execute(select(Camera))
    return list(result.scalars().all())


@router.get("/{camera_id}", response_model=CameraRead)
async def get_camera(
    camera_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> Camera:
    """Return camera details."""

    camera = await session.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camera not found")
    return camera


@router.patch("/{camera_id}", response_model=CameraRead)
async def update_camera(
    camera_id: UUID,
    payload: CameraUpdate,
    session: AsyncSession = Depends(get_session),
) -> Camera:
    """Update camera attributes."""

    camera = await session.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camera not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(camera, field, value)

    session.add(camera)
    await session.commit()
    await session.refresh(camera)
    return camera


@router.delete("/{camera_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_camera(
    camera_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete camera."""

    camera = await session.get(Camera, camera_id)
    if not camera:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Camera not found")

    await session.delete(camera)
    await session.commit()
