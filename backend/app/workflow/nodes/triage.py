"""
Triage Node
───────────
Initializes the investigation, uses LLM to categorize the incident
and determine which services might be secondarily affected.
"""

from datetime import datetime, timezone
from langchain_core.messages import SystemMessage, HumanMessage

from app.workflow.state import AgentState
from app.workflow.llm import get_llm


async def triage_node(state: AgentState) -> dict:
    """Triage the incident and determine investigation scope."""
    llm = get_llm()
    
    prompt = f"""
    You are an expert AI Incident Commander triaging a new production incident.
    
    Incident: {state['incident_title']}
    Severity: {state['incident_severity']}
    Description: {state['incident_description']}
    Directly Affected Services: {state['affected_services']}
    
    Analyze the incident and suggest if any other services should be investigated
    due to potential cascading failures. Briefly explain your reasoning.
    """
    
    response = await llm.ainvoke([
        SystemMessage(content="You are an expert SRE and incident commander."),
        HumanMessage(content=prompt)
    ])
    
    # We could parse JSON here, but for now we'll just add the reasoning to our hypotheses list as a starting point.
    
    return {
        "current_node": "triage",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "messages": [response],
        "hypotheses": [{
            "id": "triage_initial",
            "description": "Initial triage assessment",
            "confidence": 0.8,
            "evidence": [response.content],
            "suggested_action": "Proceed with data collection"
        }]
    }
