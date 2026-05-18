"use client";

import { useEffect, useState, useRef } from "react";
import {
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  FileJson,
  Loader2,
  Terminal,
  XCircle,
} from "lucide-react";
import { WS_URL } from "@/lib/constants";

interface TraceEvent {
  event_type: string;
  node_name?: string;
  payload: unknown;
  status: string;
  timestamp: string;
}

export function TraceStream({ 
  incidentId, 
  onPendingApproval 
}: { 
  incidentId: string;
  onPendingApproval?: (payload: unknown) => void;
}) {
  const [events, setEvents] = useState<TraceEvent[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Scroll to bottom on new event
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [events]);

  useEffect(() => {
    // In production, use wss:// based on window.location
    const ws = new WebSocket(`${WS_URL}/api/v1/traces/${incidentId}`);

    ws.onopen = () => setIsConnected(true);
    
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as TraceEvent;
        setEvents((prev) => [...prev, data]);
        
        // Trigger HITL if paused at human_approval
        if (data.status === "paused" && data.node_name === "human_approval" && onPendingApproval) {
          onPendingApproval(data.payload);
        }
      } catch (err) {
        console.error("Failed to parse WS message:", err);
      }
    };

    ws.onclose = () => setIsConnected(false);

    return () => {
      ws.close();
    };
  }, [incidentId, onPendingApproval]);

  return (
    <div className="flex h-[640px] flex-col overflow-hidden rounded-lg border border-border/50 bg-[#070a0f] shadow-2xl">
      <div className="flex items-center justify-between border-b border-border/50 bg-card/70 px-4 py-3">
        <div className="flex items-center gap-2">
          <Terminal size={16} className="text-primary" />
          <span className="font-mono text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            TraceStream
          </span>
        </div>
        <div className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            {isConnected && (
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
            )}
            <span className={`relative inline-flex h-2 w-2 rounded-full ${isConnected ? "bg-emerald-400" : "bg-rose-400"}`} />
          </span>
          <span className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
            {isConnected ? "Live" : "Offline"}
          </span>
        </div>
      </div>

      <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto p-4">
        {events.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 text-muted-foreground">
            <div className="flex h-12 w-12 items-center justify-center rounded-md border border-border/60 bg-card/70">
              <BrainCircuit size={22} className="text-primary" />
            </div>
            <p className="font-mono text-sm">Awaiting agent execution...</p>
          </div>
        ) : (
          events.map((evt, idx) => (
            <TraceEventRow
              key={`${evt.timestamp}-${idx}`}
              event={evt}
              isLast={idx === events.length - 1}
            />
          ))
        )}
      </div>
    </div>
  );
}

function TraceEventRow({ event, isLast }: { event: TraceEvent; isLast: boolean }) {
  const [rawOpen, setRawOpen] = useState(false);
  const highlights = getPayloadHighlights(event);
  const showRawPayload = shouldShowRawPayload(event);

  return (
    <div className="relative flex gap-3">
      {!isLast && <div className="absolute bottom-[-16px] left-2.5 top-7 w-px bg-border/50" />}

      <div className="z-10 mt-1 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-border/50 bg-background">
        {getStatusIcon(event.status)}
      </div>

      <div className="min-w-0 flex-1 rounded-lg border border-border/40 bg-card/70 p-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-mono text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
                {getEventLabel(event)}
              </span>
              <span className={getStatusPill(event.status)}>{getStatusLabel(event)}</span>
            </div>
            <p className="mt-2 text-sm leading-6 text-foreground">
              {getReadableSummary(event)}
            </p>
          </div>

          <span className="font-mono text-[10px] text-muted-foreground">
            {formatTime(event.timestamp)}
          </span>
        </div>

        {highlights.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {highlights.map((item) => (
              <span
                key={item}
                className="rounded-md border border-border/60 bg-background/50 px-2 py-1 font-mono text-[11px] text-muted-foreground"
              >
                {item}
              </span>
            ))}
          </div>
        )}

        {showRawPayload && (
          <div className="mt-3">
            <button
              onClick={() => setRawOpen((current) => !current)}
              className="flex items-center gap-2 rounded-md border border-border/50 bg-background/50 px-2 py-1 font-mono text-[11px] text-muted-foreground transition-colors hover:text-foreground"
            >
              <FileJson size={13} />
              Raw payload
              {rawOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
            </button>

            {rawOpen && (
              <pre className="mt-2 max-h-64 overflow-auto rounded-md border border-border/30 bg-black/60 p-3 font-mono text-[11px] leading-relaxed text-muted-foreground">
                {stringifyPayload(event.payload)}
              </pre>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function getStatusIcon(status: string) {
  switch (status) {
    case "ok":
    case "success":
      return <CheckCircle2 size={16} className="text-emerald-400" />;
    case "failed":
      return <XCircle size={16} className="text-destructive" />;
    case "running":
      return <Loader2 size={16} className="animate-spin text-primary" />;
    default:
      return <ArrowRight size={16} className="text-muted-foreground" />;
  }
}

function getStatusPill(status: string) {
  const base = "rounded-md border px-2 py-0.5 font-mono text-[10px] font-semibold uppercase tracking-wider";

  switch (status) {
    case "ok":
    case "success":
      return `${base} border-emerald-300/30 bg-emerald-300/10 text-emerald-200`;
    case "failed":
      return `${base} border-destructive/30 bg-destructive/10 text-destructive`;
    case "running":
      return `${base} border-primary/30 bg-primary/10 text-primary`;
    case "paused":
      return `${base} border-amber-300/30 bg-amber-300/10 text-amber-200`;
    default:
      return `${base} border-border/60 bg-background/50 text-muted-foreground`;
  }
}

function getReadableSummary(event: TraceEvent) {
  if (isSubscriptionAck(event)) {
    return "Live incident stream is connected. The AI agent updates will appear here as the investigation runs.";
  }

  const payload = asRecord(event.payload);
  const directMessage = pickString(payload, ["thought", "message", "summary", "description", "reasoning", "analysis"]);

  if (directMessage) {
    return directMessage;
  }

  const node = event.node_name || event.event_type || "";
  const normalized = node.toLowerCase();

  if (normalized.includes("log")) return "Agent is checking service logs for fresh error patterns.";
  if (normalized.includes("metric")) return "Agent is comparing metrics against normal production behavior.";
  if (normalized.includes("deployment")) return "Agent is reviewing recent deployment history.";
  if (normalized.includes("rollback")) return "Agent is preparing a rollback recommendation.";
  if (normalized.includes("restart")) return "Agent is evaluating whether a service restart is needed.";
  if (normalized.includes("approval")) return "Agent is waiting for human approval before continuing.";
  if (event.status === "success") return "Step completed successfully.";
  if (event.status === "failed") return "Step failed and needs attention.";
  if (event.status === "running") return "Agent is actively working on this step.";

  return "Agent recorded a workflow update.";
}

function getPayloadHighlights(event: TraceEvent) {
  if (isSubscriptionAck(event)) return [];

  const record = asRecord(event.payload);
  if (!record) return [];

  const pairs: Array<[string, unknown]> = [
    ["action", record.action_type || record.action],
    ["target", record.target || record.service || record.service_name],
    ["risk", record.risk_level],
    ["root", record.root_cause],
    ["error", record.error],
  ];

  return pairs
    .filter(([, value]) => value !== undefined && value !== null && value !== "")
    .slice(0, 3)
    .map(([label, value]) => `${label}: ${formatValue(value)}`);
}

function getEventLabel(event: TraceEvent) {
  if (isSubscriptionAck(event)) return "Live stream connected";
  return event.node_name || event.event_type;
}

function getStatusLabel(event: TraceEvent) {
  if (isSubscriptionAck(event)) return "connected";
  return event.status;
}

function shouldShowRawPayload(event: TraceEvent) {
  if (isSubscriptionAck(event)) return false;
  return event.payload !== null && event.payload !== undefined;
}

function isSubscriptionAck(event: TraceEvent) {
  const payload = asRecord(event.payload);
  const message = typeof payload?.message === "string" ? payload.message.toLowerCase() : "";

  return event.status === "ok" && message.includes("subscribed to incident");
}

function pickString(record: Record<string, unknown> | null, keys: string[]) {
  if (!record) return null;

  for (const key of keys) {
    const value = record[key];
    if (typeof value === "string" && value.trim()) {
      return value;
    }
  }

  return null;
}

function asRecord(value: unknown): Record<string, unknown> | null {
  if (typeof value === "object" && value !== null && !Array.isArray(value)) {
    return value as Record<string, unknown>;
  }

  return null;
}

function formatValue(value: unknown) {
  if (Array.isArray(value)) return value.join(", ");
  if (typeof value === "object" && value !== null) return JSON.stringify(value);
  return String(value);
}

function stringifyPayload(payload: unknown) {
  return JSON.stringify(payload, null, 2) || "null";
}

function formatTime(timestamp: string) {
  const date = new Date(timestamp);
  if (Number.isNaN(date.getTime())) return "--:--";
  return date.toLocaleTimeString();
}
