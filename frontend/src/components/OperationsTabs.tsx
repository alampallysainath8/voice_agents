import { Activity, Package, ShoppingBag, Ticket } from "lucide-react";
import type { Order, Product, SupportTicket, VoiceSession } from "../types";

interface Props {
  activeTab: "catalog" | "orders" | "tickets" | "sessions";
  products: Product[];
  orders: Order[];
  tickets: SupportTicket[];
  sessions: VoiceSession[];
}

export function OperationsTable({ activeTab, products, orders, tickets, sessions }: Props) {
  if (activeTab === "catalog") {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
          <Package className="h-4 w-4 text-blue-400" />
          NovaMart Product Catalog &amp; Live Inventory
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2 pr-4">SKU</th>
                <th className="py-2 pr-4">Product</th>
                <th className="py-2 pr-4">Category</th>
                <th className="py-2 pr-4">Price</th>
                <th className="py-2 pr-4">Stock</th>
                <th className="py-2">Warranty</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {products.map((p) => (
                <tr key={p.sku} className="hover:bg-slate-800/40">
                  <td className="py-2.5 pr-4 font-mono text-xs text-slate-400">{p.sku}</td>
                  <td className="py-2.5 pr-4 font-medium text-white">{p.name}</td>
                  <td className="py-2.5 pr-4 capitalize text-slate-300">
                    {p.category.replace("_", " ")}
                  </td>
                  <td className="py-2.5 pr-4 text-slate-200">${p.price.toFixed(2)}</td>
                  <td className="py-2.5 pr-4">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                        p.stock_qty === 0
                          ? "bg-rose-500/20 text-rose-300"
                          : p.stock_qty <= 5
                            ? "bg-amber-500/20 text-amber-300"
                            : "bg-emerald-500/20 text-emerald-300"
                      }`}
                    >
                      {p.stock_qty} in stock
                    </span>
                  </td>
                  <td className="py-2.5 text-slate-400">{p.warranty_months} mo</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  if (activeTab === "orders") {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
          <ShoppingBag className="h-4 w-4 text-emerald-400" />
          Customer Orders
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2 pr-4">Order ID</th>
                <th className="py-2 pr-4">Customer</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2 pr-4">Total</th>
                <th className="py-2 pr-4">Carrier</th>
                <th className="py-2">Address</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {orders.map((o) => (
                <tr key={o.order_id} className="hover:bg-slate-800/40">
                  <td className="py-2.5 pr-4 font-mono text-xs text-blue-300">{o.order_id}</td>
                  <td className="py-2.5 pr-4 text-slate-300">{o.customer_id}</td>
                  <td className="py-2.5 pr-4">
                    <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-xs capitalize text-slate-200">
                      {o.status}
                    </span>
                  </td>
                  <td className="py-2.5 pr-4 text-white">${o.total_amount.toFixed(2)}</td>
                  <td className="py-2.5 pr-4 text-slate-400">{o.carrier ?? "Pending"}</td>
                  <td className="py-2.5 max-w-xs truncate text-slate-400">{o.shipping_address}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  if (activeTab === "tickets") {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
        <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
          <Ticket className="h-4 w-4 text-amber-400" />
          Customer Support Tickets
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
              <tr>
                <th className="py-2 pr-4">Ticket ID</th>
                <th className="py-2 pr-4">Order</th>
                <th className="py-2 pr-4">Subject</th>
                <th className="py-2 pr-4">Priority</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {tickets.map((t) => (
                <tr key={t.ticket_id} className="hover:bg-slate-800/40">
                  <td className="py-2.5 pr-4 font-mono text-xs text-amber-300">{t.ticket_id}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-slate-400">
                    {t.order_id ?? "—"}
                  </td>
                  <td className="py-2.5 pr-4 text-white">{t.subject}</td>
                  <td className="py-2.5 pr-4 capitalize text-slate-300">{t.priority}</td>
                  <td className="py-2.5">
                    <span className="rounded-full bg-amber-500/20 px-2.5 py-0.5 text-xs capitalize text-amber-300">
                      {t.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
      <div className="mb-4 flex items-center gap-2 text-sm font-semibold text-white">
        <Activity className="h-4 w-4 text-sky-400" />
        Voice &amp; Chat Sessions (Observability)
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
            <tr>
              <th className="py-2 pr-4">Session ID</th>
              <th className="py-2 pr-4">Customer</th>
              <th className="py-2 pr-4">Status</th>
              <th className="py-2 pr-4">Started</th>
              <th className="py-2">Observer Metrics</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {sessions.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-8 text-center text-xs text-slate-500">
                  No sessions recorded yet. Start a voice call or send a chat message.
                </td>
              </tr>
            ) : (
              sessions.map((s) => (
                <tr key={s.session_id} className="hover:bg-slate-800/40">
                  <td className="py-2.5 pr-4 font-mono text-xs text-sky-300">{s.session_id}</td>
                  <td className="py-2.5 pr-4 text-slate-300">{s.customer_id ?? "—"}</td>
                  <td className="py-2.5 pr-4">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs capitalize ${
                        s.status === "active"
                          ? "bg-emerald-500/20 text-emerald-300"
                          : "bg-slate-800 text-slate-300"
                      }`}
                    >
                      {s.status}
                    </span>
                  </td>
                  <td className="py-2.5 pr-4 text-xs text-slate-400">
                    {new Date(s.started_at).toLocaleString()}
                  </td>
                  <td className="py-2.5 font-mono text-[11px] text-slate-400">
                    {Object.keys(s.metrics_json ?? {}).length > 0
                      ? JSON.stringify(s.metrics_json)
                      : "—"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
