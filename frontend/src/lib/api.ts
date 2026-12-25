import type {
  DashboardSummary,
  HealthResponse,
  Order,
  Product,
  SessionDetail,
  SupportTicket,
  VoiceSession,
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = String(body.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => request<HealthResponse>("/api/health"),
  summary: () => request<DashboardSummary>("/api/dashboard/summary"),
  products: () => request<Product[]>("/api/dashboard/products"),
  orders: () => request<Order[]>("/api/dashboard/orders"),
  tickets: () => request<SupportTicket[]>("/api/dashboard/tickets"),
  sessions: () => request<VoiceSession[]>("/api/sessions"),
  sessionDetail: (sessionId: string) => request<SessionDetail>(`/api/sessions/${sessionId}`),
  endSession: (sessionId: string) =>
    request(`/api/sessions/${sessionId}/end`, { method: "POST" }),
  sendChat: (message: string, sessionId?: string | null) =>
    request<{
      session_id: string;
      reply: string;
      tool_calls: {
        tool_name: string;
        arguments: Record<string, unknown>;
        success: boolean;
        latency_ms: number;
      }[];
    }>(
      sessionId
        ? `/api/agents/ava/chat?session_id=${encodeURIComponent(sessionId)}`
        : "/api/agents/ava/chat",
      {
        method: "POST",
        body: JSON.stringify({ message, customer_id: "CUST-1001" }),
      },
    ),
  sendOffer: (sdp: string, type: string, sessionId?: string | null) =>
    request<{ session_id: string; sdp: string; type: string }>("/api/offer", {
      method: "POST",
      body: JSON.stringify({
        sdp,
        type,
        session_id: sessionId ?? undefined,
        customer_id: "CUST-1001",
      }),
    }),
};

