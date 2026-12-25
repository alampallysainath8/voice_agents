"""Turn detection and user-mute strategies using Local Smart Turn v3."""

from __future__ import annotations

from pipecat.audio.turn.smart_turn.base_smart_turn import SmartTurnParams
from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
from pipecat.processors.aggregators.llm_response_universal import LLMUserAggregatorParams
from pipecat.turns.user_mute import (
    FunctionCallUserMuteStrategy,
    MuteUntilFirstBotCompleteUserMuteStrategy,
)
from pipecat.turns.user_start import MinWordsUserTurnStartStrategy
from pipecat.turns.user_stop import TurnAnalyzerUserTurnStopStrategy
from pipecat.turns.user_turn_strategies import UserTurnStrategies

from backend.app.core.config import TurnDetectionConfig, VADConfig
from backend.app.runtime.processors.vad_processor import build_vad_analyzer


def build_user_aggregator_params(
    vad_config: VADConfig,
    turn_config: TurnDetectionConfig,
) -> LLMUserAggregatorParams:
    """Build LLMUserAggregatorParams with Silero VAD + Local Smart Turn v3."""
    vad = build_vad_analyzer(vad_config)
    start_strategies = [MinWordsUserTurnStartStrategy(min_words=turn_config.min_words_to_start)]
    smart_turn = LocalSmartTurnAnalyzerV3(
        params=SmartTurnParams(
            stop_secs=turn_config.smart_turn_stop_secs,
            pre_speech_ms=300,
        )
    )
    stop_strategies = [TurnAnalyzerUserTurnStopStrategy(turn_analyzer=smart_turn)]

    mute_strategies = []
    if turn_config.mute_until_first_bot_complete:
        mute_strategies.append(MuteUntilFirstBotCompleteUserMuteStrategy())
    if turn_config.mute_during_function_call:
        mute_strategies.append(FunctionCallUserMuteStrategy())

    return LLMUserAggregatorParams(
        vad_analyzer=vad,
        user_turn_strategies=UserTurnStrategies(start=start_strategies, stop=stop_strategies),
        user_mute_strategies=mute_strategies,
    )

