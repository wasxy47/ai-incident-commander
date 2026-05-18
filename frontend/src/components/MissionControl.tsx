"use client";

import { useState } from "react";
import { Activity, AlertTriangle, Bot, RadioTower, ShieldAlert, SlidersHorizontal, Trash2 } from "lucide-react";
import { FailureInjectionPanel } from "@/components/FailureInjectionPanel";
import { IncidentList } from "@/components/IncidentList";
import { ToolInjector } from "@/components/ToolInjector";
import { API_URL } from "@/lib/constants";

type Mode = "simulation" | "advanced";

const MODES: Array<{
  id: Mode;
  label: string;
  icon: typeof RadioTower;
}> = [
  { id: "simulation", label: "Simulation Mode", icon: RadioTower },
  { id: "advanced", label: "Advanced Chaos", icon: SlidersHorizontal },
];

export function MissionControl() {
  const [mode, setMode] = useState<Mode>("simulation");
  const [clearing, setClearing] = useState(false);

  const handleClearIncidents = async () => {
    if (!window.confirm("Are you sure you want to clear all incidents?")) return;
    setClearing(true);
    try {
      await fetch(`${API_URL}/api/v1/incidents/all`, { method: "DELETE" });
      // The IncidentList component auto-refreshes every 5s, 
      // but to feel instant we can just let it pull the empty state next tick
    } catch (e) {
      console.error(e);
    } finally {
      setClearing(false);
    }
  };

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8 pb-12">
      <section className="relative overflow-hidden border-b border-border/60 pb-8 pt-4">
        <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr] lg:items-end">
          <div className="flex flex-col gap-5">
            <div className="flex w-fit items-center gap-2 rounded-md border border-primary/30 bg-primary/10 px-3 py-1 text-sm font-medium text-primary">
              <ShieldAlert size={16} />
              <span>AI SRE Simulator</span>
            </div>
            <div className="flex flex-col gap-3">
              <h1 className="max-w-3xl text-4xl font-bold tracking-tight text-foreground md:text-6xl">
                SentinelOps Mission Control
              </h1>
              <p className="max-w-2xl text-base leading-7 text-muted-foreground md:text-lg">
                Choose a production failure, launch the agent workflow, and watch the incident response unfold.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <StatusTile icon={Bot} label="Agent" value="Online" tone="text-emerald-400" />
            <StatusTile icon={Activity} label="Runbook" value="Armed" tone="text-cyan-300" />
            <StatusTile icon={AlertTriangle} label="Mode" value={mode === "simulation" ? "Guided" : "Chaos"} tone="text-amber-300" />
          </div>
        </div>
      </section>

      <div className="flex flex-wrap items-center gap-2 rounded-lg border border-border/60 bg-card/70 p-1 backdrop-blur">
        {MODES.map((item) => {
          const Icon = item.icon;
          const active = mode === item.id;

          return (
            <button
              key={item.id}
              onClick={() => setMode(item.id)}
              className={`flex h-10 flex-1 items-center justify-center gap-2 rounded-md px-4 text-sm font-semibold transition-colors sm:flex-none ${
                active
                  ? "bg-primary text-primary-foreground shadow-[0_0_20px_rgba(34,211,238,0.18)]"
                  : "text-muted-foreground hover:bg-muted/70 hover:text-foreground"
              }`}
            >
              <Icon size={16} />
              {item.label}
            </button>
          );
        })}
      </div>

      {mode === "simulation" ? (
        <div className="grid gap-6 lg:grid-cols-[1.4fr_0.9fr]">
          <section className="flex flex-col gap-4">
            <StepHeader step="1" title="Start Simulation" accent="text-primary" />
            <FailureInjectionPanel />
          </section>

          <section className="flex flex-col gap-4">
            <div className="flex items-center justify-between">
              <StepHeader step="2" title="Monitor Incidents" accent="text-emerald-400" />
              <button
                onClick={handleClearIncidents}
                disabled={clearing}
                className="flex items-center gap-1.5 rounded-md border border-destructive/30 bg-destructive/10 px-3 py-1.5 text-xs font-semibold text-destructive transition-colors hover:bg-destructive/20 active:scale-95 disabled:opacity-50"
              >
                <Trash2 size={14} />
                Clear All
              </button>
            </div>
            <IncidentList compact />
          </section>
        </div>
      ) : (
        <section className="flex flex-col gap-4">
          <StepHeader step="3" title="Advanced Chaos Mode" accent="text-destructive" />
          <ToolInjector />
        </section>
      )}
    </div>
  );
}

function StepHeader({ step, title, accent }: { step: string; title: string; accent: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className={`flex h-8 w-8 items-center justify-center rounded-md border border-current/30 bg-current/10 text-sm font-bold ${accent}`}>
        {step}
      </div>
      <h2 className="text-xl font-semibold tracking-tight">{title}</h2>
    </div>
  );
}

function StatusTile({
  icon: Icon,
  label,
  value,
  tone,
}: {
  icon: typeof Bot;
  label: string;
  value: string;
  tone: string;
}) {
  return (
    <div className="rounded-lg border border-border/60 bg-card/70 p-3 backdrop-blur">
      <div className={`mb-3 flex h-8 w-8 items-center justify-center rounded-md border border-current/30 bg-current/10 ${tone}`}>
        <Icon size={16} />
      </div>
      <div className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">{label}</div>
      <div className="mt-1 truncate text-sm font-bold text-foreground">{value}</div>
    </div>
  );
}
