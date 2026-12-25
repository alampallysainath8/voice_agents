"""Application configuration loaded from config/config.yaml and .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


class AppConfig(BaseModel):
    name: str = "novamart-voice-ai"
    agent_name: str = "AVA"
    retailer: str = "NovaMart"
    version: str = "0.1.0"
    environment: str = "development"
    host: str = "127.0.0.1"
    port: int = 8000
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )


class DatabaseConfig(BaseModel):
    url: str = "sqlite+aiosqlite:///./data/novamart.db"
    echo: bool = False
    seed_on_startup: bool = True


class STTConfig(BaseModel):
    provider: str = "cartesia"
    service: str = "CartesiaSTTService"
    model: str = "ink-whisper"
    language: str = "en"
    min_volume: float = 0.6
    max_silence_duration_secs: float = 0.5


class TTSConfig(BaseModel):
    provider: str = "assemblyai"
    service: str = "AssemblyAITTSService"
    model: str = "assemblyai-tts-1-1"
    voice: str = "aai-jane"


class VADConfig(BaseModel):
    engine: str = "silero"
    start_secs: float = 0.2
    stop_secs: float = 0.2
    min_volume: float = 0.6


class TurnDetectionConfig(BaseModel):
    analyzer: str = "local_smart_turn_v3"
    smart_turn_stop_secs: float = 1.0
    min_words_to_start: int = 1
    allow_interruptions: bool = True
    mute_until_first_bot_complete: bool = False
    mute_during_function_call: bool = True


class TransportConfig(BaseModel):
    type: str = "small_webrtc"
    audio_in_sample_rate: int = 16000
    audio_out_sample_rate: int = 24000


class VoiceConfig(BaseModel):
    stt: STTConfig = Field(default_factory=STTConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    vad: VADConfig = Field(default_factory=VADConfig)
    turn_detection: TurnDetectionConfig = Field(default_factory=TurnDetectionConfig)
    transport: TransportConfig = Field(default_factory=TransportConfig)


class LLMConfig(BaseModel):
    provider: str = "openai"
    integration: str = "langchain"
    model: str = "gpt-4o-mini"
    temperature: float = 0.3
    streaming: bool = True
    max_tokens: int = 512


class AgentConfig(BaseModel):
    persona: str = "You are AVA, NovaMart's customer service executive."
    max_tool_iterations: int = 6
    memory_window_messages: int = 20


class ObservabilityConfig(BaseModel):
    log_level: str = "INFO"
    json_logs: bool = False
    capture_transcripts: bool = True
    capture_frame_metrics: bool = True
    capture_tool_calls: bool = True


class Settings(BaseSettings):
    """Combined YAML + environment settings."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Env overrides
    app_env: str = "development"
    app_name: str = "novamart-voice-ai"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    database_url: str | None = None

    # Provider API keys (never logged)
    cartesia_api_key: str = ""
    cartesia_stt_model: str | None = None
    cartesia_stt_language: str | None = None

    assemblyai_api_key: str = ""
    assemblyai_tts_model: str | None = None
    assemblyai_tts_voice: str | None = None

    openai_api_key: str = ""
    openai_model: str | None = None
    openai_temperature: float | None = None

    # Structured YAML sections
    app: AppConfig = Field(default_factory=AppConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    observability: ObservabilityConfig = Field(default_factory=ObservabilityConfig)

    @property
    def resolved_database_url(self) -> str:
        url = self.database_url or self.database.url
        if url.startswith("sqlite+aiosqlite:///./"):
            rel = url.removeprefix("sqlite+aiosqlite:///./")
            target = (PROJECT_ROOT / rel).resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite+aiosqlite:///{target.as_posix()}"
        return url

    @property
    def resolved_cors_origins(self) -> list[str]:
        if self.cors_origins:
            return [o.strip() for o in self.cors_origins.split(",") if o.strip()]
        return self.app.cors_origins

    def provider_status(self) -> dict[str, bool]:
        """Return whether each provider API key is configured (booleans only)."""
        return {
            "cartesia_stt": bool(self.cartesia_api_key and "your_" not in self.cartesia_api_key),
            "assemblyai_tts": bool(
                self.assemblyai_api_key and "your_" not in self.assemblyai_api_key
            ),
            "openai_llm": bool(self.openai_api_key and "your_" not in self.openai_api_key),
        }


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache application settings."""
    yaml_data = _load_yaml(CONFIG_PATH)
    settings = Settings(**yaml_data)

    # Apply explicit env overrides to nested config sections
    if settings.cartesia_stt_model:
        settings.voice.stt.model = settings.cartesia_stt_model
    if settings.cartesia_stt_language:
        settings.voice.stt.language = settings.cartesia_stt_language
    if settings.assemblyai_tts_model:
        settings.voice.tts.model = settings.assemblyai_tts_model
    if settings.assemblyai_tts_voice:
        settings.voice.tts.voice = settings.assemblyai_tts_voice
    if settings.openai_model:
        settings.llm.model = settings.openai_model
    if settings.openai_temperature is not None:
        settings.llm.temperature = settings.openai_temperature

    return settings

