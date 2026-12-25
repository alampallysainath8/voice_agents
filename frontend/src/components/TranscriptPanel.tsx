import { MessageSquare, Wrench } from "lucide-react";
import type { ToolActivity, TranscriptMessage } from "../types";

interface Props {
  transcripts: TranscriptMessage[];
  toolCalls: ToolActivity[];
}

export function TranscriptPanel({ transcripts, toolCalls }: Props) {
  return (
    <div className="flex flex-col gap-4">
      {/* Live Transcript */}
      <div className="flex h-[340px] flex-col rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
          <MessageSquare className="h-4 w-4 text-blue-400" />
          Live Transcript
        </div>

        <div className="flex-1 space-y-3 overflow-y-auto pr-1">
          {transcripts.length === 0 ? (
            <p className="py-12 text-center text-xs text-slate-500">
              Start a voice call or send a message to see AVA&apos;s conversation here.
            </p>
          ) : (
            transcripts.map((m) => (
              <div
                key={m.id}
                className={`rounded-xl px-3.5 py-2.5 text-sm ${
                  m.role === "user"
                    ? "ml-8 bg-blue-600/20 text-blue-100 border border-blue-500/20"
                    : "mr-8 bg-slate-800/80 text-slate-100 border border-slate-700/60"
                }`}
              >
                <div className="mb-1 flex items-center justify-between text-[10px] uppercase tracking-wider text-slate-400">
                  <span>{m.role === "user" ? "Customer" : "AVA"}</span>
                  <span>{m.timestamp}</span>
                </div>
                <p className="leading-relaxed">{m.content}</p>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Tool Call Activity */}
      <div className="flex h-[220px] flex-col rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-white">
          <Wrench className="h-4 w-4 text-emerald-400" />
          Tool Call Activity
        </div>

        <div className="flex-1 space-y-2 overflow-y-auto pr-1">
          {toolCalls.length === 0 ? (
            <p className="py-8 text-center text-xs text-slate-500">
              Real-time SQLite tool calls executed by AVA will appear here.
            </p>
          ) : (
            toolCalls.map((t) => (
              <div
                key={t.id}
                className="rounded-xl border border-slate-800 bg-slate-950/70 px-3 py-2 text-xs"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-semibold text-emerald-300">{t.tool_name}</span>
                  <span className="text-[11px] text-slate-400">
                    {t.latency_ms.toFixed(1)} ms ·{" "}
                    <span className={t.success ? "text-emerald-400" : "text-rose-400"}>
                      {t.success ? "ok" : "err"}
                    </span>
                  </span>
                </div>
                <p className="mt-1 truncate font-mono text-[11px] text-slate-500">
                  {JSON.stringify(t.arguments)}
                </p>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

