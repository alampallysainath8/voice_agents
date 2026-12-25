"""Composable Pipecat Pipeline builder."""

from __future__ import annotations

from typing import Any

from pipecat.pipeline.pipeline import Pipeline


def build_voice_pipeline(
    *,
    transport_input: Any,
    stt: Any,
    user_transcript: Any,
    event_processor: Any,
    user_aggregator: Any,
    agent_bridge: Any,
    tts: Any,
    assistant_transcript: Any,
    transport_output: Any,
    assistant_aggregator: Any,
) -> Pipeline:
    """Assemble the full-duplex NovaMart voice pipeline in deterministic stage order."""
    stages = [
        transport_input,
        stt,
        user_transcript,
        event_processor,
        user_aggregator,
        agent_bridge,
        tts,
        assistant_transcript,
        transport_output,
        assistant_aggregator,
    ]
    return Pipeline(stages)

