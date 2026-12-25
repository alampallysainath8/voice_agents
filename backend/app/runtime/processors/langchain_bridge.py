"""Pipecat FrameProcessor bridging conversation turns to the LangChain AVA agent."""

from __future__ import annotations

import asyncio
from typing import Any

from loguru import logger
from pipecat.frames.frames import (
    CancelFrame,
    Frame,
    InterruptionFrame,
    LLMContextFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
    TranscriptionFrame,
)
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from backend.app.agent.ava_agent import AVAAgent
from backend.app.runtime.frames.custom_frames import ToolActivityFrame


class LangChainAVABridge(FrameProcessor):
    """Receives user turn frames, runs AVAAgent streaming, and emits LLMTextFrames."""

    def __init__(self, session_id: str, agent: AVAAgent, **kwargs: Any) -> None:
        super().__init__(name="langchain_ava_bridge", **kwargs)
        self.session_id = session_id
        self.agent = agent
        self._active_task: asyncio.Task[None] | None = None

    def _extract_user_text(self, frame: Frame) -> str | None:
        if isinstance(frame, LLMContextFrame):
            messages = frame.context.get_messages()
            for msg in reversed(messages):
                if msg.get("role") == "user":
                    content = msg.get("content")
                    if isinstance(content, str) and content.strip():
                        return content.strip()
            return None

        if isinstance(frame, TranscriptionFrame) and frame.text and frame.text.strip():
            return frame.text.strip()

        return None

    async def _cancel_active_turn(self) -> None:
        if self._active_task and not self._active_task.done():
            self._active_task.cancel()
            try:
                await self._active_task
            except asyncio.CancelledError:
                pass
        self._active_task = None

    async def _run_agent_turn(self, user_text: str) -> None:
        async def _emit_tool(event: dict[str, Any]) -> None:
            await self.push_frame(
                ToolActivityFrame(
                    session_id=self.session_id,
                    tool_name=event["tool_name"],
                    arguments=event.get("arguments", {}),
                    success=event.get("success", True),
                    latency_ms=event.get("latency_ms", 0.0),
                ),
                FrameDirection.DOWNSTREAM,
            )

        await self.push_frame(LLMFullResponseStartFrame(), FrameDirection.DOWNSTREAM)
        try:
            async for chunk in self.agent.stream_turn(
                session_id=self.session_id,
                user_text=user_text,
                on_tool_event=_emit_tool,
            ):
                if chunk:
                    await self.push_frame(LLMTextFrame(text=chunk), FrameDirection.DOWNSTREAM)
        except asyncio.CancelledError:
            logger.bind(session_id=self.session_id).info("AVA turn cancelled due to interruption.")
            raise
        except Exception as exc:
            logger.bind(session_id=self.session_id).error(f"AVA turn failed: {exc}")
            await self.push_frame(
                LLMTextFrame(
                    text="Sorry, I ran into a temporary issue checking that. Please try again."
                ),
                FrameDirection.DOWNSTREAM,
            )
        finally:
            await self.push_frame(LLMFullResponseEndFrame(), FrameDirection.DOWNSTREAM)

    async def process_frame(self, frame: Frame, direction: FrameDirection) -> None:
        await super().process_frame(frame, direction)

        if isinstance(frame, (InterruptionFrame, CancelFrame)):
            await self._cancel_active_turn()
            await self.push_frame(frame, direction)
            return

        user_text = self._extract_user_text(frame)
        if user_text is not None:
            await self._cancel_active_turn()
            self._active_task = asyncio.create_task(self._run_agent_turn(user_text))
            return

        await self.push_frame(frame, direction)

