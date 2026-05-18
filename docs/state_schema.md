# SentinelOps — State Schema

> **The `AgentState` is the single source of truth for every LangGraph workflow execution.**

---

## Design Principles

1. **Lean state** — store references, not raw blobs
2. **Annotated reducers** — accumulate lists (logs, tool calls) instead of overwriting
3. **Explicit failure tracking** — retry counts and errors live in state, not exceptions
4. **Simulation-aware** — `injected_failures` flag map lives in state for tool-level injection

---

## Full Schema

```python
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add


class AgentState(TypedDict):
    """
    LangGraph workflow state for SentinelOps incident investigation.
    
    This TypedDict is the contract between all workflow nodes.
    Nodes return partial dicts — LangGraph merges them using the reducers
    defined by Annotated[..., reducer_fn] fields.
    """

    # ── Incident Identity ─────────────────────────────────────
    incident_id: str                       # Unique incident UUID
    incident_title: str                    # Human-readable title
    incident_description: str             # Full description from alert
    incident_severity: str                 # critical | high | medium | low
    affected_services: list[str]           # Service names impacted
    created_at: str                        # ISO 8601 timestamp

    # ── Workflow Control ──────────────────────────────────────
    current_node: str                      # Name of currently executing node
    workflow_status: str                   # running | paused | completed | failed
    started_at: str                        # Workflow start ISO timestamp
    updated_at: str                        # Last state update ISO timestamp

    # ── Investigation Evidence ────────────────────────────────
    # Annotated with operator.add = lists are APPENDED, not replaced
    logs: Annotated[list[dict], operator.add]
    """Accumulated structured log entries from fetch_logs_tool."""

    metrics: dict
    """Latest metrics snapshot (CPU, memory, latency, error_rate) per service."""

    deployment_history: list[dict]
    """Recent deployment records for affected services."""

    hypotheses: Annotated[list[dict], operator.add]
    """
    Ranked root cause hypotheses. Each hypothesis:
    {
        "id": str,
        "description": str,
        "confidence": float,       # 0.0 - 1.0
        "evidence": list[str],
        "suggested_action": str,
    }
    """

    # ── Tool Execution Tracking ───────────────────────────────
    tool_calls: Annotated[list[dict], operator.add]
    """
    Full history of tool calls. Each entry:
    {
        "tool_name": str,
        "started_at": str,
        "completed_at": str | None,
        "status": "success" | "failed" | "retrying",
        "attempt": int,
        "input": dict,
        "output": dict | None,
        "error": str | None,
        "duration_ms": float | None,
    }
    """

    last_tool_result: dict | None         # Most recent tool output
    active_errors: list[dict]             # Current unresolved errors

    # ── Retry Management ──────────────────────────────────────
    retry_count: int                       # Current retry attempt (global)
    max_retries: int                       # Max allowed retries (from config)
    retry_backoff_seconds: float           # Current backoff wait time
    failed_node: str | None               # Which node triggered error handling

    # ── Human-In-The-Loop ────────────────────────────────────
    pending_approval: dict | None
    """
    Action awaiting human approval:
    {
        "action_type": "rollback" | "restart" | "cache_invalidate" | ...,
        "target": str,             # Service or resource name
        "description": str,        # Human-readable description
        "risk_level": str,         # high | medium | low
        "requested_at": str,
    }
    """

    approval_decision: str | None          # "approved" | "rejected" | None

    # ── Resolution ────────────────────────────────────────────
    root_cause: dict | None
    """
    Final determined root cause:
    {
        "description": str,
        "category": str,           # deployment | infrastructure | code | external
        "confidence": float,
        "evidence_summary": str,
    }
    """

    remediation_action: str | None         # Description of action taken
    resolution_summary: str | None         # Full resolution narrative
    resolved_at: str | None                # Resolution ISO timestamp
    report: dict | None                    # Structured incident report

    # ── LLM Messages ─────────────────────────────────────────
    messages: Annotated[list, add]
    """
    LangChain message history for LLM context.
    Uses langgraph.graph.message.add reducer (handles AnyMessage types).
    """

    # ── Simulation Flags ──────────────────────────────────────
    injected_failures: dict
    """
    Active failure injections from the UI failure injection panel.
    Keys are tool names, values are failure configs:
    {
        "fetch_metrics_tool": {"type": "timeout", "probability": 1.0},
        "fetch_logs_tool": {"type": "corrupt_data", "probability": 0.5},
    }
    """
```

---

## State Transitions

```mermaid
stateDiagram-v2
    [*] --> Initial: incident created
    
    state Initial {
        workflow_status: running
        current_node: triage
        retry_count: 0
    }
    
    state Investigation {
        workflow_status: running
        current_node: log_analysis | metrics_analysis | deployment_check
    }
    
    state AwaitingApproval {
        workflow_status: paused
        current_node: human_approval
        pending_approval: {...}
    }
    
    state Resolved {
        workflow_status: completed
        root_cause: {...}
        report: {...}
        resolved_at: ISO timestamp
    }
    
    state Failed {
        workflow_status: failed
        retry_count: max_retries
        active_errors: [...]
    }
    
    Initial --> Investigation
    Investigation --> AwaitingApproval
    AwaitingApproval --> Investigation: rejected
    AwaitingApproval --> Resolved: approved + action_executed
    Investigation --> Failed: max_retries exceeded
    Investigation --> Resolved: no action needed
```

---

## Default State Initialization

```python
def create_initial_state(incident: dict) -> AgentState:
    """Factory function to create a properly initialized AgentState."""
    now = datetime.utcnow().isoformat()
    return AgentState(
        # Incident
        incident_id=incident["id"],
        incident_title=incident["title"],
        incident_description=incident["description"],
        incident_severity=incident["severity"],
        affected_services=incident["affected_services"],
        created_at=incident["created_at"],
        # Workflow
        current_node="triage",
        workflow_status="running",
        started_at=now,
        updated_at=now,
        # Evidence (empty, will be accumulated)
        logs=[],
        metrics={},
        deployment_history=[],
        hypotheses=[],
        # Tool tracking
        tool_calls=[],
        last_tool_result=None,
        active_errors=[],
        # Retries
        retry_count=0,
        max_retries=3,
        retry_backoff_seconds=2.0,
        failed_node=None,
        # HITL
        pending_approval=None,
        approval_decision=None,
        # Resolution
        root_cause=None,
        remediation_action=None,
        resolution_summary=None,
        resolved_at=None,
        report=None,
        # Messages
        messages=[],
        # Simulation
        injected_failures={},
    )
```
