"""FastAPI application entry point."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from .config import get_settings
from .database import engine
from .routers import anpr, cameras, health, payments, reports, sessions, tariffs


def create_app() -> FastAPI:
    """Initialize FastAPI application."""

    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        openapi_url=f"{settings.api_prefix}/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=settings.api_prefix)
    app.include_router(cameras.router, prefix=settings.api_prefix)
    app.include_router(tariffs.router, prefix=settings.api_prefix)
    app.include_router(sessions.router, prefix=settings.api_prefix)
    app.include_router(payments.router, prefix=settings.api_prefix)
    app.include_router(reports.router, prefix=settings.api_prefix)
    app.include_router(anpr.router, prefix=settings.api_prefix)

    @app.on_event("startup")
    async def on_startup() -> None:  # pragma: no cover - executed at runtime
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)

    return app


app = create_app()
