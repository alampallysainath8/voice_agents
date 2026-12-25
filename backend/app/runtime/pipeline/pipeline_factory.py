"""Pipeline factory wiring Cartesia Ink STT, AssemblyAI TTS, LangChain AVA, and SmallWebRTC."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pipecat.pipeline.worker import PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.services.assemblyai.tts import AssemblyAITTSService
from pipecat.services.cartesia.stt import CartesiaSTTService
from pipecat.transports.smallwebrtc.connection import SmallWebRTCConnection
from pipecat.workers.runner import WorkerRunner

from backend.app.agent.ava_agent import AVAAgent
from backend.app.agent.prompts import AVA_SYSTEM_PROMPT
from backend.app.core.config import Settings, get_settings
from backend.app.core.exceptions import ProviderConfigError
from backend.app.db.session import get_db_context
from backend.app.runtime.observers.telemetry_observer import TelemetryObserver
from backend.app.runtime.pipeline.pipeline_builder import build_voice_pipeline
from backend.app.runtime.processors.event_processor import EventProcessor
from backend.app.runtime.processors.langchain_bridge import LangChainAVABridge
from backend.app.runtime.processors.transcript_processor import TranscriptProcessor
from backend.app.runtime.processors.turn_detection import build_user_aggregator_params
from backend.app.runtime.transports.webrtc_transport import create_webrtc_transport
from backend.app.services.support_service import SupportService


@dataclass
class VoicePipelineBundle:
    session_id: str
    worker: PipelineWorker
    runner: WorkerRunner
    observer: TelemetryObserver
    transport: Any


async def _persist_transcript(session_id: str, role: str, content: str) -> None:
    async with get_db_context() as db:
        await SupportService(db).log_transcript(session_id=session_id, role=role, content=content)


def create_stt_service(settings: Settings) -> CartesiaSTTService:
    if not settings.provider_status()["cartesia_stt"]:
        raise ProviderConfigError("CARTESIA_API_KEY is not configured in .env.")
    return CartesiaSTTService(
        api_key=settings.cartesia_api_key,
        sample_rate=settings.voice.transport.audio_in_sample_rate,
        settings=CartesiaSTTService.Settings(
            model=settings.voice.stt.model,
            language=settings.voice.stt.language,
            min_volume=settings.voice.stt.min_volume,
            max_silence_duration_secs=settings.voice.stt.max_silence_duration_secs,
        ),
    )


def create_tts_service(settings: Settings) -> AssemblyAITTSService:
    if not settings.provider_status()["assemblyai_tts"]:
        raise ProviderConfigError("ASSEMBLYAI_API_KEY is not configured in .env.")
    return AssemblyAITTSService(
        api_key=settings.assemblyai_api_key,
        sample_rate=settings.voice.transport.audio_out_sample_rate,
        settings=AssemblyAITTSService.Settings(
            model=settings.voice.tts.model,
            voice=settings.voice.tts.voice,
        ),
    )


def create_voice_pipeline_bundle(
    *,
    session_id: str,
    connection: SmallWebRTCConnection,
    settings: Settings | None = None,
    agent: AVAAgent | None = None,
    on_event: Any = None,
) -> VoicePipelineBundle:
    """Create a complete Pipecat PipelineWorker + WorkerRunner for one WebRTC call."""
    cfg = settings or get_settings()
    ava = agent or AVAAgent(settings=cfg)

    transport = create_webrtc_transport(connection, cfg.voice.transport)
    stt = create_stt_service(cfg)
    tts = create_tts_service(cfg)

    context = LLMContext(messages=[{"role": "system", "content": AVA_SYSTEM_PROMPT}])
    user_params = build_user_aggregator_params(cfg.voice.vad, cfg.voice.turn_detection)
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context, user_params=user_params
    )

    on_transcript = _persist_transcript if cfg.observability.capture_transcripts else None
    user_transcript = TranscriptProcessor(
        session_id=session_id, role="user", on_transcript=on_transcript
    )
    assistant_transcript = TranscriptProcessor(
        session_id=session_id, role="assistant", on_transcript=on_transcript
    )
    event_processor = EventProcessor(session_id=session_id, on_event=on_event)
    agent_bridge = LangChainAVABridge(session_id=session_id, agent=ava)

    pipeline = build_voice_pipeline(
        transport_input=transport.input(),
        stt=stt,
        user_transcript=user_transcript,
        event_processor=event_processor,
        user_aggregator=user_aggregator,
        agent_bridge=agent_bridge,
        tts=tts,
        assistant_transcript=assistant_transcript,
        transport_output=transport.output(),
        assistant_aggregator=assistant_aggregator,
    )

    observer = TelemetryObserver(session_id=session_id)
    worker = PipelineWorker(pipeline, observers=[observer])
    runner = WorkerRunner(handle_sigint=False)

    return VoicePipelineBundle(
        session_id=session_id,
        worker=worker,
        runner=runner,
        observer=observer,
        transport=transport,
    )

