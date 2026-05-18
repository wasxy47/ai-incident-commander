import asyncio
from app.workflow.graph import workflow_app
from app.workflow.state import create_initial_state

async def main():
    state = create_initial_state({
        "id": "33900d28-b235-44c3-8328-8de2da9c73b5",
        "title": "Database Outage",
        "description": "Primary PostgreSQL cluster becomes unreachable",
        "severity": "high",
        "affected_services": ["postgres-primary"]
    })
    try:
        res = await workflow_app.ainvoke(state, {"configurable": {"thread_id": "test-1"}})
        print("Final State Node:", res['current_node'])
        print("Active Errors:", res.get('active_errors'))
            
    except Exception as e:
        print("EXCEPTION:", e)

asyncio.run(main())
