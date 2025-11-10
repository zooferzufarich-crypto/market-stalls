"""Stub ANPR service for prototypes."""

from __future__ import annotations

import random
import string

from ..schemas.anpr import ANPRResult


async def run_inference(image_bytes: bytes) -> ANPRResult:
    """Placeholder inference returning synthetic plate."""

    # TODO: replace with real model inference pipeline
    random_plate = "".join(random.choices(string.ascii_uppercase + string.digits, k=7))
    return ANPRResult(
        plate_number=random_plate,
        country_code="UZB",
        confidence=0.42,
        processing_time_ms=12.5,
    )
