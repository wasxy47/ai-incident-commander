"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Cpu, Database, Loader2, MemoryStick, ServerCrash, ShieldAlert, Zap } from "lucide-react";
import { API_URL } from "@/lib/constants";

const SCENARIOS = [
  {
    id: "db_outage",
    name: "Database Outage",
    desc: "Connection drops and latency spikes",
    meta: "Postgres cluster",
    icon: Database,
    tone: "text-amber-300",
    bg: "bg-amber-300/10",
    border: "border-amber-300/30",
  },
  {
    id: "api_cascade",
    name: "API Cascade",
    desc: "Upstream 503s and cascading timeouts",
    meta: "Public API",
    icon: ServerCrash,
    tone: "text-rose-300",
    bg: "bg-rose-300/10",
    border: "border-rose-300/30",
  },
  {
    id: "memory_leak",
    name: "Memory Leak",
    desc: "OOM pressure with GC thrashing",
    meta: "Worker fleet",
    icon: MemoryStick,
    tone: "text-fuchsia-300",
    bg: "bg-fuchsia-300/10",
    border: "border-fuchsia-300/30",
  },
  {
    id: "cpu_spike",
    name: "CPU Spike",
    desc: "Sustained 99% utilization",
    meta: "Core services",
    icon: Cpu,
    tone: "text-lime-300",
    bg: "bg-lime-300/10",
    border: "border-lime-300/30",
  },
  {
    id: "deployment_failure",
    name: "Bad Rollout",
    desc: "Faulty release requiring rollback",
    meta: "Deploy pipeline",
    icon: ShieldAlert,
    tone: "text-cyan-300",
    bg: "bg-cyan-300/10",
    border: "border-cyan-300/30",
  },
];

export function FailureInjectionPanel() {
  const [triggering, setTriggering] = useState<string | null>(null);
  const [notice, setNotice] = useState<{ type: "success" | "error"; message: string } | null>(null);

  const triggerScenario = async (scenarioId: string) => {
    setTriggering(scenarioId);
    setNotice(null);
    try {
      // 1. Trigger the scenario (this creates the incident in the DB)
      const simRes = await fetch(`${API_URL}/api/v1/simulate/trigger`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario: scenarioId, severity: "high" })
      });
      const simData = await simRes.json();

      if (!simRes.ok) {
        throw new Error(simData.detail || "Failed to trigger scenario");
      }
      
      // 2. Start the workflow using the returned incident_id
      if (simData.incident_id) {
        await fetch(`${API_URL}/api/v1/workflow/start`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ incident_id: simData.incident_id })
        });
      }
      setNotice({ type: "success", message: "Incident created. Agent workflow is starting." });
    } catch (error) {
      console.error("Failed to trigger scenario:", error);
      setNotice({ type: "error", message: "Could not launch the simulation. Check backend connection." });
    } finally {
      setTriggering(null);
    }
  };

  return (
    <div className="flex flex-col gap-3">
      {notice && (
        <div
          className={`rounded-lg border px-4 py-3 text-sm ${
            notice.type === "success"
              ? "border-emerald-300/30 bg-emerald-300/10 text-emerald-200"
              : "border-rose-300/30 bg-rose-300/10 text-rose-200"
          }`}
        >
          {notice.message}
        </div>
      )}

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
        {SCENARIOS.map((scenario, index) => {
          const Icon = scenario.icon;
          const isTriggering = triggering === scenario.id;

          return (
            <motion.button
              key={scenario.id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.25, delay: index * 0.04 }}
              onClick={() => triggerScenario(scenario.id)}
              disabled={triggering !== null}
              className={`group relative flex min-h-44 flex-col justify-between overflow-hidden rounded-lg border ${scenario.border} bg-card/70 p-5 text-left backdrop-blur transition-colors hover:bg-card disabled:cursor-not-allowed disabled:opacity-60`}
            >
              <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/30 to-transparent opacity-60" />

              <div className="flex flex-col gap-4">
                <div className="flex items-start justify-between gap-3">
                  <div className={`flex h-11 w-11 items-center justify-center rounded-md border border-current/30 ${scenario.bg} ${scenario.tone}`}>
                    <Icon size={22} />
                  </div>
                  <span className="rounded-md border border-border/60 bg-background/50 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                    {scenario.meta}
                  </span>
                </div>

                <div className="flex flex-col gap-1">
                  <h3 className="text-lg font-semibold tracking-tight text-foreground">{scenario.name}</h3>
                  <p className="text-sm leading-6 text-muted-foreground">{scenario.desc}</p>
                </div>
              </div>

              <div className={`mt-5 flex h-10 items-center justify-center gap-2 rounded-md ${scenario.bg} ${scenario.tone} font-semibold transition-transform group-hover:translate-y-[-1px]`}>
                {isTriggering ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    Injecting Anomaly...
                  </>
                ) : (
                  <>
                    <Zap size={18} />
                    Trigger Outage
                  </>
                )}
              </div>
            </motion.button>
          );
        })}
      </div>
    </div>
  );
}
