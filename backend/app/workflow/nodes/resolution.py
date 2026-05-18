"""
Resolution Node
───────────────
Finalizes the incident, generates the post-mortem report using the LLM,
and updates the workflow status to completed.
"""

from datetime import datetime, timezone
from langchain_core.messages import SystemMessage, HumanMessage

from app.workflow.state import AgentState
from app.workflow.llm import get_llm
from app.db.session import get_session_factory
from app.memory.long_term import save_memory_entry
from app.models.memory import MemoryType


async def resolution_node(state: AgentState) -> dict:
    """Generate final report and close the incident."""
    llm = get_llm()
    
    prompt = f"""
    You are an expert AI Incident Commander.
    The incident has been resolved. Generate a post-mortem report summary.
    
    Incident: {state['incident_title']}
    Root Cause: {state.get('root_cause', {}).get('description', 'Unknown')}
    Remediation Taken: {state.get('remediation_action', 'None')}
    
    Provide a concise, professional paragraph summarizing the incident, the root cause, and the resolution.
    """
    
    response = await llm.ainvoke([
        SystemMessage(content="You are an expert SRE generating post-mortems."),
        HumanMessage(content=prompt)
    ])
    
    now = datetime.now(timezone.utc).isoformat()
    
    report = {
        "summary": response.content,
        "generated_at": now,
        "timeline_events": len(state.get("tool_calls", [])) + 3 # Just a metric
    }
    
    # Save the resolution to long-term memory for future reference
    try:
        async with get_session_factory()() as db:
            await save_memory_entry(
                db=db,
                incident_id=state["incident_id"],
                memory_type=MemoryType.RESOLUTION,
                content=f"Incident: {state['incident_title']}\nRoot Cause: {state.get('root_cause', {}).get('description')}\nResolution: {response.content}",
                metadata={"affected_services": state["affected_services"]}
            )
    except Exception as e:
        # Don't fail the node if memory saving fails
        print(f"Failed to save long-term memory: {e}")
    
    return {
        "current_node": "resolution",
        "updated_at": now,
        "resolved_at": now,
        "workflow_status": "completed",
        "resolution_summary": response.content,
        "report": report,
        "messages": [response]
    }
