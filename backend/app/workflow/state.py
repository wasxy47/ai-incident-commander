"""
LangGraph AgentState
────────────────────
Single source of truth for the SentinelOps workflow.
Defines reducers for accumulating state across nodes.
"""

import operator
from typing import Annotated, Any

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


# ── Custom Reducers ───────────────────────────────────────────────────
def update_dict(left: dict | None, right: dict | None) -> dict:
    """Merge two dictionaries, right overwrites left."""
    if left is None:
        return right or {}
    if right is None:
        return left
    return {**left, **right}


class AgentState(TypedDict):
    # ── Incident Identity ─────────────────────────────────────────────
    incident_id: str
    incident_title: str
    incident_description: str
    incident_severity: str
    affected_services: list[str]
    created_at: str

    # ── Workflow Control ──────────────────────────────────────────────
    current_node: str
    workflow_status: str
    started_at: str
    updated_at: str

    # ── Investigation Evidence ────────────────────────────────────────
    logs: Annotated[list[dict], operator.add]
    metrics: Annotated[dict, update_dict]
    deployment_history: Annotated[list[dict], operator.add]
    hypotheses: Annotated[list[dict], operator.add]

    # ── Tool Execution Tracking ───────────────────────────────────────
    tool_calls: Annotated[list[dict], operator.add]
    last_tool_result: dict | None
    active_errors: Annotated[list[dict], operator.add]

    # ── Retry Management ──────────────────────────────────────────────
    retry_count: int
    max_retries: int
    retry_backoff_seconds: float
    failed_node: str | None

    # ── Human-In-The-Loop ─────────────────────────────────────────────
    pending_approval: dict | None
    approval_decision: str | None

    # ── Resolution ────────────────────────────────────────────────────
    root_cause: dict | None
    remediation_action: str | None
    resolution_summary: str | None
    resolved_at: str | None
    report: dict | None

    # ── LLM Messages ──────────────────────────────────────────────────
    messages: Annotated[list[Any], add_messages]

    # ── Simulation Flags ──────────────────────────────────────────────
    injected_failures: Annotated[dict, update_dict]


def create_initial_state(incident: dict) -> AgentState:
    """Initialize state for a new incident investigation."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()
    return {
        "incident_id": str(incident["id"]),
        "incident_title": incident["title"],
        "incident_description": incident["description"],
        "incident_severity": incident["severity"],
        "affected_services": incident["affected_services"],
        "created_at": now,
        "current_node": "triage",
        "workflow_status": "running",
        "started_at": now,
        "updated_at": now,
        "logs": [],
        "metrics": {},
        "deployment_history": [],
        "hypotheses": [],
        "tool_calls": [],
        "last_tool_result": None,
        "active_errors": [],
        "retry_count": 0,
        "max_retries": 3,
        "retry_backoff_seconds": 2.0,
        "failed_node": None,
        "pending_approval": None,
        "approval_decision": None,
        "root_cause": None,
        "remediation_action": None,
        "resolution_summary": None,
        "resolved_at": None,
        "report": None,
        "messages": [],
        "injected_failures": {},
    }
