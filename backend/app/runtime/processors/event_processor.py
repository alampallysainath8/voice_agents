"""Event FrameProcessor emitting high-level session state transitions."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    Frame,
    InterruptionFrame,
    TranscriptionFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from backend.app.runtime.frames.custom_frames import SessionStateFrame, ToolActivityFrame


class EventProcessor(FrameProcessor):
    """Translates low-level Pipecat frames into high-level UI/session events."""

    def __init__(
        self,
        session_id: str,
        on_event: Callable[[dict[str, Any]], Any] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(name="event_processor", **kwargs)
        self.session_id = session_id
        self._on_event = on_event

    async def _publish(self, event_type: str, payload: dict[str, Any]) -> None:
        if self._on_event is None:
            return
        event = {"session_id": self.session_id, "type": event_type, "payload": payload}
        maybe_coro = self._on_event(event)
        if hasattr(maybe_coro, "__await__"):
            await maybe_coro

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)

        state: str | None = None
        if isinstance(frame, UserStartedSpeakingFrame):
            state = "listening"
        elif isinstance(frame, UserStoppedSpeakingFrame):
            state = "thinking"
        elif isinstance(frame, BotStartedSpeakingFrame):
            state = "speaking"
        elif isinstance(frame, BotStoppedSpeakingFrame):
            state = "idle"
        elif isinstance(frame, InterruptionFrame):
            await self._publish("interruption", {})
        elif isinstance(frame, TranscriptionFrame) and frame.text:
            await self._publish("user_transcript", {"text": frame.text})
        elif isinstance(frame, ToolActivityFrame):
            await self._publish(
                "tool_call",
                {
                    "tool_name": frame.tool_name,
                    "arguments": frame.arguments,
                    "success": frame.success,
                    "latency_ms": frame.latency_ms,
                },
            )

        if state is not None:
            await self._publish("state", {"state": state})
            await self.push_frame(
                SessionStateFrame(session_id=self.session_id, state=state),
                direction,
            )

        await self.push_frame(frame, direction)

