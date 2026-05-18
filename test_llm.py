import asyncio
from app.workflow.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

async def main():
    llm = get_llm()
    print("Testing groq llm...")
    res = await llm.ainvoke([HumanMessage(content="Say hi")])
    print("RES", res)

asyncio.run(main())
