"""Transcript capture FrameProcessor for user and assistant turns."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from loguru import logger
from pipecat.frames.frames import (
    Frame,
    LLMFullResponseEndFrame,
    LLMTextFrame,
    TranscriptionFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor


class TranscriptProcessor(FrameProcessor):
    """Captures finalized user/assistant utterances and passes frames unchanged."""

    def __init__(
        self,
        session_id: str,
        role: str,
        on_transcript: Callable[[str, str, str], Any] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(name=f"transcript_{role}", **kwargs)
        self.session_id = session_id
        self.role = role
        self._on_transcript = on_transcript
        self._buffer: list[str] = []

    async def _emit(self, text: str) -> None:
        clean = text.strip()
        if not clean:
            return
        logger.bind(session_id=self.session_id).info(f"[{self.role}] {clean}")
        if self._on_transcript is not None:
            maybe_coro = self._on_transcript(self.session_id, self.role, clean)
            if hasattr(maybe_coro, "__await__"):
                await maybe_coro

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)

        if self.role == "user" and isinstance(frame, TranscriptionFrame):
            if frame.text and frame.text.strip():
                await self._emit(frame.text)
        elif self.role == "assistant":
            if isinstance(frame, LLMTextFrame) and frame.text:
                self._buffer.append(frame.text)
            elif isinstance(frame, LLMFullResponseEndFrame) and self._buffer:
                full = "".join(self._buffer)
                self._buffer.clear()
                await self._emit(full)

        await self.push_frame(frame, direction)

