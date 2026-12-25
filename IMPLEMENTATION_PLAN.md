# Implementation Plan — NovaMart Voice AI Platform (AVA)

Focus: **build and verify the core voice agent first**, then expose APIs to test in Swagger/browser, and layer the full UI and polish on top.

## Milestone 1 — Repo & Architecture (Done)
- [x] Create modular repository layout (`novamart-voice-ai/`)
- [x] Freeze docs (`README.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `TECHNICAL_DECISIONS.md`)
- [x] Add `.gitignore`, `.env.example`, `config/config.yaml`, `pyproject.toml`, `Makefile`
- [x] Initialize Git repository

## Milestone 2 — Core Agent, DB, Tools & Pipecat Runtime (Done)
- [x] Installed Python 3.12 via `uv` and synced dependencies (`pipecat-ai==1.19.0`, `langchain==1.7.1`, `fastapi`, `sqlalchemy`, `aiosqlite`).
- [x] Built `core/config.py`, `core/logging.py`, `core/exceptions.py`, and async SQLite `db/` layer with realistic NovaMart seed data.
- [x] Built 11 business tools across catalog, orders, policies, and support tickets backed by atomic SQLAlchemy services.
- [x] Built single LangChain agent (`AVAAgent`) with streaming `ChatOpenAI`, tool calling, audit logging, and sliding-window session memory.
- [x] Built Pipecat voice runtime: `CartesiaSTTService` (Ink), `AssemblyAITTSService`, `LangChainAVABridge`, Silero VAD + `LocalSmartTurnAnalyzerV3`, `TranscriptProcessor`, `EventProcessor`, `TelemetryObserver`, `SmallWebRTCTransport`, `PipelineWorker`, and `WorkerRunner`.
- [x] Verified with `pytest` (6/6 passed) and `ruff check` (0 errors).

## Milestone 3 — FastAPI Setup & Swagger / Browser Testing (Done)
- [x] Built `backend/app/main.py` with lifespan DB init & idempotent seeding, CORS, and structured logging.
- [x] Implemented REST & WebRTC routes (`/api/health`, `/api/agents/ava`, `/api/agents/ava/chat`, `/api/sessions`, `/api/offer`, `/api/dashboard/*`).
- [x] Verified API routes with `httpx.AsyncClient` integration tests.

## Milestone 4 — Frontend UI (React + Vite + Tailwind + WebRTC) (Done)
- [x] Scaffolded React + TypeScript + Vite + Tailwind CSS app inside `frontend/` with Vite `/api` proxy.
- [x] Implemented `useWebRTCVoice` hook targeting `POST /api/offer` (`SmallWebRTC` SDP handshake, mic mute/unmute, audio playback, clean teardown).
- [x] Built `VoiceConsole` (animated AVA orb, state badge, call controls, quick prompts & text chat fallback), `TranscriptPanel` (live transcript + tool call activity feed), and `OperationsTable` (live Catalog/Inventory, Orders, and Tickets tabs).
- [x] Verified TypeScript compilation and production build (`tsc -b && vite build`).

## Milestone 5 — Polish, Observability & Demo Readiness (Done)
- [x] Added **Sessions** observability tab in the dashboard showing session status, timestamps, and Pipecat `TelemetryObserver` metrics.
- [x] Rewrote `README.md` with step-by-step setup/run instructions, seed data table, and 12 demo scenarios & exact questions (including barge-in interruption and error-handling tests).
- [x] Final verification: `ruff check backend`, `pytest -v`, and `frontend` production build.
- [x] Clean initial Git commit on `main`.
