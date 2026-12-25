"""FastAPI application entry point for NovaMart Voice AI Platform."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from backend.app.api.routes import agents, dashboard, health, sessions
from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging
from backend.app.db.seed import seed_database
from backend.app.db.session import close_db, get_db_context, init_db


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(
        level=settings.log_level or settings.observability.log_level,
        json_logs=settings.observability.json_logs,
    )
    logger.info(f"Starting {settings.app.name} v{settings.app.version}")
    await init_db()
    if settings.database.seed_on_startup:
        async with get_db_context() as db:
            await seed_database(db)
    yield
    await close_db()
    logger.info("NovaMart Voice AI backend shut down cleanly.")


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="NovaMart Voice AI Platform (AVA)",
        version=settings.app.version,
        description=(
            "Real-time Voice AI customer service & order management backend built with "
            "Pipecat, LangChain, Cartesia Ink STT, AssemblyAI TTS, OpenAI, and SQLite."
        ),
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.resolved_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router)
    application.include_router(agents.router)
    application.include_router(sessions.router)
    application.include_router(dashboard.router)

    @application.get("/", tags=["Root"])
    async def root() -> dict[str, str]:
        return {
            "service": settings.app.name,
            "agent": settings.app.agent_name,
            "docs": "/docs",
            "health": "/api/health",
        }

    return application


app = create_app()

