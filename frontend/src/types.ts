export type AgentState =
  | "idle"
  | "connecting"
  | "listening"
  | "thinking"
  | "speaking"
  | "error";

export interface HealthResponse {
  status: string;
  app: string;
  agent: string;
  version: string;
  database: string;
  providers_configured: {
    cartesia_stt: boolean;
    assemblyai_tts: boolean;
    openai_llm: boolean;
  };
}

export interface Product {
  sku: string;
  name: string;
  category: string;
  brand: string;
  price: number;
  currency: string;
  stock_qty: number;
  warranty_months: number;
  description: string;
  specs_json: Record<string, unknown>;
}

export interface OrderItem {
  sku: string;
  quantity: number;
  unit_price: number;
}

export interface Order {
  order_id: string;
  customer_id: string;
  status: string;
  total_amount: number;
  shipping_address: string;
  carrier: string | null;
  tracking_number: string | null;
  estimated_delivery: string | null;
  items: OrderItem[];
}

export interface SupportTicket {
  ticket_id: string;
  customer_id: string;
  order_id: string | null;
  category: string;
  priority: string;
  status: string;
  subject: string;
  description: string;
  created_at: string;
}

export interface TranscriptMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export interface ToolActivity {
  id: string;
  tool_name: string;
  arguments: Record<string, unknown>;
  success: boolean;
  latency_ms: number;
}

export interface DashboardSummary {
  total_products: number;
  low_stock_products: number;
  out_of_stock_products: number;
  total_orders: number;
  active_orders: number;
  open_tickets: number;
  total_sessions: number;
  active_sessions: number;
}

export interface VoiceSession {
  session_id: string;
  customer_id: string | null;
  status: string;
  started_at: string;
  ended_at: string | null;
  metrics_json: Record<string, unknown>;
}

export interface SessionDetail {
  session_id: string;
  status: string;
  transcripts: { id: number; role: string; content: string; created_at: string }[];
  tool_logs: {
    id: number;
    tool_name: string;
    arguments_json: Record<string, unknown>;
    latency_ms: number;
    success: boolean;
    created_at: string;
  }[];
}

