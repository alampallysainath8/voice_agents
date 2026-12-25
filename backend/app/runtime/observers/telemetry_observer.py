"""Lightweight Pipecat observer collecting session frame and interruption metrics."""

from __future__ import annotations

import time
from collections import Counter
from typing import Any

from pipecat.frames.frames import InterruptionFrame, LLMTextFrame, TranscriptionFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed


class TelemetryObserver(BaseObserver):
    """Tracks pushed frame counts, user/assistant turns, and barge-in interruptions."""

    def __init__(self, session_id: str) -> None:
        super().__init__()
        self.session_id = session_id
        self.started_at = time.time()
        self.frame_counts: Counter[str] = Counter()
        self.interruptions = 0
        self.user_transcriptions = 0
        self.llm_chunks = 0

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame
        self.frame_counts[type(frame).__name__] += 1
        if isinstance(frame, InterruptionFrame):
            self.interruptions += 1
        elif isinstance(frame, TranscriptionFrame):
            self.user_transcriptions += 1
        elif isinstance(frame, LLMTextFrame):
            self.llm_chunks += 1

    def snapshot(self) -> dict[str, Any]:
        return {
            "duration_secs": round(time.time() - self.started_at, 2),
            "interruptions": self.interruptions,
            "user_transcriptions": self.user_transcriptions,
            "llm_chunks": self.llm_chunks,
            "total_frames": sum(self.frame_counts.values()),
            "top_frames": dict(self.frame_counts.most_common(10)),
        }

