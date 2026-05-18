"""
Action Executor Node
────────────────────
Executes the approved remediation action using the appropriate tool.
"""

from datetime import datetime, timezone

from app.workflow.state import AgentState
from app.tools.registry import TOOL_MAP
from app.models.tool_result import ToolStatus


async def action_executor_node(state: AgentState) -> dict:
    """Execute the approved remediation action."""
    
    if state.get("approval_decision") != "approved":
        # If rejected or missing, skip execution
        return {"current_node": "action_executor", "remediation_action": "Skipped (rejected by operator)"}
        
    root_cause = state.get("root_cause")
    if not root_cause:
        return {"current_node": "action_executor"}
        
    # In a real system, we'd use the structured action from root_cause or pending_approval
    # Since pending_approval was cleared in human_approval_node, we might need to rely on root cause
    # or pass the action data differently. For now, let's look at the fallback or simulated action.
    
    # We will simulate the rollback/restart action based on the state
    action_type = "restart" # fallback
    target = state["affected_services"][0] if state["affected_services"] else "system"
    
    tool_name = f"{action_type}_service_tool"
    if action_type == "rollback":
        tool_name = "rollback_tool"
        
    tool_calls_history = []
    start_time = datetime.now(timezone.utc)
    
    tool_fn = TOOL_MAP.get(tool_name, TOOL_MAP["restart_service_tool"])
    
    try:
        # Mock execution
        kwargs = {"service_name": target}
        if action_type == "rollback":
            kwargs["version"] = "previous"
            
        result = await tool_fn.ainvoke(kwargs)
        end_time = datetime.now(timezone.utc)
        duration = (end_time - start_time).total_seconds() * 1000
        
        tool_calls_history.append({
            "tool_name": tool_fn.name,
            "attempt": state["retry_count"] + 1,
            "status": ToolStatus.SUCCESS.value,
            "started_at": start_time.isoformat(),
            "completed_at": end_time.isoformat(),
            "duration_ms": duration,
            "input": kwargs,
            "output": result,
            "error": None,
            "injected_failure": False
        })
        
        return {
            "current_node": "action_executor",
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "remediation_action": f"{action_type} {target} executed successfully",
            "tool_calls": tool_calls_history,
            "retry_count": 0,
            "active_errors": []
        }
        
    except Exception as e:
        end_time = datetime.now(timezone.utc)
        duration = (end_time - start_time).total_seconds() * 1000
        
        tool_calls_history.append({
            "tool_name": tool_fn.name,
            "attempt": state["retry_count"] + 1,
            "status": ToolStatus.FAILED.value,
            "started_at": start_time.isoformat(),
            "completed_at": end_time.isoformat(),
            "duration_ms": duration,
            "input": {"service_name": target},
            "output": None,
            "error": str(e),
            "injected_failure": False
        })
        
        return {
            "current_node": "action_executor",
            "tool_calls": tool_calls_history,
            "active_errors": [{"tool": tool_fn.name, "error": str(e)}],
            "failed_node": "action_executor"
        }
