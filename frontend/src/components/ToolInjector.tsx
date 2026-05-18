"use client";

import { useCallback, useEffect, useState } from "react";
import { AlertTriangle, Loader2, Power, SlidersHorizontal, X } from "lucide-react";
import { API_URL } from "@/lib/constants";

interface Injection {
  failure_type: string;
  probability: number;
  injected_at: string;
}

const TOOLS = [
  "fetch_logs_tool",
  "fetch_metrics_tool",
  "deployment_history_tool",
  "rollback_tool",
  "restart_service_tool"
];

const FAILURE_TYPES = ["timeout", "corrupt_data", "unavailable"];

export function ToolInjector() {
  const [injections, setInjections] = useState<Record<string, Injection>>({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState<string | null>(null);

  // Form states
  const [selectedTool, setSelectedTool] = useState(TOOLS[0]);
  const [selectedType, setSelectedType] = useState(FAILURE_TYPES[0]);
  const [probability, setProbability] = useState("0.5");

  const fetchInjections = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/v1/simulate/inject`);
      if (res.ok) {
        const data = await res.json();
        setInjections(data.active_injections || {});
      }
    } catch (err) {
      console.error("Failed to fetch injections", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const firstFetch = window.setTimeout(fetchInjections, 0);
    const interval = window.setInterval(fetchInjections, 3000);

    return () => {
      window.clearTimeout(firstFetch);
      window.clearInterval(interval);
    };
  }, [fetchInjections]);

  const handleInject = async () => {
    setSubmitting("add");
    try {
      await fetch(`${API_URL}/api/v1/simulate/inject`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tool_name: selectedTool,
          failure_type: selectedType,
          probability: parseFloat(probability)
        })
      });
      await fetchInjections();
    } catch (err) {
      console.error("Failed to inject", err);
    } finally {
      setSubmitting(null);
    }
  };

  const handleClear = async (toolName: string) => {
    setSubmitting(toolName);
    try {
      await fetch(`${API_URL}/api/v1/simulate/inject/${toolName}`, {
        method: "DELETE"
      });
      await fetchInjections();
    } catch (err) {
      console.error("Failed to clear", err);
    } finally {
      setSubmitting(null);
    }
  };

  return (
    <div className="grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
      <div className="flex flex-col gap-5 rounded-lg border border-destructive/30 bg-card/80 p-5 shadow-sm backdrop-blur">
        <div className="flex items-start justify-between gap-4 border-b border-border/50 pb-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-md border border-destructive/30 bg-destructive/10 text-destructive">
              <SlidersHorizontal size={20} />
            </div>
            <div>
              <h2 className="text-lg font-semibold tracking-tight">Tool Failure Injection</h2>
              <p className="text-sm text-muted-foreground">Stress one agent tool at a controlled probability.</p>
            </div>
          </div>
          <AlertTriangle className="mt-2 text-destructive" size={18} />
        </div>

        <div className="flex flex-col gap-4">
          <div className="grid gap-3 sm:grid-cols-2">
          <div className="flex flex-col gap-1">
            <label className="text-xs text-muted-foreground">Target Tool</label>
            <select 
              className="h-10 rounded-md border border-border bg-background px-3 text-sm"
              value={selectedTool}
              onChange={(e) => setSelectedTool(e.target.value)}
            >
              {TOOLS.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="flex flex-col gap-1">
            <label className="text-xs text-muted-foreground">Failure Type</label>
            <select 
              className="h-10 rounded-md border border-border bg-background px-3 text-sm"
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
            >
              {FAILURE_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
        </div>
        
          <div className="grid gap-3 sm:grid-cols-[1fr_auto] sm:items-end">
            <div className="flex flex-col gap-2">
              <div className="flex items-center justify-between">
                <label className="text-xs text-muted-foreground">Probability</label>
                <span className="rounded-md border border-destructive/30 bg-destructive/10 px-2 py-1 text-xs font-semibold text-destructive">
                  {(parseFloat(probability) * 100).toFixed(0)}%
                </span>
              </div>
            <input 
              type="range" 
              min="0.1" 
              max="1.0" 
              step="0.1" 
              value={probability}
              onChange={(e) => setProbability(e.target.value)}
              className="w-full accent-destructive" 
            />
          </div>
          <button 
            onClick={handleInject}
            disabled={submitting === "add"}
              className="flex h-10 items-center justify-center gap-2 rounded-md bg-destructive px-4 text-sm font-semibold text-destructive-foreground transition-colors hover:bg-destructive/90 disabled:opacity-50"
          >
            {submitting === "add" ? <Loader2 size={14} className="animate-spin" /> : <Power size={14} />}
            Inject
          </button>
          </div>
        </div>
      </div>

      <div className="flex flex-col gap-3 rounded-lg border border-border/60 bg-card/70 p-5 backdrop-blur">
        <div className="flex items-center justify-between gap-3">
          <h3 className="text-sm font-semibold uppercase tracking-widest text-muted-foreground">Active Interferences</h3>
          <span className="rounded-md border border-border/60 bg-background/60 px-2 py-1 text-xs font-semibold text-foreground">
            {Object.keys(injections).length}
          </span>
        </div>
        
        {loading ? (
          <div className="flex justify-center p-4 text-muted-foreground"><Loader2 className="animate-spin" size={16}/></div>
        ) : Object.keys(injections).length === 0 ? (
          <div className="rounded-md border border-dashed border-border/50 p-5 text-center text-sm text-muted-foreground">
            No active tool failures.
          </div>
        ) : (
          Object.entries(injections).map(([tool, config]) => (
            <div key={tool} className="flex items-center justify-between rounded-md border border-destructive/30 bg-destructive/5 p-3">
              <div className="flex flex-col">
                <span className="text-xs font-mono font-bold text-destructive">{tool}</span>
                <span className="text-[10px] text-destructive/80">
                  {config.failure_type} @ {config.probability * 100}%
                </span>
              </div>
              <button 
                onClick={() => handleClear(tool)}
                disabled={submitting === tool}
                className="h-6 w-6 flex items-center justify-center rounded text-muted-foreground hover:bg-destructive/20 hover:text-destructive transition-colors"
              >
                {submitting === tool ? <Loader2 size={12} className="animate-spin" /> : <X size={14} />}
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
