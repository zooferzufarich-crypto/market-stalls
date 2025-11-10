"""Health check endpoints."""

from fastapi import APIRouter

from ..config import get_settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", summary="Basic health probe")
async def health_root() -> dict[str, str]:
    """Return health status."""

    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.environment,
    }
