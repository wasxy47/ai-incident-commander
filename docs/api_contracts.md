# SentinelOps — API Contracts

> All endpoints are prefixed with `/api/v1`.

---

## Incident APIs

### `GET /incidents`
List all incidents, sorted by created_at desc.

**Response** `200`
```json
{
  "incidents": [
    {
      "id": "uuid",
      "title": "Auth service latency spike",
      "severity": "critical",
      "status": "active",
      "affected_services": ["auth-service", "api-gateway"],
      "created_at": "2024-01-15T10:30:00Z",
      "workflow_status": "running"
    }
  ],
  "total": 1
}
```

### `POST /incidents`
Create a new incident and optionally start the workflow.

**Body**
```json
{
  "title": "string",
  "description": "string",
  "severity": "critical | high | medium | low",
  "affected_services": ["string"],
  "auto_start": true
}
```

### `GET /incidents/{id}`
Get full incident details including latest state.

### `GET /incidents/{id}/timeline`
Get chronological event log for an incident.

**Response** — list of `incident_events` ordered by `created_at`.

---

## Workflow APIs

### `POST /workflow/start`
Start LangGraph investigation for an existing incident.
```json
{ "incident_id": "uuid" }
```

### `POST /workflow/pause`
Pause a running workflow.
```json
{ "incident_id": "uuid" }
```

### `POST /workflow/resume`
Resume a paused workflow (without approval decision).
```json
{ "incident_id": "uuid" }
```

### `GET /workflow/status/{incident_id}`
Get current workflow state from Redis cache.

### `POST /workflow/approve/{incident_id}`
Approve a pending HITL action — resumes workflow with `Command(resume="approved")`.
```json
{ "decision": "approved | rejected", "operator_note": "optional string" }
```

---

## Simulation APIs

### `POST /simulate/trigger`
Trigger a pre-built incident scenario.
```json
{
  "scenario": "db_outage | memory_leak | api_cascade | deployment_failure | cpu_spike",
  "severity": "critical | high | medium | low"
}
```

### `POST /simulate/inject`
Inject a failure condition into a specific tool.
```json
{
  "tool_name": "fetch_metrics_tool",
  "failure_type": "timeout | corrupt_data | unavailable",
  "probability": 1.0
}
```

### `DELETE /simulate/inject/{tool_name}`
Remove a failure injection.

### `GET /simulate/scenarios`
List all available pre-built incident scenarios.

---

## Memory APIs

### `GET /memory/active`
Get active short-term memory from Redis for all running incidents.

### `GET /memory/history`
Get paginated long-term incident history from PostgreSQL.

### `GET /memory/search?q={query}&services={s1,s2}`
Search historical memory entries.

---

## System APIs

### `GET /health`
Full health check with service pings.

### `GET /health/ping`
Lightweight liveness probe.

---

## WebSocket

### `WS /ws/traces/{incident_id}`

Real-time bidirectional stream of agent execution events.

**Server → Client events:**
```typescript
interface WSEvent {
  type: "node_started" | "node_completed" | "tool_called" | "tool_result" |
        "tool_failed" | "retry_attempt" | "approval_required" | "state_updated" |
        "incident_resolved" | "error";
  incident_id: string;
  timestamp: string;
  payload: Record<string, unknown>;
}
```

**Client → Server messages:**
```typescript
interface WSMessage {
  type: "ping" | "approve_action" | "reject_action" | "inject_failure";
  payload: Record<string, unknown>;
}
```
