"""Mock-frame tests for NovaMart Pipecat FrameProcessors."""

from __future__ import annotations

import pytest
from pipecat.frames.frames import (
    EndFrame,
    LLMFullResponseEndFrame,
    LLMTextFrame,
    TranscriptionFrame,
    UserStartedSpeakingFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineWorker
from pipecat.workers.runner import WorkerRunner

from backend.app.runtime.frames.custom_frames import ToolActivityFrame
from backend.app.runtime.processors.event_processor import EventProcessor
from backend.app.runtime.processors.transcript_processor import TranscriptProcessor


@pytest.mark.asyncio
async def test_transcript_and_event_processors() -> None:
    captured: list[tuple[str, str, str]] = []
    events: list[dict] = []

    def on_tx(session_id: str, role: str, text: str) -> None:
        captured.append((session_id, role, text))

    user_tx = TranscriptProcessor("s-1", "user", on_transcript=on_tx)
    bot_tx = TranscriptProcessor("s-1", "assistant", on_transcript=on_tx)
    evt = EventProcessor("s-1", on_event=events.append)

    pipeline = Pipeline([user_tx, evt, bot_tx])
    worker = PipelineWorker(pipeline)
    runner = WorkerRunner(handle_sigint=False)
    await runner.add_workers(worker)

    await worker.queue_frames(
        [
            UserStartedSpeakingFrame(),
            TranscriptionFrame(text="Do you have laptops?", user_id="u1", timestamp="0"),
            ToolActivityFrame(session_id="s-1", tool_name="search_products", latency_ms=12.5),
            LLMTextFrame(text="Yes, we carry "),
            LLMTextFrame(text="NovaBook Pro 14."),
            LLMFullResponseEndFrame(),
            EndFrame(),
        ]
    )
    await runner.run()

    assert ("s-1", "user", "Do you have laptops?") in captured
    assert ("s-1", "assistant", "Yes, we carry NovaBook Pro 14.") in captured
    event_types = [e["type"] for e in events]
    assert "state" in event_types
    assert "user_transcript" in event_types
    assert "tool_call" in event_types

