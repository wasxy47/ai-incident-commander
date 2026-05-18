"""
Workflow Routing Logic
──────────────────────
Defines the conditional edge routing functions for the LangGraph StateGraph.
"""

from app.workflow.state import AgentState


def route_after_triage(state: AgentState) -> str:
    """Always proceed to log analysis after triage."""
    return "log_analysis"


def route_after_log_analysis(state: AgentState) -> str:
    """Route to error handler if failed, otherwise metrics."""
    if state.get("active_errors"):
        return "error_handler"
    return "metrics_analysis"


def route_after_metrics_analysis(state: AgentState) -> str:
    """Route to error handler if failed, otherwise deployment check."""
    if state.get("active_errors"):
        return "error_handler"
    return "deployment_check"


def route_after_deployment_check(state: AgentState) -> str:
    """Route to error handler if failed, otherwise root cause."""
    if state.get("active_errors"):
        return "error_handler"
    return "root_cause"


def route_after_root_cause(state: AgentState) -> str:
    """Always proceed to human approval after root cause."""
    return "human_approval"


def route_after_human_approval(state: AgentState) -> str:
    """If approved, execute action. If rejected, re-investigate (log analysis for now)."""
    if state.get("approval_decision") == "approved":
        return "action_executor"
    return "log_analysis" # Re-investigate


def route_after_action_executor(state: AgentState) -> str:
    """Route to error handler if execution failed, otherwise resolution."""
    if state.get("active_errors"):
        return "error_handler"
    return "resolution"


def route_after_error_handler(state: AgentState) -> str:
    """
    If max retries reached, end graph.
    Otherwise, retry the failed node.
    """
    if state.get("workflow_status") == "failed":
        return "__end__"
        
    failed_node = state.get("failed_node")
    if failed_node:
        return failed_node
        
    return "__end__" # Fallback
