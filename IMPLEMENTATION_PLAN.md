# Implementation Plan — NovaMart Voice AI Platform (AVA)

Focus: **build and verify the core voice agent first**, then expose APIs to test in Swagger/browser, and layer the full UI and polish on top.

## Milestone 1 — Repo & Architecture (Done)
- [x] Create modular repository layout (`novamart-voice-ai/`)
- [x] Freeze docs (`README.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `TECHNICAL_DECISIONS.md`)
- [x] Add `.gitignore`, `.env.example`, `config/config.yaml`, `pyproject.toml`, `Makefile`
- [x] Initialize Git repository

## Milestone 2 — Core Agent, DB, Tools & Pipecat Runtime (Next)
Get **AVA** working end-to-end as the core engine before building UI layers.
- Set up Python 3.12 environment via `uv` and verify dependencies (`pipecat-ai`, `langchain`, `sqlalchemy`, `aiosqlite`).
- Build minimal `core/config.py`, `core/logging.py`, and `db/` layer:
  - SQLite async models (products, customers, orders, order items, policies, tickets, sessions/transcripts/tool logs).
  - Seed script with realistic NovaMart electronics catalog, sample orders, and policies.
- Build core business tools (search/recommend, compare, inventory, price, create/modify/cancel/track order, policy Q&A, create ticket).
- Build single LangChain agent (`ChatOpenAI` streaming + tool calling + session memory).
- Build Pipecat voice pipeline:
  - `CartesiaSTTService` (Ink), `AssemblyAITTSService`, `LangChainAVABridge`
  - Silero VAD + `LocalSmartTurnAnalyzerV3` + interruption handling
  - `Pipeline`, `PipelineWorker`, `WorkerRunner`, basic transcript/event processors
- **Milestone check:** Run quick tests for DB + tools + agent + pipeline frames and see AVA respond correctly.

## Milestone 3 — FastAPI Setup & Swagger / Browser Testing
Expose the working core over HTTP and WebRTC so you can interact with it right away.
- Build `backend/app/main.py` (lifespan DB init & seed, CORS, structured logging).
- Add routes:
  - `GET /api/health`
  - `GET /api/agents/ava`
  - `POST /api/sessions`, `GET /api/sessions`, `GET /api/sessions/{id}`
  - `POST /api/offer` (`SmallWebRTC` signaling)
  - `GET /api/dashboard/*` (products, orders, tickets, summary)
- **Milestone check:** Test all business & session endpoints in Swagger UI (`/docs`) and verify a live WebRTC voice call in the browser.

## Milestone 4 — Frontend UI (React + Vite + Tailwind + RTVI)
- Scaffold `frontend/` with React, TypeScript, Vite, Tailwind CSS.
- Connect Pipecat RTVI client over WebRTC (connect/disconnect, mic mute/unmute).
- Show live agent state (`listening`, `thinking`, `speaking`), live transcript, and tool call activity.
- **Milestone check:** Complete a full voice conversation in the UI and watch orders/tickets update live.

## Milestone 5 — Polish, Observability & Demo Readiness
- Improve UI layout and add simple dashboard views (Catalog/Inventory, Orders, Tickets, Session Logs).
- Add Pipecat `BaseObserver` latency/TTFB metrics and clean error/reconnect handling.
- Complete `pytest` suite (unit, tool, API, mock frame processor tests) and `ruff` checks.
- Document sample demo script in `README.md` and tag `v0.1.0`.
