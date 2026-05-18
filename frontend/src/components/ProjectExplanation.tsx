"use client";

import { Info, Cpu, ServerCrash, UserCheck } from "lucide-react";

export function ProjectExplanation() {
  return (
    <div className="mx-auto w-full max-w-6xl mb-12">
      <div className="rounded-xl border border-primary/20 bg-card/40 p-6 backdrop-blur-md shadow-[0_0_30px_rgba(0,0,0,0.3)]">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/20 text-primary">
            <Info size={24} />
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-foreground">
            What is SentinelOps?
          </h2>
        </div>

        <p className="text-muted-foreground mb-6 leading-relaxed text-base">
          SentinelOps is an <strong>Autonomous AI Incident Commander</strong>. Imagine a server crashes in a production environment. Normally, a human Site Reliability Engineer (SRE) has to wake up, look at logs, check metrics, and figure out what went wrong. This project replaces that human with an AI agent.
        </p>

        <div className="grid gap-4 md:grid-cols-3">
          <FeatureCard 
            icon={ServerCrash}
            title="1. Trigger an Incident"
            description="You start by simulating a failure (like a Database Outage or Memory Leak). This sends fake logs and metrics to the system."
          />
          <FeatureCard 
            icon={Cpu}
            title="2. AI Investigates"
            description="The LangGraph AI agent automatically analyzes the error, finds the root cause, and decides on a mitigation strategy."
          />
          <FeatureCard 
            icon={UserCheck}
            title="3. Human Approval"
            description="Before doing anything dangerous (like rolling back code), the AI pauses and asks YOU for permission to proceed."
          />
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ icon: Icon, title, description }: { icon: any, title: string, description: string }) {
  return (
    <div className="flex flex-col gap-3 rounded-lg border border-border/50 bg-background/50 p-4 transition-all hover:bg-muted/50 hover:border-primary/40">
      <div className="flex h-8 w-8 items-center justify-center rounded-md bg-secondary text-secondary-foreground">
        <Icon size={16} />
      </div>
      <h3 className="font-semibold text-foreground">{title}</h3>
      <p className="text-sm text-muted-foreground leading-snug">{description}</p>
    </div>
  );
}
