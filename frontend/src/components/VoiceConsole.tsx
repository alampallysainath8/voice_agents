import { useState, type FormEvent, type RefObject } from "react";
import { Mic, MicOff, Phone, PhoneOff, Send, Sparkles } from "lucide-react";
import type { AgentState } from "../types";

interface Props {
  state: AgentState;
  isConnected: boolean;
  isMuted: boolean;
  error: string | null;
  sessionId: string | null;
  isSendingChat: boolean;
  audioRef: RefObject<HTMLAudioElement | null>;
  onConnect: () => void;
  onDisconnect: () => void;
  onToggleMute: () => void;
  onSendChat: (text: string) => void;
}

const STATE_STYLES: Record<AgentState, { ring: string; label: string; badge: string }> = {
  idle: {
    ring: "border-slate-700 bg-slate-900",
    label: "Ready to connect",
    badge: "bg-slate-800 text-slate-300",
  },
  connecting: {
    ring: "border-amber-400/70 bg-amber-500/10 orb-pulse",
    label: "Connecting WebRTC...",
    badge: "bg-amber-500/20 text-amber-300",
  },
  listening: {
    ring: "border-emerald-400/80 bg-emerald-500/10 orb-pulse",
    label: "Listening to you",
    badge: "bg-emerald-500/20 text-emerald-300",
  },
  thinking: {
    ring: "border-violet-400/80 bg-violet-500/10 orb-pulse",
    label: "AVA is thinking...",
    badge: "bg-violet-500/20 text-violet-300",
  },
  speaking: {
    ring: "border-sky-400/80 bg-sky-500/15 orb-pulse",
    label: "AVA is speaking",
    badge: "bg-sky-500/20 text-sky-300",
  },
  error: {
    ring: "border-rose-500/80 bg-rose-500/10",
    label: "Connection issue",
    badge: "bg-rose-500/20 text-rose-300",
  },
};

const QUICK_PROMPTS = [
  "Recommend a laptop under $1,400",
  "Compare NovaBook Pro 14 and AeroBlade Gaming 16",
  "Track order ORD-1002",
  "What is your return policy?",
];

export function VoiceConsole({
  state,
  isConnected,
  isMuted,
  error,
  sessionId,
  isSendingChat,
  audioRef,
  onConnect,
  onDisconnect,
  onToggleMute,
  onSendChat,
}: Props) {
  const [text, setText] = useState("");
  const style = STATE_STYLES[state];

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const clean = text.trim();
    if (!clean || isSendingChat) return;
    onSendChat(clean);
    setText("");
  };

  return (
    <div className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/70 p-6 shadow-xl">
      <audio ref={audioRef} autoPlay playsInline className="hidden" />

      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-white">AVA Voice Executive</h2>
          <p className="text-xs text-slate-400">
            Cartesia Ink STT · OpenAI LangChain · AssemblyAI TTS · SmallWebRTC
          </p>
        </div>
        <span className={`rounded-full px-3 py-1 text-xs font-medium ${style.badge}`}>
          {style.label}
        </span>
      </div>

      {/* Central Orb */}
      <div className="my-10 flex flex-col items-center justify-center">
        <div
          className={`flex h-44 w-44 items-center justify-center rounded-full border-2 transition-all duration-300 ${style.ring}`}
        >
          <div className="flex h-28 w-28 flex-col items-center justify-center rounded-full bg-gradient-to-br from-blue-600 to-indigo-700 shadow-lg shadow-blue-900/40">
            <Sparkles className="h-8 w-8 text-white" />
            <span className="mt-1 text-xs font-semibold tracking-widest text-blue-100">AVA</span>
          </div>
        </div>

        {sessionId && (
          <p className="mt-4 font-mono text-[11px] text-slate-500">Session: {sessionId}</p>
        )}

        {error && (
          <div className="mt-4 max-w-md rounded-xl border border-rose-500/30 bg-rose-950/50 px-4 py-2 text-center text-xs text-rose-200">
            {error}
          </div>
        )}

        {/* Voice Call Controls */}
        <div className="mt-6 flex items-center gap-3">
          {!isConnected ? (
            <button
              type="button"
              onClick={onConnect}
              disabled={state === "connecting"}
              className="inline-flex items-center gap-2 rounded-full bg-emerald-600 px-6 py-2.5 text-sm font-medium text-white shadow-lg shadow-emerald-900/30 transition hover:bg-emerald-500 disabled:opacity-50"
            >
              <Phone className="h-4 w-4" />
              {state === "connecting" ? "Connecting..." : "Start Voice Call"}
            </button>
          ) : (
            <>
              <button
                type="button"
                onClick={onToggleMute}
                className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-medium transition ${
                  isMuted
                    ? "bg-amber-600 text-white hover:bg-amber-500"
                    : "bg-slate-800 text-slate-100 hover:bg-slate-700"
                }`}
              >
                {isMuted ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                {isMuted ? "Unmute" : "Mute"}
              </button>
              <button
                type="button"
                onClick={onDisconnect}
                className="inline-flex items-center gap-2 rounded-full bg-rose-600 px-6 py-2.5 text-sm font-medium text-white transition hover:bg-rose-500"
              >
                <PhoneOff className="h-4 w-4" />
                End Call
              </button>
            </>
          )}
        </div>
      </div>

      {/* Text Chat Fallback */}
      <div className="border-t border-slate-800 pt-4">
        <div className="mb-3 flex flex-wrap gap-2">
          {QUICK_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              onClick={() => onSendChat(prompt)}
              disabled={isSendingChat}
              className="rounded-full border border-slate-700 bg-slate-800/70 px-3 py-1 text-xs text-slate-300 transition hover:border-blue-500 hover:text-white disabled:opacity-40"
            >
              {prompt}
            </button>
          ))}
        </div>

        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Or type a message to test AVA tools directly..."
            className="flex-1 rounded-xl border border-slate-700 bg-slate-950 px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
          />
          <button
            type="submit"
            disabled={isSendingChat || !text.trim()}
            className="inline-flex items-center gap-1.5 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-blue-500 disabled:opacity-50"
          >
            <Send className="h-4 w-4" />
            Send
          </button>
        </form>
      </div>
    </div>
  );
}

