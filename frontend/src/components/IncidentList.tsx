"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { AlertCircle, ArrowRight, Clock, Trash2, Loader2 } from "lucide-react";

interface Incident {
  id: string;
  title: string;
  severity: string;
  status: string;
  created_at: string;
}

import { API_URL } from "@/lib/constants";

export function IncidentList({ compact = false }: { compact?: boolean }) {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [clearing, setClearing] = useState(false);

  // In Phase 7, this will be replaced by WebSocket updates
  const fetchIncidents = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/v1/incidents`);
      if (res.ok) {
        const data = await res.json();
        setIncidents(data.incidents || []);
      }
    } catch (error) {
      console.error("Failed to fetch incidents:", error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const firstFetch = window.setTimeout(fetchIncidents, 0);
    const interval = window.setInterval(fetchIncidents, 5000);

    return () => {
      window.clearTimeout(firstFetch);
      window.clearInterval(interval);
    };
  }, [fetchIncidents]);

  const handleClearAll = async () => {
    if (!window.confirm("Are you sure you want to clear all incidents? This cannot be undone.")) return;
    
    setClearing(true);
    try {
      const res = await fetch(`${API_URL}/api/v1/incidents/all`, { method: "DELETE" });
      if (res.ok) {
        setIncidents([]);
      }
    } catch (error) {
      console.error("Failed to clear incidents:", error);
    } finally {
      setClearing(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case "critical": return "text-destructive border-destructive/30 bg-destructive/10";
      case "high": return "text-orange-500 border-orange-500/30 bg-orange-500/10";
      case "medium": return "text-yellow-500 border-yellow-500/30 bg-yellow-500/10";
      case "low": return "text-blue-500 border-blue-500/30 bg-blue-500/10";
      default: return "text-muted-foreground border-border/50 bg-muted/50";
    }
  };

  if (loading) {
    return (
      <div className="flex h-48 animate-pulse items-center justify-center rounded-lg border border-border/50 bg-card">
        <span className="text-muted-foreground">Loading incidents...</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      {!compact && (
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold tracking-tight flex items-center gap-2">
            <AlertCircle className="text-primary" size={20} />
            Active Incidents
          </h2>
          {incidents.length > 0 && (
            <button
              onClick={handleClearAll}
              disabled={clearing}
              className="flex items-center gap-1.5 rounded-md border border-destructive/30 bg-destructive/10 px-3 py-1.5 text-xs font-semibold text-destructive transition-colors hover:bg-destructive/20 hover:text-red-400 disabled:opacity-50"
            >
              {clearing ? <Loader2 size={14} className="animate-spin" /> : <Trash2 size={14} />}
              Clear All
            </button>
          )}
        </div>
      )}

      {incidents.length === 0 ? (
        <div className="flex h-48 flex-col items-center justify-center rounded-lg border border-dashed border-border/50 bg-card/50 text-muted-foreground">
          <AlertCircle size={32} className="mb-2 opacity-50" />
          <p>No active incidents.</p>
          <p className="text-sm">Systems are nominal.</p>
        </div>
      ) : (
        <div className="grid gap-3">
          {incidents.map((incident) => (
            <Link 
              key={incident.id} 
              href={`/incidents/${incident.id}`}
              className="group relative overflow-hidden rounded-lg border border-border/50 bg-card/80 p-4 transition-all hover:border-primary/50 hover:bg-card"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-primary/5 to-transparent opacity-0 transition-opacity group-hover:opacity-100" />
              
              <div className="relative flex items-center justify-between gap-3">
                <div className="flex min-w-0 flex-col gap-1">
                  <div className="flex items-center gap-2">
                    <span className={`px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded border ${getSeverityColor(incident.severity)}`}>
                      {incident.severity}
                    </span>
                    <span className="text-sm font-medium text-muted-foreground uppercase tracking-widest">
                      {incident.status}
                    </span>
                  </div>
                  <h3 className="truncate text-base font-bold text-foreground">
                    {incident.title}
                  </h3>
                  <div className="flex items-center gap-1 text-xs text-muted-foreground mt-1">
                    <Clock size={12} />
                    <span>{new Date(incident.created_at).toLocaleString()}</span>
                  </div>
                </div>
                
                <div className="flex items-center justify-center h-10 w-10 rounded-full bg-primary/10 text-primary opacity-0 transition-all group-hover:opacity-100 group-hover:translate-x-0 -translate-x-4">
                  <ArrowRight size={18} />
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
