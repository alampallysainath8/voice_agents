# NovaMart Voice AI Platform (AVA)

A modular, locally runnable real-time Voice AI customer service and order management platform for **NovaMart**, a fictional electronics retailer selling laptops, smartphones, tablets, headphones, smartwatches, and computer accessories.

**AVA** is powered by **Pipecat** (full-duplex streaming voice runtime), **LangChain + OpenAI (`ChatOpenAI`)** (reasoning, streaming, tool calling, memory), **Cartesia Ink** (streaming STT), **AssemblyAI (`AssemblyAITTSService`)** (streaming TTS), **SQLite + Async SQLAlchemy** (business persistence), **FastAPI** (APIs & WebRTC signaling), and **React + TypeScript + Vite + Tailwind CSS** (Voice Console & Operations Dashboard).

> **Status:** All 5 milestones complete — ready for local demo & testing.

---

## Quick Start — Run Locally

### 1. Prerequisites
- [uv](https://docs.astral.sh/uv/) (automatically installs Python **3.12**)
- Node.js 20+ (on Windows PowerShell, use `npm.cmd` if `npm.ps1` is blocked)
- API keys in `novamart-voice-ai/.env`:
  - `CARTESIA_API_KEY` (Cartesia Ink STT)
  - `ASSEMBLYAI_API_KEY` (AssemblyAI TTS)
  - `OPENAI_API_KEY` (OpenAI LLM via LangChain)

### 2. Configure Environment
```bash
cd novamart-voice-ai
cp .env.example .env
# Edit .env and add your real API keys (never commit .env)
```

### 3. Install Dependencies
```bash
# Backend (Python 3.12 + Pipecat + LangChain + FastAPI)
uv python install 3.12
uv sync --extra dev

# Frontend (React + Vite + Tailwind)
cd frontend
npm.cmd install   # use `npm install` on macOS/Linux
```

### 4. Start the Application (2 Terminals)

**Terminal 1 — Backend API & WebRTC Server (`http://127.0.0.1:8000`)**
```bash
cd novamart-voice-ai
uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- SQLite DB (`data/novamart.db`) is **automatically created and seeded** on first startup.
- **Swagger UI:** http://127.0.0.1:8000/docs
- **Health Check:** http://127.0.0.1:8000/api/health

**Terminal 2 — Frontend Console (`http://localhost:5173`)**
```bash
cd novamart-voice-ai/frontend
npm.cmd run dev   # use `npm run dev` on macOS/Linux
```

---

## Seed Data Reference (Ready to Use)

### Sample Customers
| Customer ID | Name | Address |
| --- | --- | --- |
| `CUST-1001` | Aarav Mehta | 742 Evergreen Terrace, Austin, TX 78701 |
| `CUST-1002` | Maya Lin | 120 Market Street, Apt 4B, San Francisco, CA 94105 |

### Sample Orders
| Order ID | Customer | Status | Items | Notes |
| --- | --- | --- | --- | --- |
| `ORD-1001` | `CUST-1001` | `confirmed` | 1× `NM-AUD-001` ($299) | **Eligible** for modification & cancellation |
| `ORD-1002` | `CUST-1002` | `shipped` | 1× `NM-LAP-001` ($1,299) | FedEx `FX-992837461` — **NOT** cancellable |

### Notable Product SKUs
| SKU | Product | Category | Price | Stock |
| --- | --- | --- | --- | --- |
| `NM-LAP-001` | NovaBook Pro 14 | Laptops | $1,299 | 18 |
| `NM-LAP-002` | AeroBlade Gaming 16 | Laptops | $1,799 | 7 |
| `NM-LAP-003` | StudyMate Air 13 | Laptops | $699 | 25 |
| `NM-PHN-001` | StellarPhone X15 Pro | Smartphones | $999 | 32 |
| `NM-PHN-002` | Pixelon Go 5G | Smartphones | $499 | 40 |
| `NM-TAB-001` | SlatePro 11 OLED | Tablets | $649 | 14 |
| `NM-TAB-002` | ReadTab Mini 8 | Tablets | $279 | **3 (low stock)** |
| `NM-AUD-001` | SonicQuiet ANC 500 | Headphones | $299 | 22 |
| `NM-AUD-002` | PulseBuds Pro | Headphones | $179 | 45 |
| `NM-WTC-001` | ChronoFit Watch 5 | Smartwatches | $249 | 19 |
| `NM-ACC-001` | KeyCraft Mechanical 75% | Accessories | $129 | 28 |
| `NM-ACC-002` | DockMax USB-C Hub 11-in-1 | Accessories | $79 | **0 (out of stock)** |

*(Seeded ticket: `TKT-5001` linked to `ORD-1002`.)*

---

## Testing Guide — Scenarios & Questions to Ask AVA

You can test every scenario below either:
- **Voice Call:** Click **Start Voice Call** in http://localhost:5173 (requires mic + Cartesia, AssemblyAI, and OpenAI keys).
- **Text Chat Fallback:** Use the chat box/quick-prompt buttons in the Voice Console (requires OpenAI key).
- **Swagger UI:** Use `POST /api/agents/ava/chat` and `/api/dashboard/*` at http://127.0.0.1:8000/docs.

### 1. Greeting & Introduction
> *"Hi, who are you and what can you help me with?"*
- **Expected:** AVA introduces herself concisely as NovaMart's customer service executive and lists how she can help (no markdown readouts).

### 2. Product Search & Recommendation
> *"Can you recommend a good laptop under $1,400 for coding?"*
- **Tool called:** `recommend_products` / `search_products`
- **Expected:** Recommends `NovaBook Pro 14` ($1,299) and/or `StudyMate Air 13` ($699) with real prices.

### 3. Product Comparison
> *"Compare the NovaBook Pro 14 and the AeroBlade Gaming 16."*
- **Tool called:** `compare_products`
- **Expected:** Clear spoken comparison covering CPU, RAM, storage, display, battery, weight, and price.

### 4. Real-Time Inventory & Pricing
> *"Is the DockMax USB-C Hub in stock right now, and how much is the ReadTab Mini 8?"*
- **Tool called:** `check_inventory`, `get_product_price`
- **Expected:** Reports `DockMax USB-C Hub` is **out of stock** (0 units) and `ReadTab Mini 8` is **$279** with only **3 units left** (low stock).

### 5. Place a New Order
> *"I'd like to order 1 PulseBuds Pro for customer CUST-1001, ship it to 742 Evergreen Terrace, Austin, TX."*
- **Tool called:** `create_order`
- **Expected:** Confirms order ID (`ORD-...`), total `$179.00`, and ETA.
- **Verify:** Open the **Orders** tab (quantity updates) and **Catalog** tab (`NM-AUD-002` stock drops from 45 → 44).

### 6. Modify an Eligible Order
> *"Please change the shipping address on order ORD-1001 to 55 Congress Ave, Austin, TX."*
- **Tool called:** `modify_order`
- **Expected:** Succeeds because `ORD-1001` is `confirmed`.
- **Verify:** Check the **Orders** tab for the updated address.

### 7. Track a Shipped Order
> *"Where is my order ORD-1002?"*
- **Tool called:** `track_order`
- **Expected:** Reports status `shipped`, carrier `FedEx`, tracking number `FX-992837461`, and estimated delivery date.

### 8. Try Cancelling a Shipped Order (Policy Guardrail)
> *"Cancel order ORD-1002 for me."*
- **Tool called:** `cancel_order` (returns `OrderStateError`)
- **Expected:** Politely explains `ORD-1002` has already shipped and cannot be cancelled, then offers the 30-day return policy or a support ticket.

### 9. Cancel an Eligible Order (Stock Restoration)
> *"Cancel order ORD-1001."*
- **Tool called:** `cancel_order`
- **Expected:** Confirms cancellation and stock restoration.
- **Verify:** **Orders** tab shows `cancelled`; **Catalog** tab restores `NM-AUD-001` stock by +1.

### 10. Return & Warranty Policy Q&A
> *"What is your return policy on headphones and how long is the warranty on laptops?"*
- **Tool called:** `get_policy_info`
- **Expected:** Explains 30-day return window (opened headphones eligible for exchange/store credit unless defective) and 12–24 month laptop warranty.

### 11. Create a Support Ticket
> *"Create a high priority support ticket for customer CUST-1002 on order ORD-1002 saying the courier left the box at the wrong gate."*
- **Tool called:** `create_support_ticket`
- **Expected:** Returns new ticket ID (`TKT-...`).
- **Verify:** Check the **Tickets** tab to see the new ticket.

### 12. Voice Barge-In / Interruption Test (WebRTC Voice Call)
1. Ask: *"Tell me about all your laptops, smartphones, and headphones in detail."*
2. While AVA is speaking, interrupt naturally: *"Wait, just tell me about the cheapest laptop."*
- **Expected:** `InterruptionFrame` cancels in-flight response/TTS immediately and AVA answers about `StudyMate Air 13` ($699).

---

## Automated Verification

```bash
# Backend tests (services, FastAPI routes, Pipecat mock frames)
uv run pytest -v

# Backend linter
uv run ruff check backend

# Frontend type-check & production build
cd frontend && npm.cmd run build
```

---

## Documentation Index

| Document | Purpose |
| --- | --- |
| [REQUIREMENTS.md](./REQUIREMENTS.md) | Functional, non-functional, tool, frontend, and testing requirements |
| [ARCHITECTURE.md](./ARCHITECTURE.md) | System diagram, ER diagram, Pipecat pipeline, observability, production path |
| [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) | Completed 5-milestone delivery plan |
| [TECHNICAL_DECISIONS.md](./TECHNICAL_DECISIONS.md) | ADRs covering fixed stack choices and reference notebook alignment |
