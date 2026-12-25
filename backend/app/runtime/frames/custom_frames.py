"""Custom Pipecat domain frames for NovaMart UI telemetry and events."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pipecat.frames.frames import DataFrame


@dataclass
class ToolActivityFrame(DataFrame):
    """Emitted whenever AVA executes a business tool."""

    session_id: str
    tool_name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    success: bool = True
    latency_ms: float = 0.0


@dataclass
class SessionStateFrame(DataFrame):
    """Emitted on voice session state transitions (listening, thinking, speaking)."""

    session_id: str
    state: str
    detail: str = ""

