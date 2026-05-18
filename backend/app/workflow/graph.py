"""
Workflow Graph Compilation
──────────────────────────
Compiles the SentinelOps StateGraph, linking all nodes and conditional edges.
Configures the Checkpointer for persistent state and interrupt handling.
"""

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.config import get_settings
from app.workflow.state import AgentState
from app.workflow.nodes.triage import triage_node
from app.workflow.nodes.log_analysis import log_analysis_node
from app.workflow.nodes.metrics_analysis import metrics_analysis_node
from app.workflow.nodes.deployment_check import deployment_check_node
from app.workflow.nodes.root_cause import root_cause_node
from app.workflow.nodes.human_approval import human_approval_node
from app.workflow.nodes.action_executor import action_executor_node
from app.workflow.nodes.resolution import resolution_node
from app.workflow.nodes.error_handler import error_handler_node

from app.workflow.edges.routing import (
    route_after_triage,
    route_after_log_analysis,
    route_after_metrics_analysis,
    route_after_deployment_check,
    route_after_root_cause,
    route_after_human_approval,
    route_after_action_executor,
    route_after_error_handler
)

def create_workflow_graph():
    """Build and return the uncompiled StateGraph."""
    builder = StateGraph(AgentState)

    # Add Nodes
    builder.add_node("triage", triage_node)
    builder.add_node("log_analysis", log_analysis_node)
    builder.add_node("metrics_analysis", metrics_analysis_node)
    builder.add_node("deployment_check", deployment_check_node)
    builder.add_node("root_cause", root_cause_node)
    builder.add_node("human_approval", human_approval_node)
    builder.add_node("action_executor", action_executor_node)
    builder.add_node("resolution", resolution_node)
    builder.add_node("error_handler", error_handler_node)

    # Add Edges
    builder.add_edge(START, "triage")
    builder.add_conditional_edges("triage", route_after_triage)
    builder.add_conditional_edges("log_analysis", route_after_log_analysis)
    builder.add_conditional_edges("metrics_analysis", route_after_metrics_analysis)
    builder.add_conditional_edges("deployment_check", route_after_deployment_check)
    builder.add_conditional_edges("root_cause", route_after_root_cause)
    builder.add_conditional_edges("human_approval", route_after_human_approval)
    builder.add_conditional_edges("action_executor", route_after_action_executor)
    builder.add_conditional_edges("error_handler", route_after_error_handler)
    builder.add_edge("resolution", END)

    return builder


def compile_workflow(checkpointer=None):
    """
    Compile the graph with a checkpointer.
    By default, uses MemorySaver for local testing if no Postgres checkpointer is provided.
    """
    builder = create_workflow_graph()
    
    if checkpointer is None:
        checkpointer = MemorySaver()
        
    return builder.compile(checkpointer=checkpointer)


# ── Global Default Compiled Graph (Memory Checkpoint for now) ──
# In Phase 5/Production, we inject AsyncPostgresSaver via FastAPI dependencies
workflow_app = compile_workflow()
