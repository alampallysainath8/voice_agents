"""Agent metadata and Swagger-testable text chat endpoints for AVA."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from openai import AuthenticationError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.agent.ava_agent import AVAAgent
from backend.app.api.routes.sessions import speak_in_session
from backend.app.core.exceptions import ProviderConfigError
from backend.app.db.models import VoiceSession
from backend.app.db.session import get_db
from backend.app.schemas.common import ChatMessageIn, ChatMessageOut
from backend.app.services.support_service import SupportService

router = APIRouter(prefix="/api/agents", tags=["Agents"])


@router.get("/ava")
async def get_ava_profile() -> dict:
    """Inspect AVA's configuration, model, and available business tools."""
    return AVAAgent().describe()


@router.post("/ava/chat", response_model=ChatMessageOut)
async def chat_with_ava(
    payload: ChatMessageIn,
    session_id: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> ChatMessageOut:
    """Send a text turn to AVA (useful for quick Swagger UI testing)."""
    sid = session_id or f"chat-{uuid.uuid4().hex[:8]}"
    existing = await db.get(VoiceSession, sid)
    if existing is None:
        db.add(VoiceSession(session_id=sid, customer_id=payload.customer_id, status="active"))
        await db.commit()

    support = SupportService(db)
    await support.log_transcript(sid, "user", payload.message)

    agent = AVAAgent()
    try:
        reply, tool_calls = await agent.run_turn(session_id=sid, user_text=payload.message)
    except ProviderConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "OpenAI rejected OPENAI_API_KEY (401). "
                "Check your key in novamart-voice-ai/.env and restart the backend."
            ),
        ) from exc

    await support.log_transcript(sid, "assistant", reply)
    await speak_in_session(sid, reply)
    return ChatMessageOut(session_id=sid, reply=reply, tool_calls=tool_calls)

