"""
Root Cause Node
───────────────
Uses LLM to synthesize all collected evidence (logs, metrics, deployments)
and rank the most probable root causes. Also determines the required remediation action.
"""

import json
from datetime import datetime, timezone
from langchain_core.messages import SystemMessage, HumanMessage

from app.workflow.state import AgentState
from app.workflow.llm import get_llm
from app.db.session import get_session_factory
from app.memory.long_term import search_similar_incidents


async def root_cause_node(state: AgentState) -> dict:
    """Analyze evidence and rank root causes."""
    llm = get_llm()
    
    # In a real scenario, we would compress the logs/metrics heavily here.
    evidence_summary = f"Logs: {len(state.get('logs', []))} entries. Metrics: {len(state.get('metrics', {}))} services. Deployments: {len(state.get('deployment_history', []))} recent."
    
    # Search long-term memory for past resolutions
    past_incidents = []
    async with get_session_factory()() as db:
        past_incidents = await search_similar_incidents(
            db, 
            query=f"{state['incident_title']} {state['incident_description']}", 
            limit=2
        )
        
    memory_context = ""
    if past_incidents:
        memory_context = "PAST SIMILAR INCIDENTS:\n"
        for inc in past_incidents:
            memory_context += f"- Date: {inc['created_at']}\n  Content: {inc['content']}\n\n"
        memory_context += "Consider if the current incident is related to these past occurrences.\n"

    prompt = f"""
    You are an expert AI Incident Commander.
    Analyze the collected evidence and determine the root cause.
    
    Incident: {state['incident_title']}
    Description: {state['incident_description']}
    Evidence: {evidence_summary}
    
    {memory_context}
    
    Based on the evidence and past memory, provide a highly probable root cause and suggest a remediation action (e.g. 'rollback payment-service to v1.2.3' or 'restart auth-service').
    Return a JSON object matching this schema:
    {{
        "root_cause_description": "Detailed explanation",
        "confidence": 0.95,
        "suggested_action_type": "rollback",
        "suggested_action_target": "service-name",
        "action_description": "Human readable description of what to do",
        "risk_level": "high" 
    }}
    Ensure valid JSON.
    """
    
    response = await llm.ainvoke([
        SystemMessage(content="You are an expert SRE. Always output pure valid JSON."),
        HumanMessage(content=prompt)
    ])
    
    try:
        # Simple JSON extraction (assuming LLM followed instructions)
        content = response.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        
        parsed = json.loads(content)
        
        root_cause = {
            "description": parsed.get("root_cause_description", "Unknown"),
            "category": "infrastructure", # Simplified
            "confidence": parsed.get("confidence", 0.8),
            "evidence_summary": evidence_summary
        }
        
        pending_approval = {
            "action_type": parsed.get("suggested_action_type", "restart"),
            "target": parsed.get("suggested_action_target", "unknown-service"),
            "description": parsed.get("action_description", "Take action"),
            "risk_level": parsed.get("risk_level", "medium"),
            "requested_at": datetime.now(timezone.utc).isoformat()
        }
        
    except json.JSONDecodeError:
        # Fallback if LLM fails formatting
        root_cause = {"description": "Failed to parse LLM reasoning", "category": "unknown", "confidence": 0.0, "evidence_summary": evidence_summary}
        pending_approval = {"action_type": "restart", "target": state["affected_services"][0] if state["affected_services"] else "system", "description": "Restart service as fallback", "risk_level": "high", "requested_at": datetime.now(timezone.utc).isoformat()}
        
    return {
        "current_node": "root_cause",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "messages": [response],
        "root_cause": root_cause,
        "pending_approval": pending_approval
    }
