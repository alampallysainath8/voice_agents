# Requirements — NovaMart Voice AI Platform (AVA)

## 1. Functional Requirements

### 1.1 Voice Agent Capabilities (AVA)
| ID | Requirement | Tool(s) / Component |
| --- | --- | --- |
| FR-01 | Greet customers warmly and introduce herself as AVA from NovaMart | System prompt + greeting trigger on session start |
| FR-02 | Understand customer requirements (use case, budget, brand, category) | LangChain agent + conversation memory |
| FR-03 | Recommend electronics products across 6 categories (laptops, smartphones, tablets, headphones, smartwatches, computer accessories) | `search_products`, `recommend_products` |
| FR-04 | Compare product specifications side by side | `compare_products` |
| FR-05 | Check real-time inventory quantities | `check_inventory` |
| FR-06 | Provide actual catalog prices (currency, SKU, active promos if any) | `get_product_price` / `search_products` |
| FR-07 | Place customer orders with validation and atomic stock decrement | `create_order` |
| FR-08 | Modify eligible orders before fulfilment (quantity, shipping address, items) | `modify_order` |
| FR-09 | Cancel eligible orders and restore reserved inventory | `cancel_order` |
| FR-10 | Track delivery status, carrier, tracking ID, and ETA | `track_order` |
| FR-11 | Answer return and warranty policy questions accurately | `get_policy_info` |
| FR-12 | Create and list customer support tickets linked to customers/orders | `create_support_ticket` |

### 1.2 Real-Time Voice Pipeline
| ID | Requirement |
| --- | --- |
| FR-13 | Full-duplex WebRTC audio via Pipecat `SmallWebRTC` transport (no telephony/Twilio) |
| FR-14 | Streaming STT using Cartesia Ink (`CartesiaSTTService` / `CartesiaTurnsSTTService`) |
| FR-15 | Streaming TTS using AssemblyAI (`AssemblyAITTSService`) |
| FR-16 | Streaming LLM responses and tool calling via LangChain `ChatOpenAI` |
| FR-17 | Voice Activity Detection (Silero VAD) and neural turn detection (`LocalSmartTurnAnalyzerV3`) |
| FR-18 | Natural barge-in / interruption handling cancelling in-flight TTS & LLM output |
| FR-19 | Conversation context aggregation and per-session memory |

### 1.3 Backend APIs
| ID | Endpoint | Purpose |
| --- | --- | --- |
| FR-20 | `GET /api/health` | Service liveness, DB connectivity, and provider config check |
| FR-21 | `POST /api/sessions` / `GET /api/sessions` / `GET /api/sessions/{id}` | Manage voice sessions and retrieve transcripts/events |
| FR-22 | `POST /api/offer` | SmallWebRTC SDP signaling handshake |
| FR-23 | `GET /api/agents/ava` | Expose AVA agent profile, capabilities, and active tools |
| FR-24 | `GET /api/dashboard/summary` | Live metrics: active sessions, orders, tickets, inventory alerts |
| FR-25 | `GET /api/dashboard/orders` / `GET /api/dashboard/tickets` / `GET /api/dashboard/products` | Read-only demo inspection endpoints |

### 1.4 Frontend Requirements
| ID | Requirement |
| --- | --- |
| FR-26 | React + TypeScript + Vite + Tailwind CSS single-page application |
| FR-27 | Pipecat RTVI client integration over WebRTC with microphone toggle and mute/unmute |
| FR-28 | Live voice session state indicator (`idle`, `connecting`, `listening`, `thinking`, `speaking`, `error`) |
| FR-29 | Live streaming transcript view (user + AVA turns) |
| FR-30 | Tool call activity feed showing real-time business actions executed by AVA |
| FR-31 | Dashboard view showing products, inventory, orders, and support tickets backed by SQLite |
| FR-32 | Graceful handling of mic permission denial, disconnect, and reconnect |

## 2. Non-Functional Requirements

| Category | Target |
| --- | --- |
| Latency | Target end-to-end voice turn response < 1.5–2.0s (p50) under normal network conditions |
| Reliability | Clean WebRTC teardown, cancelled background `PipelineWorker` tasks, no leaked DB sessions |
| Data Integrity | Order creation, modification, and cancellation execute inside atomic SQLAlchemy transactions |
| Security | API keys loaded strictly from environment variables (`.env`), never logged or committed; CORS restricted |
| Observability | Structured logs (`loguru`), per-session transcript logs, frame latency metrics, tool call audit trail |
| Maintainability | Modular layered architecture (API, Runtime, Agent, Services, DB, Schemas) with no monolith files |
| Portability | Runs locally on Windows/macOS/Linux with `uv` + Python 3.12 + SQLite (zero external infra) |

## 3. Testing Requirements

- **Unit tests:** Catalog search, comparison, pricing, order lifecycle (create/modify/cancel eligibility), inventory rollback, ticket creation, policy lookup.
- **Agent tool tests:** Tool input/output Pydantic validation, error messages returned cleanly for invalid order IDs or insufficient stock.
- **API tests:** FastAPI route tests using `httpx.AsyncClient` and an isolated temporary SQLite database.
- **Pipeline tests:** Frame processor unit tests (transcript capture, event emission, interruption propagation) using mock frames without requiring live provider keys.
- **Manual E2E demo checklist:** WebRTC connect, greeting, recommendation, comparison, inventory check, place order, modify order, cancel order, track order, policy Q&A, create ticket, barge-in interruption.

