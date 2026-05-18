"""
Human Approval Node
───────────────────
Uses LangGraph's interrupt() to pause the workflow and wait for HITL approval.
"""

from datetime import datetime, timezone
from langgraph.types import interrupt

from app.workflow.state import AgentState


def human_approval_node(state: AgentState) -> dict:
    """Pause execution to request human approval for the proposed action."""
    
    if not state.get("pending_approval"):
        # Edge case: No approval needed, just skip
        return {"current_node": "human_approval"}
        
    # The interrupt value is yielded to the client.
    # The graph stops here until resumed with Command(resume=decision)
    decision = interrupt(
        {
            "action_required": True,
            "pending_approval": state["pending_approval"],
            "incident_id": state["incident_id"]
        }
    )
    
    # When resumed, 'decision' will contain the payload from Command(resume)
    # e.g. "approved" or "rejected"
    
    return {
        "current_node": "human_approval",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "approval_decision": decision,
        "pending_approval": None # Clear pending
    }
