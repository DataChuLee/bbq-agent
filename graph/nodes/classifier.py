from __future__ import annotations

from langchain_openai import ChatOpenAI

from graph.intent import classify_intent
from graph.state import AgentState

_classifier_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


async def intent_classifier_node(state: AgentState) -> dict:
    """Classify initial request only as menu, cs, or unknown."""
    last_message = str(state["messages"][-1].content)
    intent, _ = await classify_intent(
        last_message,
        last_menu_query=state.get("last_menu_query"),
        llm=_classifier_llm,
    )
    return {"intent": intent}
