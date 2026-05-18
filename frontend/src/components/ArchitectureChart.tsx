"use client";

import { Database, LayoutTemplate, Network, Activity, Workflow, ShieldAlert, Cpu } from "lucide-react";

interface ArchitectureNodeProps {
  title: string;
  subtitle: string;
  icon: React.ElementType;
  color: string;
  bgColor: string;
  borderColor: string;
  glowColor: string;
  defaultGlow?: boolean;
}

export function ArchitectureChart() {
  return (
    <div className="mx-auto w-full max-w-6xl mt-16 mb-16">
      <div className="flex items-center gap-3 mb-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-500/20 text-emerald-400">
          <Network size={24} />
        </div>
        <h2 className="text-3xl font-bold tracking-tight text-foreground">
          How It Works Under the Hood
        </h2>
      </div>
      <p className="text-muted-foreground mb-10 max-w-3xl">
        SentinelOps uses a sophisticated, autonomous AI workflow to analyze incidents. The diagram below illustrates how data flows from the frontend down to the LLM and databases.{" "}
        <span className="text-primary/70">Hover over any box to highlight it.</span>
      </p>

      {/* Architecture Diagram Container */}
      <div className="relative rounded-xl border border-border/50 bg-background/30 p-8 lg:p-12 backdrop-blur shadow-2xl overflow-hidden">

        {/* Background ambient glow */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-primary/5 blur-[120px] rounded-full pointer-events-none" />

        <div className="relative grid grid-cols-1 md:grid-cols-3 gap-8 md:gap-4 items-center">

          {/* Layer 1: Frontend */}
          <div className="flex flex-col gap-4 relative z-10">
            <div className="text-center mb-2">
              <span className="text-xs font-bold uppercase tracking-widest text-muted-foreground">User Interface</span>
            </div>
            <ArchitectureNode
              title="Next.js Frontend"
              subtitle="Mission Control Dashboard"
              icon={LayoutTemplate}
              color="text-blue-400"
              bgColor="bg-blue-500/10"
              borderColor="border-blue-500/30"
              glowColor="hover:shadow-[0_0_28px_4px_rgba(96,165,250,0.35)] hover:border-blue-400/70"
            />
            <div className="h-8 md:hidden border-l-2 border-dashed border-muted-foreground/30 mx-auto" />
          </div>

          {/* Connector: Frontend → Backend */}
          <div className="hidden md:flex flex-col items-center justify-center relative z-0">
            <div className="w-full h-0.5 bg-gradient-to-r from-blue-500/30 via-primary/50 to-primary/30 relative">
              <div className="absolute top-1/2 left-1/2 -translate-y-1/2 -translate-x-1/2 bg-background px-2 text-[10px] text-muted-foreground font-mono whitespace-nowrap">
                WebSockets / REST
              </div>
            </div>
          </div>

          {/* Layer 2: API & Engine */}
          <div className="flex flex-col gap-4 relative z-10">
            <div className="text-center mb-2">
              <span className="text-xs font-bold uppercase tracking-widest text-muted-foreground">Orchestration</span>
            </div>
            <ArchitectureNode
              title="FastAPI Server"
              subtitle="Python Backend"
              icon={Activity}
              color="text-emerald-400"
              bgColor="bg-emerald-500/10"
              borderColor="border-emerald-500/30"
              glowColor="hover:shadow-[0_0_28px_4px_rgba(52,211,153,0.35)] hover:border-emerald-400/70"
            />
            <div className="flex justify-center my-1">
              <div className="w-0.5 h-6 bg-gradient-to-b from-emerald-500/30 to-primary/30" />
            </div>
            <ArchitectureNode
              title="LangGraph Agent"
              subtitle="Autonomous AI State Machine"
              icon={Workflow}
              color="text-cyan-300"
              bgColor="bg-primary/10"
              borderColor="border-primary/40"
              glowColor="hover:shadow-[0_0_32px_6px_rgba(34,211,238,0.45)] hover:border-cyan-400/80"
              defaultGlow
            />
            <div className="h-8 md:hidden border-l-2 border-dashed border-muted-foreground/30 mx-auto" />
          </div>

          {/* Connector: Backend → Persistence */}
          <div className="hidden md:flex flex-col items-center justify-center relative z-0">
            <div className="w-full h-0.5 bg-gradient-to-r from-primary/30 via-purple-500/50 to-purple-500/30 relative">
              <div className="absolute top-1/2 left-1/2 -translate-y-1/2 -translate-x-1/2 bg-background px-2 text-[10px] text-muted-foreground font-mono whitespace-nowrap">
                Tool Calls / Memory
              </div>
            </div>
          </div>

          {/* Layer 3: Persistence & Tools */}
          <div className="flex flex-col gap-4 relative z-10">
            <div className="text-center mb-2">
              <span className="text-xs font-bold uppercase tracking-widest text-muted-foreground">
                Persistence &amp; Tools
              </span>
            </div>
            <ArchitectureNode
              title="Redis + Postgres"
              subtitle="Short/Long-term Memory"
              icon={Database}
              color="text-purple-400"
              bgColor="bg-purple-500/10"
              borderColor="border-purple-500/30"
              glowColor="hover:shadow-[0_0_28px_4px_rgba(168,85,247,0.35)] hover:border-purple-400/70"
            />
            <div className="flex justify-center my-1">
              <div className="w-0.5 h-6 bg-gradient-to-b from-purple-500/30 to-amber-500/30" />
            </div>
            <ArchitectureNode
              title="Chaos Injector"
              subtitle="Simulated Telemetry Tools"
              icon={ShieldAlert}
              color="text-amber-400"
              bgColor="bg-amber-500/10"
              borderColor="border-amber-500/30"
              glowColor="hover:shadow-[0_0_28px_4px_rgba(251,191,36,0.35)] hover:border-amber-400/70"
            />
          </div>

        </div>

        {/* Workflow step-by-step breakdown */}
        <div className="mt-12 pt-8 border-t border-border/40">
          <h4 className="text-sm font-semibold text-foreground mb-6 flex items-center gap-2">
            <Cpu size={16} className="text-muted-foreground" />
            AI SRE Reasoning Cycle (LangGraph)
          </h4>
          <div className="flex flex-wrap gap-2 md:gap-0 md:justify-between items-center text-sm">
            <StepBadge number="1" text="Triage" />
            <span className="text-muted-foreground hidden md:inline">→</span>
            <StepBadge number="2" text="Log Analysis" />
            <span className="text-muted-foreground hidden md:inline">→</span>
            <StepBadge number="3" text="Root Cause" />
            <span className="text-muted-foreground hidden md:inline">→</span>
            <StepBadge number="4" text="Human Approval" highlight />
            <span className="text-muted-foreground hidden md:inline">→</span>
            <StepBadge number="5" text="Resolution" />
          </div>
        </div>

      </div>
    </div>
  );
}

function ArchitectureNode({
  title,
  subtitle,
  icon: Icon,
  color,
  bgColor,
  borderColor,
  glowColor,
  defaultGlow = false,
}: ArchitectureNodeProps) {
  return (
    <div
      className={[
        "group relative flex items-center gap-4 rounded-xl border p-4 cursor-default",
        "transition-all duration-300",
        borderColor,
        bgColor,
        "hover:scale-[1.03]",
        glowColor,
        defaultGlow ? "shadow-[0_0_22px_3px_rgba(34,211,238,0.3)]" : "",
      ].join(" ")}
    >
      {/* Top shine line on hover */}
      <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-t-xl" />

      <div
        className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-background/50 border transition-colors duration-300 ${borderColor} ${color}`}
      >
        <Icon size={24} />
      </div>
      <div>
        <h3 className="font-bold text-foreground text-sm">{title}</h3>
        <p className="text-xs text-muted-foreground mt-0.5">{subtitle}</p>
      </div>
    </div>
  );
}

function StepBadge({
  number,
  text,
  highlight = false,
}: {
  number: string;
  text: string;
  highlight?: boolean;
}) {
  return (
    <div
      className={[
        "flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium transition-all hover:scale-105",
        highlight
          ? "border-red-500/50 bg-red-500/10 text-red-400 shadow-[0_0_12px_2px_rgba(239,68,68,0.25)]"
          : "border-border/60 bg-muted/30 text-foreground hover:border-primary/40 hover:shadow-[0_0_10px_2px_rgba(34,211,238,0.15)]",
      ].join(" ")}
    >
      <span
        className={`flex h-5 w-5 items-center justify-center rounded-full text-[10px] ${
          highlight ? "bg-red-500/20" : "bg-muted-foreground/20"
        }`}
      >
        {number}
      </span>
      {text}
    </div>
  );
}
