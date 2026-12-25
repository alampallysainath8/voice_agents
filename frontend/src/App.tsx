import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Radio } from "lucide-react";
import { OperationsTable } from "./components/OperationsTabs";
import { TranscriptPanel } from "./components/TranscriptPanel";
import { VoiceConsole } from "./components/VoiceConsole";
import { useWebRTCVoice } from "./hooks/useWebRTCVoice";
import { api } from "./lib/api";
import type {
  DashboardSummary,
  HealthResponse,
  Order,
  Product,
  SupportTicket,
  ToolActivity,
  TranscriptMessage,
  VoiceSession,
} from "./types";

type Tab = "voice" | "catalog" | "orders" | "tickets" | "sessions";

function nowLabel() {
  return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

export default function App() {
  const [tab, setTab] = useState<Tab>("voice");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [tickets, setTickets] = useState<SupportTicket[]>([]);
  const [sessions, setSessions] = useState<VoiceSession[]>([]);
  const [transcripts, setTranscripts] = useState<TranscriptMessage[]>([]);
  const [toolCalls, setToolCalls] = useState<ToolActivity[]>([]);
  const [isSendingChat, setIsSendingChat] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    try {
      const [h, s, p, o, t, sess] = await Promise.all([
        api.health(),
        api.summary(),
        api.products(),
        api.orders(),
        api.tickets(),
        api.sessions(),
      ]);
      setHealth(h);
      setSummary(s);
      setProducts(p);
      setOrders(o);
      setTickets(t);
      setSessions(sess);
    } catch {
      setHealth(null);
    }
  }, []);

  const voice = useWebRTCVoice(() => {
    void loadData();
  });

  useEffect(() => {
    void loadData();
  }, [loadData]);

  // Periodically sync transcripts & tool calls during an active WebRTC voice session
  useEffect(() => {
    if (!voice.isConnected || !voice.sessionId) return;
    const timer = window.setInterval(async () => {
      try {
        const detail = await api.sessionDetail(voice.sessionId!);
        setTranscripts(
          detail.transcripts.map((item) => ({
            id: String(item.id),
            role: item.role === "user" ? "user" : "assistant",
            content: item.content,
            timestamp: new Date(item.created_at).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            }),
          })),
        );
        setToolCalls(
          detail.tool_logs.map((log) => ({
            id: String(log.id),
            tool_name: log.tool_name,
            arguments: log.arguments_json,
            success: log.success,
            latency_ms: log.latency_ms,
          })),
        );
      } catch {
        // ignore transient poll failures
      }
    }, 2000);
    return () => window.clearInterval(timer);
  }, [voice.isConnected, voice.sessionId]);

  const handleSendChat = async (text: string) => {
    setChatError(null);
    setIsSendingChat(true);
    voice.setState("thinking");
    setTranscripts((prev) => [
      ...prev,
      { id: crypto.randomUUID(), role: "user", content: text, timestamp: nowLabel() },
    ]);

    try {
      const res = await api.sendChat(text, voice.sessionId);
      voice.setSessionId(res.session_id);
      setTranscripts((prev) => [
        ...prev,
        { id: crypto.randomUUID(), role: "assistant", content: res.reply, timestamp: nowLabel() },
      ]);
      if (res.tool_calls.length > 0) {
        setToolCalls((prev) => [
          ...res.tool_calls.map((tc) => ({
            id: crypto.randomUUID(),
            ...tc,
          })),
          ...prev,
        ]);
      }
      voice.setState(voice.isConnected ? "listening" : "idle");
      void loadData();
    } catch (err) {
      setChatError(err instanceof Error ? err.message : "Failed to send message.");
      voice.setState("error");
    } finally {
      setIsSendingChat(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-600 shadow-lg shadow-blue-900/40">
              <Radio className="h-5 w-5 text-white" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-white">
                NovaMart Voice AI
              </h1>
              <p className="text-xs text-slate-400">Real-Time Customer Service Platform · AVA</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span
              className={`rounded-full px-2.5 py-1 ${
                health?.database === "connected"
                  ? "bg-emerald-500/15 text-emerald-300"
                  : "bg-rose-500/15 text-rose-300"
              }`}
            >
              API {health?.database === "connected" ? "Online" : "Offline"}
            </span>
            <span
              className={`rounded-full px-2.5 py-1 ${
                health?.providers_configured.cartesia_stt
                  ? "bg-blue-500/15 text-blue-300"
                  : "bg-slate-800 text-slate-400"
              }`}
            >
              Cartesia STT
            </span>
            <span
              className={`rounded-full px-2.5 py-1 ${
                health?.providers_configured.assemblyai_tts
                  ? "bg-blue-500/15 text-blue-300"
                  : "bg-slate-800 text-slate-400"
              }`}
            >
              AssemblyAI TTS
            </span>
            <span
              className={`rounded-full px-2.5 py-1 ${
                health?.providers_configured.openai_llm
                  ? "bg-blue-500/15 text-blue-300"
                  : "bg-slate-800 text-slate-400"
              }`}
            >
              OpenAI LLM
            </span>
            <button
              type="button"
              onClick={() => void loadData()}
              className="inline-flex items-center gap-1 rounded-full border border-slate-700 px-2.5 py-1 text-slate-300 hover:text-white"
            >
              <RefreshCw className="h-3 w-3" />
              Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-6">
        {/* Compact KPI Strip */}
        {summary && (
          <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[
              { label: "Products", value: summary.total_products },
              { label: "Active Orders", value: summary.active_orders },
              { label: "Open Tickets", value: summary.open_tickets },
              { label: "Total Sessions", value: summary.total_sessions },
            ].map((kpi) => (
              <div
                key={kpi.label}
                className="rounded-xl border border-slate-800 bg-slate-900/60 px-4 py-3"
              >
                <p className="text-xs text-slate-400">{kpi.label}</p>
                <p className="mt-1 text-2xl font-bold text-white">{kpi.value}</p>
              </div>
            ))}
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="mb-5 flex gap-2 border-b border-slate-800 pb-3">
          {(
            [
              { id: "voice", label: "Voice Console" },
              { id: "catalog", label: `Catalog (${products.length})` },
              { id: "orders", label: `Orders (${orders.length})` },
              { id: "tickets", label: `Tickets (${tickets.length})` },
              { id: "sessions", label: `Sessions (${sessions.length})` },
            ] as const
          ).map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`rounded-lg px-4 py-1.5 text-sm font-medium transition ${
                tab === item.id
                  ? "bg-blue-600 text-white"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        {/* Active View */}
        {tab === "voice" ? (
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <VoiceConsole
                state={voice.state}
                isConnected={voice.isConnected}
                isMuted={voice.isMuted}
                error={voice.error ?? chatError}
                sessionId={voice.sessionId}
                isSendingChat={isSendingChat}
                audioRef={voice.audioRef}
                onConnect={voice.connect}
                onDisconnect={voice.disconnect}
                onToggleMute={voice.toggleMute}
                onSendChat={handleSendChat}
              />
            </div>
            <TranscriptPanel transcripts={transcripts} toolCalls={toolCalls} />
          </div>
        ) : (
          <OperationsTable
            activeTab={tab}
            products={products}
            orders={orders}
            tickets={tickets}
            sessions={sessions}
          />
        )}
      </main>
    </div>
  );
}

