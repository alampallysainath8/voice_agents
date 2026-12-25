"""Silero VAD factory configured from config.yaml."""

from __future__ import annotations

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams

from backend.app.core.config import VADConfig


def build_vad_analyzer(config: VADConfig) -> SileroVADAnalyzer:
    """Create a configured Silero VAD analyzer."""
    params = VADParams(
        start_secs=config.start_secs,
        stop_secs=config.stop_secs,
        min_volume=config.min_volume,
    )
    return SileroVADAnalyzer(params=params)

