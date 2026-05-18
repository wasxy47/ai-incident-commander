"use client";

import { useCallback, useState } from "react";
import { TraceStream } from "@/components/TraceStream";
import { ApprovalTerminal } from "@/components/ApprovalTerminal";

interface IncidentDashboardProps {
  incidentId: string;
}

export function IncidentDashboard({ incidentId }: IncidentDashboardProps) {
  const [pendingApprovalPayload, setPendingApprovalPayload] = useState<unknown | null>(null);

  const handlePendingApproval = useCallback((payload: unknown) => {
    // Expected payload could be from the websocket event when status="paused"
    if (payload) {
      setPendingApprovalPayload(payload);
    }
  }, []);

  const handleDecisionComplete = () => {
    setPendingApprovalPayload(null);
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <div className="flex flex-col gap-4 lg:col-span-2">
        {pendingApprovalPayload !== null && (
          <ApprovalTerminal 
            incidentId={incidentId} 
            payload={getApprovalPayload(pendingApprovalPayload)} 
            onDecided={handleDecisionComplete} 
          />
        )}
        <TraceStream incidentId={incidentId} onPendingApproval={handlePendingApproval} />
      </div>

      <div className="flex flex-col gap-4">
        <div className="flex min-h-[600px] flex-col rounded-lg border border-border/50 bg-card p-6">
          <h3 className="text-lg font-semibold border-b border-border/50 pb-3 mb-3">
            Investigation Context
          </h3>
          <p className="text-sm text-muted-foreground mb-4">
            The AI Incident Commander is autonomously investigating the issue. It will gather logs, analyze metrics, and propose a remediation action.
          </p>
          
          <div className="mt-auto rounded-lg border border-primary/20 bg-primary/5 p-4">
            <h4 className="text-sm font-medium text-primary mb-1">Human In The Loop</h4>
            <p className="text-xs text-muted-foreground">
              If the agent decides a destructive action is required (like restarting a service), execution will pause and request your approval here.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

function getApprovalPayload(payload: unknown) {
  if (typeof payload === "object" && payload !== null && "pending_approval" in payload) {
    return (payload as { pending_approval?: unknown }).pending_approval || payload;
  }

  return payload;
}
