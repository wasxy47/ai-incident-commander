# SentinelOps — System Architecture

> **Cinematic Autonomous AI Incident Commander for ShadowScale**

---

## System Overview

SentinelOps is a **stateful, event-driven AI incident response platform**. It uses LangGraph to orchestrate a multi-node agent workflow that investigates production incidents for the fictional SaaS company ShadowScale. The system simulates a realistic AI-powered operations platform with persistent memory, human-in-the-loop controls, and full observability.

---

## High-Level Architecture

```mermaid
graph TB
    subgraph Client["Browser Client"]
        UI["Next.js Dashboard<br/>(Vercel)"]
    end

    subgraph APIGateway["FastAPI Backend (Railway)"]
        REST["REST API<br/>/api/v1"]
        WS["WebSocket<br/>/ws/traces/{id}"]
        Lifespan["App Lifespan<br/>(Redis pool, LangSmith)"]
    end

    subgraph WorkflowEngine["LangGraph Workflow Engine"]
        Graph["Compiled StateGraph<br/>(PostgresSaver)"]
        Nodes["Workflow Nodes<br/>(triage → resolution)"]
        Tools["Tool Registry<br/>(7 async tools)"]
        SimEngine["Simulation Engine<br/>(realistic fake data)"]
    end

    subgraph Memory["Persistence Layer"]
        Redis["Upstash Redis<br/>(short-term state)"]
        Postgres["Supabase PostgreSQL<br/>(long-term memory + LG checkpoints)"]
    end

    subgraph Observability["Observability"]
        LangSmith["LangSmith<br/>(workflow traces)"]
    end

    UI <-->|HTTPS REST| REST
    UI <-->|WSS| WS
    REST --> Graph
    WS --> Graph
    Graph --> Nodes
    Nodes --> Tools
    Tools --> SimEngine
    Graph --> Redis
    Graph --> Postgres
    Graph -->|Traces| LangSmith
```

---

## LangGraph Workflow

```mermaid
stateDiagram-v2
    [*] --> triage: incident_created
    triage --> log_analysis: triage_complete
    log_analysis --> metrics_analysis: logs_fetched
    log_analysis --> error_handler: tool_failed
    metrics_analysis --> deployment_check: metrics_fetched
    metrics_analysis --> error_handler: tool_failed
    deployment_check --> root_cause: history_fetched
    deployment_check --> error_handler: tool_failed
    root_cause --> human_approval: hypotheses_ranked
    human_approval --> action_executor: approved
    human_approval --> triage: rejected (re-investigate)
    action_executor --> resolution: action_complete
    action_executor --> error_handler: action_failed
    error_handler --> log_analysis: retry (count < max)
    error_handler --> resolution: max_retries_exceeded
    resolution --> [*]: incident_resolved
```

### Node Responsibilities

| Node | Responsibility |
|---|---|
| `triage` | Parse incident, classify severity, select affected services |
| `log_analysis` | Fetch and analyze recent logs from affected services |
| `metrics_analysis` | Pull CPU, memory, error rates, latency metrics |
| `deployment_check` | Review recent deployment history for correlation |
| `root_cause` | LLM-powered root cause ranking from collected evidence |
| `human_approval` | `interrupt()` pause — waits for operator decision |
| `action_executor` | Execute approved remediation (rollback, restart, etc.) |
| `resolution` | Persist resolution, generate report, update memory |
| `error_handler` | Classify errors, manage retry logic with backoff |

---

## Memory Architecture

### Short-Term: Redis (Upstash)

Operational memory — fast read/write, TTL-scoped.

```
incident:{id}:state       → Serialized workflow state snapshot (24h TTL)
incident:{id}:retries     → Per-tool retry counter hash (1h TTL)
incident:{id}:hypotheses  → Ranked root cause hypotheses list (24h TTL)
incident:{id}:paused      → Paused execution checkpoint (48h TTL)
incident:{id}:tools       → Recent tool results cache (1h TTL)
system:health             → Current simulated health metrics (30s TTL)
system:injections         → Active failure injection flags (no TTL)
```

### Long-Term: PostgreSQL (Supabase)

Organizational memory — persistent, queryable, searchable.

| Table | Purpose |
|---|---|
| `incidents` | Full incident records |
| `incident_events` | Chronological event log |
| `reports` | Generated markdown reports |
| `root_causes` | Historical root cause catalog |
| `memory_entries` | Searchable LLM context memory |
| `langgraph_checkpoints` | Auto-managed by PostgresSaver |

---

## Tool Architecture

Each tool is a standalone async function with:
- Typed Pydantic input/output models
- Configurable failure injection support
- Tenacity retry wrapping (at graph level)
- LangSmith-traceable execution

```mermaid
graph LR
    Agent --> Registry["Tool Registry"]
    Registry --> FetchLogs["fetch_logs_tool"]
    Registry --> FetchMetrics["fetch_metrics_tool"]
    Registry --> DeployHistory["deployment_history_tool"]
    Registry --> Rollback["rollback_tool"]
    Registry --> Restart["restart_service_tool"]
    Registry --> Search["incident_search_tool"]
    Registry --> Report["report_generator_tool"]
    FetchLogs & FetchMetrics & DeployHistory --> SimEngine["Simulation Engine"]
    Rollback & Restart --> SimEngine
```

---

## API Layer

### Transport
- **REST**: Standard CRUD for incidents, workflow control, simulation, memory
- **WebSocket**: Bidirectional real-time streaming for agent traces + HITL approval

### WebSocket Event Types

```typescript
type WSEventType =
  | "node_started"
  | "node_completed"
  | "tool_called"
  | "tool_result"
  | "tool_failed"
  | "retry_attempt"
  | "approval_required"
  | "approval_received"
  | "state_updated"
  | "incident_resolved"
  | "error"
```

---

## Deployment Architecture

```mermaid
graph LR
    subgraph Production
        Vercel["Vercel<br/>(Next.js frontend)"]
        Railway["Railway<br/>(FastAPI backend)"]
        Supabase["Supabase<br/>(PostgreSQL)"]
        Upstash["Upstash<br/>(Redis)"]
        LangSmith["LangSmith<br/>(traces)"]
    end

    Vercel <-->|HTTPS + WSS| Railway
    Railway --> Supabase
    Railway --> Upstash
    Railway -->|traces| LangSmith
```

### Free-Tier Constraints

| Service | Free Tier Limit | SentinelOps Usage |
|---|---|---|
| Vercel | Unlimited static, 100GB bandwidth | Frontend only — fits easily |
| Railway | $5 credit/month (≈500hrs) | FastAPI + background workers |
| Supabase | 500MB storage, 2 projects | Incidents + LG checkpoints |
| Upstash | 10,000 commands/day | State + retries — fits easily |
| LangSmith | 5,000 traces/month | Dev + demo traces |
| Groq | Free tier, rate limited | All LLM calls |
