import { Activity, AlertTriangle, Database, Server } from "lucide-react";

interface Incident {
  id: string;
  title: string;
  description?: string;
  severity: string;
  status: string;
  created_at: string;
  affected_services?: string[];
}

export function IncidentHeader({ incident }: { incident: Incident }) {
  if (!incident) return null;

  return (
    <div className="flex flex-col gap-4 rounded-lg border border-border/50 bg-card p-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div className="flex min-w-0 items-center gap-3">
          <div
            className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-md ${
              incident.severity === "critical"
                ? "bg-destructive/20 text-destructive"
                : incident.severity === "high"
                  ? "bg-amber-300/20 text-amber-300"
                  : "bg-lime-300/20 text-lime-300"
            }`}
          >
            <AlertTriangle size={24} />
          </div>
          <div className="flex min-w-0 flex-col">
            <h1 className="truncate text-2xl font-bold tracking-tight">{incident.title}</h1>
            <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
              <span className="font-semibold uppercase tracking-wider">ID: {incident.id}</span>
              <span>/</span>
              <span>{new Date(incident.created_at).toLocaleString()}</span>
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-1 md:items-end">
          <span className="text-xs uppercase tracking-widest text-muted-foreground">Status</span>
          <span className="w-fit rounded-md border border-primary/30 bg-primary/10 px-3 py-1 text-sm font-semibold uppercase tracking-widest text-primary">
            {incident.status}
          </span>
        </div>
      </div>

      {incident.description && <p className="text-muted-foreground">{incident.description}</p>}

      <div className="mt-2 flex flex-wrap gap-2">
        {incident.affected_services?.map((svc) => (
          <div
            key={svc}
            className="flex items-center gap-1.5 rounded-md border border-border/50 bg-muted/30 px-2 py-1 text-xs text-foreground"
          >
            {svc.includes("db") ? (
              <Database size={12} className="text-muted-foreground" />
            ) : svc.includes("api") ? (
              <Activity size={12} className="text-muted-foreground" />
            ) : (
              <Server size={12} className="text-muted-foreground" />
            )}
            {svc}
          </div>
        ))}
      </div>
    </div>
  );
}
