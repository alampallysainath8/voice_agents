"""Voice session management and SmallWebRTC signaling endpoints."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from loguru import logger
from pipecat.frames.frames import EndFrame, TTSSpeakFrame
from pipecat.transports.smallwebrtc.connection import SmallWebRTCConnection
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.core.exceptions import ProviderConfigError
from backend.app.db.models import VoiceSession
from backend.app.db.session import get_db, get_db_context
from backend.app.runtime.pipeline.pipeline_factory import (
    VoicePipelineBundle,
    create_voice_pipeline_bundle,
)
from backend.app.schemas.common import (
    CreateSessionIn,
    VoiceSessionDetailOut,
    VoiceSessionOut,
)

router = APIRouter(prefix="/api", tags=["Sessions & WebRTC"])

# Track active WebRTC pipelines in memory for clean teardown
_active_bundles: dict[str, VoicePipelineBundle] = {}
_background_tasks: set[asyncio.Task[Any]] = set()


async def speak_in_session(session_id: str, text: str) -> bool:
    """Queue a TTSSpeakFrame on an active WebRTC voice session, if present."""
    bundle = _active_bundles.get(session_id)
    if bundle is None or not text.strip():
        return False
    await bundle.worker.queue_frame(TTSSpeakFrame(text=text.strip()))
    return True


class WebRTCOfferIn(BaseModel):
    sdp: str
    type: str
    session_id: str | None = None
    customer_id: str | None = None


@router.post("/sessions", response_model=VoiceSessionOut, status_code=201)
async def create_session(
    payload: CreateSessionIn,
    db: AsyncSession = Depends(get_db),
) -> VoiceSession:
    """Create a new voice or chat session record."""
    session_id = f"sess-{uuid.uuid4().hex[:10]}"
    record = VoiceSession(
        session_id=session_id,
        customer_id=payload.customer_id,
        status="active",
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


@router.get("/sessions", response_model=list[VoiceSessionOut])
async def list_sessions(
    limit: int = 25,
    db: AsyncSession = Depends(get_db),
) -> list[VoiceSession]:
    """List recent voice/chat sessions."""
    stmt = select(VoiceSession).order_by(VoiceSession.started_at.desc()).limit(limit)
    result = await db.scalars(stmt)
    return list(result.all())


@router.get("/sessions/{session_id}", response_model=VoiceSessionDetailOut)
async def get_session_detail(
    session_id: str,
    db: AsyncSession = Depends(get_db),
) -> VoiceSession:
    """Retrieve a session along with its transcripts and tool audit logs."""
    stmt = (
        select(VoiceSession)
        .where(VoiceSession.session_id == session_id)
        .options(
            selectinload(VoiceSession.transcripts),
            selectinload(VoiceSession.tool_logs),
        )
    )
    record = await db.scalar(stmt)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    return record


@router.post("/sessions/{session_id}/end", response_model=VoiceSessionOut)
async def end_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
) -> VoiceSession:
    """Gracefully terminate an active session and snapshot observer metrics."""
    record = await db.get(VoiceSession, session_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")

    bundle = _active_bundles.pop(session_id, None)
    if bundle is not None:
        await bundle.worker.queue_frame(EndFrame())
        record.metrics_json = bundle.observer.snapshot()

    record.status = "ended"
    record.ended_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(record)
    return record


async def _run_bundle(bundle: VoicePipelineBundle) -> None:
    session_id = bundle.session_id

    @bundle.transport.event_handler("on_client_connected")
    async def _on_client_connected(_transport: Any, _client: Any) -> None:
        logger.bind(session_id=session_id).info("WebRTC client connected — sending AVA greeting.")
        await bundle.worker.queue_frame(
            TTSSpeakFrame(text="Hello! I'm AVA from NovaMart. How can I help you today?")
        )

    @bundle.transport.event_handler("on_client_disconnected")
    async def _on_client_disconnected(_transport: Any, _client: Any) -> None:
        logger.bind(session_id=session_id).info("WebRTC client disconnected — stopping pipeline.")
        await bundle.worker.queue_frame(EndFrame())

    try:
        await bundle.runner.add_workers(bundle.worker)
        await bundle.runner.run()
    except Exception as exc:
        logger.bind(session_id=session_id).error(f"Pipeline exited with error: {exc}")
    finally:
        _active_bundles.pop(session_id, None)
        async with get_db_context() as db:
            record = await db.get(VoiceSession, session_id)
            if record is not None and record.status == "active":
                record.status = "ended"
                record.ended_at = datetime.now(UTC)
                record.metrics_json = bundle.observer.snapshot()
                await db.commit()


@router.post("/offer")
async def webrtc_offer(
    offer: WebRTCOfferIn,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Handle SmallWebRTC SDP offer from browser and start a Pipecat voice pipeline."""
    session_id = offer.session_id or f"rtc-{uuid.uuid4().hex[:10]}"
    existing = await db.get(VoiceSession, session_id)
    if existing is None:
        db.add(VoiceSession(session_id=session_id, customer_id=offer.customer_id, status="active"))
        await db.commit()

    connection = SmallWebRTCConnection()
    try:
        await connection.initialize(sdp=offer.sdp, type=offer.type)
        bundle = create_voice_pipeline_bundle(
            session_id=session_id,
            connection=connection,
        )
    except ProviderConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.bind(session_id=session_id).error(f"Failed to initialize WebRTC session: {exc}")
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    _active_bundles[session_id] = bundle
    task = asyncio.create_task(_run_bundle(bundle))
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)

    answer = connection.get_answer()
    return {
        "session_id": session_id,
        "sdp": answer["sdp"],
        "type": answer["type"],
    }
