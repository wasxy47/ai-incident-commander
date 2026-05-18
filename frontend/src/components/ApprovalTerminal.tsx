"use client";

import { useState } from "react";
import { ShieldAlert, Check, X, Loader2 } from "lucide-react";
import { API_URL } from "@/lib/constants";

interface ApprovalTerminalProps {
  incidentId: string;
  payload: unknown;
  onDecided: () => void;
}

export function ApprovalTerminal({ incidentId, payload, onDecided }: ApprovalTerminalProps) {
  const [submitting, setSubmitting] = useState(false);

  const handleDecision = async (decision: "approved" | "rejected") => {
    setSubmitting(true);
    try {
      await fetch(`${API_URL}/api/v1/workflow/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          incident_id: incidentId,
          decision: decision
        })
      });
      onDecided();
    } catch (err) {
      console.error("Failed to submit approval", err);
    } finally {
      setSubmitting(false);
    }
  };

  if (!payload) return null;
  const approval = asApprovalPayload(payload);

  return (
    <div className="animate-in slide-in-from-bottom-4 rounded-lg border border-destructive/50 bg-destructive/10 p-6 shadow-[0_0_15px_rgba(220,38,38,0.2)]">
      <div className="flex items-center gap-3 mb-4">
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-destructive/20 text-destructive animate-pulse">
          <ShieldAlert size={20} />
        </div>
        <div>
          <h3 className="text-lg font-bold text-destructive">Human Approval Required</h3>
          <p className="text-sm text-destructive/80">The agent proposes a destructive action.</p>
        </div>
      </div>

      <div className="rounded-md bg-black/40 border border-destructive/20 p-4 mb-6 font-mono text-sm">
        <div className="grid grid-cols-3 gap-2">
          <span className="text-muted-foreground">Action Type:</span>
          <span className="col-span-2 text-foreground font-semibold">{approval.action_type || "restart"}</span>
          
          <span className="text-muted-foreground">Target:</span>
          <span className="col-span-2 text-foreground font-semibold">{approval.target || "system"}</span>
          
          <span className="text-muted-foreground">Risk Level:</span>
          <span className="col-span-2 text-orange-500 font-semibold">{approval.risk_level || "high"}</span>
          
          <span className="text-muted-foreground">Description:</span>
          <span className="col-span-2 text-foreground">{approval.description || "Take action to resolve the incident"}</span>
        </div>
      </div>

      <div className="flex gap-4">
        <button
          onClick={() => handleDecision("rejected")}
          disabled={submitting}
          className="flex-1 flex items-center justify-center gap-2 rounded-lg border border-border bg-card px-4 py-2 font-semibold text-foreground hover:bg-muted disabled:opacity-50 transition-colors"
        >
          {submitting ? <Loader2 size={16} className="animate-spin" /> : <X size={16} />}
          Reject Action
        </button>
        <button
          onClick={() => handleDecision("approved")}
          disabled={submitting}
          className="flex-1 flex items-center justify-center gap-2 rounded-lg bg-destructive px-4 py-2 font-semibold text-destructive-foreground hover:bg-destructive/90 disabled:opacity-50 transition-colors"
        >
          {submitting ? <Loader2 size={16} className="animate-spin" /> : <Check size={16} />}
          Approve Action
        </button>
      </div>
    </div>
  );
}

function asApprovalPayload(payload: unknown) {
  if (typeof payload === "object" && payload !== null) {
    return payload as {
      action_type?: string;
      target?: string;
      risk_level?: string;
      description?: string;
    };
  }

  return {};
}
