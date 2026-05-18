"""
Metrics Analysis Node
─────────────────────
Uses fetch_metrics_tool to gather metrics for affected services.
"""

from datetime import datetime, timezone

from app.workflow.state import AgentState
from app.tools.fetch_metrics import fetch_metrics_tool
from app.models.tool_result import ToolStatus


async def metrics_analysis_node(state: AgentState) -> dict:
    """Fetch metrics for all affected services."""
    
    all_metrics = {}
    tool_calls_history = []
    
    for service in state["affected_services"]:
        start_time = datetime.now(timezone.utc)
        
        try:
            result = await fetch_metrics_tool.ainvoke({"service_name": service})
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "fetch_metrics_tool",
                "attempt": state["retry_count"] + 1,
                "status": ToolStatus.SUCCESS.value,
                "started_at": start_time.isoformat(),
                "completed_at": end_time.isoformat(),
                "duration_ms": duration,
                "input": {"service_name": service},
                "output": result,
                "error": None,
                "injected_failure": False
            })
            
            if "metrics" in result:
                all_metrics[service] = result["metrics"]
                
        except Exception as e:
            end_time = datetime.now(timezone.utc)
            duration = (end_time - start_time).total_seconds() * 1000
            
            tool_calls_history.append({
                "tool_name": "fetch_metrics_tool",
                "attempt": state["retry_count"] + 1,
                "status": ToolStatus.FAILED.value,
                "started_at": start_time.isoformat(),
                "completed_at": end_time.isoformat(),
                "duration_ms": duration,
                "input": {"service_name": service},
                "output": None,
                "error": str(e),
                "injected_failure": False
            })
            
            return {
                "current_node": "metrics_analysis",
                "tool_calls": tool_calls_history,
                "active_errors": [{"tool": "fetch_metrics_tool", "error": str(e)}],
                "failed_node": "metrics_analysis"
            }
            
    return {
        "current_node": "metrics_analysis",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "metrics": all_metrics, # This uses update_dict reducer
        "tool_calls": tool_calls_history,
        "retry_count": 0,
        "active_errors": []
    }
