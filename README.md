# NovaMart Voice AI Platform (AVA)

A modular, locally runnable real-time Voice AI customer service and order management platform for **NovaMart**, a fictional electronics retailer selling laptops, smartphones, tablets, headphones, smartwatches, and computer accessories.

**AVA** is the real-time voice agent executive—built on **Pipecat** for full-duplex streaming audio, **LangChain** + **OpenAI (`ChatOpenAI`)** for reasoning and tool calling, **Cartesia Ink** for streaming STT, **AssemblyAI (`AssemblyAITTSService`)** for streaming TTS, **SQLite/SQLAlchemy** for business persistence, **FastAPI** for backend APIs and WebRTC signaling, and **React + TypeScript + Vite + Tailwind CSS + Pipecat RTVI** for the frontend.

> **Status:** Milestone 1 complete (repository, frozen architecture, requirements, configuration, and modular skeleton).

## Key Capabilities

1. Greeting customers and introducing herself as AVA.
2. Understanding customer needs across NovaMart product categories.
3. Recommending electronics products based on budget and requirements.
4. Comparing product specifications side by side.
5. Checking real-time inventory in SQLite.
6. Providing accurate product pricing.
7. Taking new customer orders with inventory reservation.
8. Modifying orders before fulfilment.
9. Cancelling eligible orders and restoring stock.
10. Tracking delivery status and estimated arrival.
11. Answering return and warranty policy questions.
12. Creating customer support tickets.

## Documentation

| Document | Purpose |
| --- | --- |
| [REQUIREMENTS.md](./REQUIREMENTS.md) | Functional, non-functional, tool, frontend, and testing requirements |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System architecture, voice pipeline, database design, observability |
| [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) | Phased milestone roadmap from scaffold to runnable demo |
| [TECHNICAL_DECISIONS.md](./TECHNICAL_DECISIONS.md) | ADRs covering fixed stack choices, trade-offs, and prod migration |

## Fixed Technology Stack

- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy (async), SQLite (`aiosqlite`), Asyncio
- **Voice Runtime:** Pipecat (`Frame`, `FrameProcessor`, `Pipeline`, `PipelineWorker`, `WorkerRunner`), Silero VAD, Local Smart Turn v3, interruption handling, context aggregation, `SmallWebRTC`
- **Voice Providers:**
  - STT: **Cartesia Ink** (`CartesiaSTTService` / `CartesiaTurnsSTTService`)
  - TTS: **AssemblyAI** (`AssemblyAITTSService`)
  - LLM: **OpenAI** via **LangChain** (`ChatOpenAI`, streaming + tool calling)
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Pipecat RTVI client, WebRTC
- **Tooling:** `uv` for Python dependency management, Git/GitHub
- **Explicitly Out of Scope (this phase):** Twilio, ngrok, phone numbers/telephony, PostgreSQL, Redis

## Repository Layout

```text
novamart-voice-ai/
├── README.md
├── REQUIREMENTS.md
├── ARCHITECTURE.md
├── IMPLEMENTATION_PLAN.md
├── TECHNICAL_DECISIONS.md
├── .gitignore
├── .env.example
├── pyproject.toml
├── Makefile
├── config/
│   └── config.yaml
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/         # health, sessions, agents, dashboard
│   │   ├── core/               # config, logging, exceptions
│   │   ├── runtime/
│   │   │   ├── frames/         # custom_frames.py
│   │   │   ├── processors/     # vad, turn_detection, event, transcript
│   │   │   ├── pipeline/       # pipeline_factory, pipeline_builder
│   │   │   ├── transports/     # webrtc_transport.py
│   │   │   └── observers/      # metrics & frame observers
│   │   ├── agent/              # LangChain agent, prompts, memory, tools
│   │   ├── db/                 # SQLAlchemy models, session, repositories, seed
│   │   ├── schemas/            # Pydantic API & domain schemas
│   │   └── services/           # Business services (catalog, orders, tickets)
│   └── tests/                  # Unit and integration tests
└── frontend/                   # React + TypeScript + Vite + Tailwind + RTVI
```

## Quick Start (Local Development)

### Prerequisites
- Python **3.12** (installed automatically by `uv`)
- [uv](https://docs.astral.sh/uv/) 0.9+
- Node.js 20+ (for frontend once scaffolded)
- API keys for Cartesia, AssemblyAI, and OpenAI

### Setup
```bash
# 1. Copy environment template and configure keys
cp .env.example .env

# 2. Install Python 3.12 and sync dependencies
uv python install 3.12
uv sync --extra dev

# 3. Run backend (Milestone 2+)
uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# 4. Run frontend (Milestone 4+)
cd frontend && npm install && npm run dev
```

Or via `Makefile`:
```bash
make setup
make backend
make frontend
make test
```

## Reference Foundations

Architecture and Pipecat runtime patterns align with the course reference notebooks:
- **Session 1:** Voice fundamentals and pipeline vs. speech-to-speech architecture.
- **Session 2:**
  - `1_frames_and_processors.ipynb` — `SystemFrame` / `DataFrame` / `ControlFrame`, `FrameProcessor`, `FrameDirection`.
  - `2_pipelines_and_workers.ipynb` — `Pipeline`, `PipelineWorker`, `WorkerRunner`, `BaseObserver`, `InterruptionFrame`.
  - `3_services_listen_think_speak.ipynb` — `LLMContext`, `LLMContextAggregatorPair`, `SileroVADAnalyzer`, pluggable STT/LLM/TTS services.
  - `4_memory_tools_and_flows.ipynb` — Context management, tool calling, structured conversation flows.
  - `5_turn_taking_and_interruptions.ipynb` — `SileroVADAnalyzer`, `LocalSmartTurnAnalyzerV3`, `UserTurnStrategies`, mute strategies.
  - `6_transports_and_a_complete_agent.ipynb` — Real-time transport architecture (adapted to `SmallWebRTC` for browser voice).

