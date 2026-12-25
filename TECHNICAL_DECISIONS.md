# Technical Decisions (ADR) — NovaMart Voice AI Platform

## ADR-001: Pipecat as Real-Time Voice Runtime
- **Decision:** Use Pipecat (`Frame`, `FrameProcessor`, `Pipeline`, `PipelineWorker`, `WorkerRunner`) for the entire audio/turn runtime.
- **Rationale:** Matches the reference Session 2 architecture; provides built-in system/data/control frame priority, barge-in interruption propagation, VAD/Smart Turn hooks, and pluggable STT/LLM/TTS services.
- **Consequences:** Custom logic must stay non-blocking (`async`) inside `FrameProcessor.process_frame` so audio streaming is never stalled.

## ADR-002: Cartesia Ink for STT & AssemblyAI for TTS
- **Decision:** Use `CartesiaSTTService` (model `ink-whisper`, or `CartesiaTurnsSTTService` if eager turn-end is enabled) for STT and `AssemblyAITTSService` (model `assemblyai-tts-1-1`) for TTS.
- **Rationale:** Explicitly mandated by the fixed stack; both services exist in current Pipecat releases via `pipecat-ai[cartesia,assemblyai]` and communicate over persistent low-latency WebSockets.
- **Note vs. Reference Notebooks:** Session 2 notebook `3_services_listen_think_speak.ipynb` demonstrates the inverse pairing (`AssemblyAISTTService` + `CartesiaTTSService`). Because Pipecat isolates STT/TTS behind standard frame interfaces, NovaMart cleanly pairs Cartesia Ink STT + AssemblyAI TTS without changing pipeline structure.
- **Compatibility Watchpoint:** Verify installed `pipecat-ai` version includes `pipecat.services.cartesia.stt.CartesiaSTTService` and `pipecat.services.assemblyai.tts.AssemblyAITTSService` during Milestone 4 `uv sync`.

## ADR-003: Single LangChain Agent (`ChatOpenAI`) with Business Tools
- **Decision:** Use a single LangChain agent backed by `ChatOpenAI` with streaming enabled and structured business tools calling SQLite-backed services.
- **Rationale:** Keeps latency lower and reasoning simpler than multi-agent handoffs for a focused retail customer service domain. One well-prompted executive agent (AVA) handles catalog, orders, tracking, policy, and tickets cohesively.
- **Consequences:** A thin Pipecat `FrameProcessor` bridge translates between `LLMContext` / user turn frames and LangChain streaming tokens + tool events, emitting `LLMTextFrame` chunks as soon as they arrive to preserve low TTS TTFB.

## ADR-004: SmallWebRTC Transport (No Telephony in Phase 1)
- **Decision:** Use Pipecat's `SmallWebRTC` transport for browser-to-backend audio and signaling.
- **Rationale:** Zero external telephony dependencies (no Twilio, ngrok, or phone numbers) required for local technical demos while maintaining real WebRTC latency and interruption behavior.
- **Future Path:** Telephony transports (Twilio/Daily/LiveKit) can be added as additional transport factories under `backend/app/runtime/transports/`.

## ADR-005: SQLite + Async SQLAlchemy for Initial Persistence
- **Decision:** Use SQLite (`aiosqlite`) with SQLAlchemy 2.0 async ORM; defer PostgreSQL and Redis.
- **Rationale:** Zero-setup local execution and fast deterministic seeding/testing while keeping ORM models, repositories, and transaction boundaries ready for PostgreSQL swap.

## ADR-006: `uv` + Python 3.12
- **Decision:** Standardize Python environment and dependency management on `uv` targeting Python 3.12 (`>=3.12,<3.13`).
- **Rationale:** Matches fixed stack and ensures reproducible, fast resolution across developer machines even if a newer system Python (e.g., 3.14) is installed globally.

## ADR-007: Silero VAD + Local Smart Turn v3
- **Decision:** Combine `SileroVADAnalyzer` with `LocalSmartTurnAnalyzerV3` and `UserTurnStrategies`.
- **Rationale:** Directly applies Session 2 notebook `5_turn_taking_and_interruptions.ipynb`. VAD detects raw speech energy quickly, while Smart Turn prevents premature cutoffs on natural pauses.

