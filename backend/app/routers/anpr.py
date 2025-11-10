"""ANPR processing API endpoints."""

from fastapi import APIRouter, status

from ..schemas.anpr import ANPRResult, FrameIngest
from ..services.anpr import run_inference

router = APIRouter(prefix="/anpr", tags=["ANPR"])


@router.post("/frames", response_model=ANPRResult, status_code=status.HTTP_202_ACCEPTED)
async def process_frame(payload: FrameIngest) -> ANPRResult:
    """Process uploaded frame and return recognized plate."""

    return await run_inference(payload.image_bytes)
