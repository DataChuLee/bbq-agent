from __future__ import annotations

from langchain_core.messages import AIMessage, SystemMessage
from langchain_openai import ChatOpenAI

from graph.prompts import FALLBACK_SYSTEM_PROMPT
from graph.state import AgentState

_fallback_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True)


async def fallback_node(state: AgentState) -> dict:
    system = SystemMessage(content=FALLBACK_SYSTEM_PROMPT)
    ai_response = await _fallback_llm.ainvoke([system] + list(state["messages"]))
    ai_message = AIMessage(content=ai_response.content)
    return {
        "messages": [ai_message],
        "response": {"type": "text", "message": ai_response.content},
    }
