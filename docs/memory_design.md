# SentinelOps — Memory Design

> **Two-tier memory: fast operational Redis + persistent PostgreSQL**

---

## Short-Term Memory: Redis (Upstash)

### Key Schema

| Key Pattern | Type | TTL | Purpose |
|---|---|---|---|
| `incident:{id}:state` | JSON string | 24h | Serialized AgentState snapshot for WebSocket broadcasting |
| `incident:{id}:retries` | Hash | 1h | Per-tool retry counters |
| `incident:{id}:hypotheses` | JSON string | 24h | Ranked root cause hypotheses |
| `incident:{id}:paused` | JSON string | 48h | Paused execution checkpoint reference |
| `incident:{id}:tools` | Hash | 1h | Recent tool results cache |
| `system:health` | JSON string | 30s | Simulated service health metrics |
| `system:injections` | Hash | None | Active failure injection flags |

---

## Long-Term Memory: PostgreSQL (Supabase)

### Tables

**`incidents`** — Master incident records (id, title, severity, status, affected_services, thread_id, timestamps)

**`incident_events`** — Chronological event log (incident_id, event_type, node_name, tool_name, payload, duration_ms)

**`reports`** — Generated incident reports (incident_id, root_cause, remediation, timeline, report_markdown)

**`memory_entries`** — Agent-searchable memory (incident_id, memory_type, content, metadata)

> LangGraph also creates `langgraph_checkpoints` + `langgraph_writes` automatically via `PostgresSaver.setup()`.

---

## Memory Lifecycle

```
New Incident → Redis:state written → LangGraph checkpoint begins (Postgres)
   ↓
Each Node → Redis:state updated → LangGraph auto-checkpoints
   ↓
human_approval → Redis:paused written → workflow interrupted
   ↓
Operator approves → LangGraph resumes via Command(resume=...)
   ↓
Resolution → PG: incidents updated, reports inserted, memory_entries written
           → Redis: TTLs handle cleanup automatically
```

---

## Agent Memory Search

The `incident_search_tool` queries `memory_entries` for similar past incidents:

```sql
SELECT content, metadata
FROM memory_entries
WHERE memory_type = 'root_cause'
  AND metadata->>'services' ?| ARRAY['auth-service']
ORDER BY created_at DESC
LIMIT 5;
```
