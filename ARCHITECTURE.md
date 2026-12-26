# Architecture — NovaMart Voice AI Platform (AVA)

## 1. System Overview

![NovaMart Voice AI Platform (AVA) — System Architecture](./docs/architecture.png)

```mermaid
flowchart LR
    User["Customer Browser (React + RTVI + WebRTC)"] <-->|"Audio / Data Channel"| Transport["SmallWebRTC Transport (Pipecat)"]
    Transport --> STT["Cartesia Ink STT (CartesiaSTTService)"]
    STT --> TranscriptIn["Transcript & Event Processors"]
    TranscriptIn --> UserAgg["LLM User Aggregator (Silero VAD + Smart Turn v3)"]
    UserAgg --> Agent["LangChain Agent Adapter (ChatOpenAI + Tools + Memory)"]
    Agent <--> Services["Business Services"]
    Services <--> DB[("SQLite (SQLAlchemy Async)")]
    Agent --> TTS["AssemblyAI TTS (AssemblyAITTSService)"]
    TTS --> TranscriptOut["Transcript & Metrics Observers"]
    TranscriptOut --> Transport
    User <-->|"REST APIs (Sessions, Dashboard, Health)"| API["FastAPI Backend"]
    API <--> Services
```

## 2. Layered Backend Architecture

```text
backend/app/
├── main.py                      # FastAPI app factory, lifespan (DB init + seed), router mounting
├── api/routes/                  # HTTP & WebRTC signaling endpoints (thin layer)
│   ├── health.py
│   ├── sessions.py
│   ├── agents.py
│   └── dashboard.py
├── core/                        # Cross-cutting infrastructure
│   ├── config.py                # YAML + env settings loader (Pydantic Settings)
│   ├── logging.py               # Loguru structured logging configuration
│   └── exceptions.py            # Typed domain & runtime exceptions
├── runtime/                     # Pipecat real-time voice runtime
│   ├── frames/custom_frames.py  # Custom domain frames (ToolActivityFrame, TranscriptEventFrame)
│   ├── processors/              # Reusable FrameProcessors
│   │   ├── vad_processor.py
│   │   ├── turn_detection.py
│   │   ├── event_processor.py
│   │   └── transcript_processor.py
│   ├── pipeline/                # Composable pipeline construction
│   │   ├── pipeline_factory.py
│   │   └── pipeline_builder.py
│   ├── transports/
│   │   └── webrtc_transport.py  # SmallWebRTC transport wrapper & SDP handler
│   └── observers/
│       └── telemetry_observer.py # BaseObserver for latency & frame metrics
├── agent/                       # Single LangChain agent + tools + memory
│   ├── prompts.py               # AVA persona & operational guardrails
│   ├── memory.py                # Per-session conversation memory store
│   ├── ava_agent.py             # ChatOpenAI streaming agent + Pipecat bridge
│   └── tools/                   # Modular business tools bound to SQLite services
│       ├── catalog_tools.py
│       ├── order_tools.py
│       └── support_tools.py
├── services/                    # Pure business logic & transaction boundaries
│   ├── catalog_service.py
│   ├── order_service.py
│   ├── policy_service.py
│   └── support_service.py
├── db/                          # Persistence layer
│   ├── session.py               # Async SQLAlchemy engine & session factory
│   ├── models.py                # ORM models
│   ├── seed.py                  # Realistic NovaMart catalog, customers, orders, policies
│   └── repositories/            # Data access abstractions
└── schemas/                     # Pydantic request/response & DTO schemas
```

## 3. Pipecat Voice Pipeline Design

Based on the Session 2 Pipecat runtime model (`Pipeline`, `PipelineWorker`, `WorkerRunner`, `FrameProcessor`, `BaseObserver`):

```text
[transport.input()]
    -> [CartesiaSTTService (Ink)]
    -> [TranscriptProcessor (user)]
    -> [EventProcessor (state + RTVI events)]
    -> [LLMContextAggregatorPair.user()  (SileroVAD + LocalSmartTurnAnalyzerV3)]
    -> [LangChainAVABridge (ChatOpenAI streaming + tool calling)]
    -> [AssemblyAITTSService]
    -> [TranscriptProcessor (assistant)]
    -> [transport.output()]
    -> [LLMContextAggregatorPair.assistant()]
```

### Frame Discipline
- **System frames** (`StartFrame`, `CancelFrame`, `InterruptionFrame`, `UserStartedSpeakingFrame`, `UserStoppedSpeakingFrame`) bypass queues for immediate barge-in and control.
- **Data frames** (`InputAudioRawFrame`, `TranscriptionFrame`, `LLMTextFrame`, `TTSAudioRawFrame`) flow downstream in order.
- **Control frames** (`EndFrame`, `LLMFullResponseEndFrame`, `TTSStoppedFrame`) coordinate graceful turn boundaries and shutdown.
- **Custom frames** (`ToolActivityFrame`, `SessionStateFrame`) publish real-time UI telemetry to the RTVI client and session store.

### Turn-Taking & Interruption Handling
- `SileroVADAnalyzer` with tuned `VADParams(start_secs=0.2, stop_secs=0.2, min_volume=0.6)`.
- `LocalSmartTurnAnalyzerV3` paired with `TurnAnalyzerUserTurnStopStrategy` for semantic end-of-turn detection (avoids cutting callers off mid-sentence).
- `MinWordsUserTurnStartStrategy` to reduce false barge-ins from coughs/backchannels.
- `MuteUntilFirstBotCompleteUserMuteStrategy` prevents premature interruption during AVA's opening greeting.
- `FunctionCallUserMuteStrategy` keeps tool execution stable when needed.

## 4. Database Design (SQLite via SQLAlchemy Async)

```mermaid
erDiagram
    PRODUCT {
        string sku PK
        string name
        string category
        string brand
        float price
        string currency
        int stock_qty
        json specs_json
        string warranty_months
        string description
        boolean is_active
    }
    CUSTOMER {
        string id PK
        string name
        string email
        string phone
        string address
        datetime created_at
    }
    ORDER {
        string order_id PK
        string customer_id FK
        string status
        float total_amount
        string shipping_address
        string carrier
        string tracking_number
        datetime estimated_delivery
        datetime created_at
        datetime updated_at
    }
    ORDER_ITEM {
        int id PK
        string order_id FK
        string sku FK
        int quantity
        float unit_price
    }
    SUPPORT_TICKET {
        string ticket_id PK
        string customer_id FK
        string order_id FK
        string category
        string priority
        string status
        string subject
        text description
        datetime created_at
    }
    POLICY {
        string policy_key PK
        string title
        text content
        int return_window_days
    }
    VOICE_SESSION {
        string session_id PK
        string status
        datetime started_at
        datetime ended_at
        json metrics_json
    }
    TRANSCRIPT_ENTRY {
        int id PK
        string session_id FK
        string role
        text content
        datetime created_at
    }
    TOOL_AUDIT_LOG {
        int id PK
        string session_id FK
        string tool_name
        json arguments_json
        json result_json
        float latency_ms
        boolean success
        datetime created_at
    }

    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : referenced_by
    CUSTOMER ||--o{ SUPPORT_TICKET : opens
    ORDER ||--o{ SUPPORT_TICKET : linked_to
    VOICE_SESSION ||--o{ TRANSCRIPT_ENTRY : records
    VOICE_SESSION ||--o{ TOOL_AUDIT_LOG : logs
```

### Order Status Lifecycle
`pending` -> `confirmed` -> `packed` -> `shipped` -> `out_for_delivery` -> `delivered` | `cancelled`

- **Modifiable / Cancellable statuses:** `pending`, `confirmed`.
- Orders in `packed`, `shipped`, `out_for_delivery`, or `delivered` cannot be cancelled or modified directly; AVA offers to create a support ticket or explain return policy instead.

## 5. Observability Strategy
- **Structured logging:** `loguru` with session ID correlation (`session_id`) on every pipeline, tool, and HTTP event.
- **Frame telemetry:** Pipecat `BaseObserver` captures TTFB (STT, LLM, TTS), turn durations, interruption counts, and pushed frame counts.
- **Tool audit trail:** Every LangChain tool invocation persists arguments, outcome, success flag, and latency to `tool_audit_log`.
- **Dashboard APIs:** Expose live session counts, transcripts, orders, tickets, and inventory status to the React UI.

## 6. Future Production Deployment Path
When moving beyond local demo:
1. Replace SQLite URL with PostgreSQL (`postgresql+asyncpg://...`) + Alembic migrations.
2. Externalize session memory and active state to Redis.
3. Replace `SmallWebRTC` with a managed SFU transport (e.g., Daily/LiveKit) behind TLS with TURN servers.
4. Add authentication (JWT/OAuth2) and per-tenant rate limiting on FastAPI routes.
5. Containerize backend/frontend and export OpenTelemetry traces/metrics to Prometheus/Grafana.
6. Optionally add telephony transports (e.g., Twilio Media Streams) as a separate transport adapter without touching agent or business logic.

