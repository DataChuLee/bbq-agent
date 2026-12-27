from __future__ import annotations

import json

from langchain_core.messages import AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from graph.messages import extract_response
from graph.prompts import CS_SYSTEM_PROMPT
from graph.state import AgentState, ReActState
from tools.search_cs import search_cs

_cs_tools = [search_cs]
_cs_agent = create_react_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True),
    tools=_cs_tools,
    prompt=CS_SYSTEM_PROMPT,
    state_schema=ReActState,
)


def _extract_new_search_entry(
    messages: list, tool_name: str
) -> tuple[str, list] | None:
    query = None
    for msg in messages:
        if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
            for tool_call in msg.tool_calls:
                if tool_call.get("name") == tool_name:
                    query = tool_call.get("args", {}).get("query")
                    break
        if query:
            break

    if not query:
        return None

    for msg in messages:
        if isinstance(msg, ToolMessage) and getattr(msg, "name", "") == tool_name:
            try:
                data = json.loads(str(msg.content))
                results = data.get("results")
                if results:
                    return query, results
            except Exception:
                continue
    return None


async def cs_agent_node(state: AgentState) -> dict:
    original_count = len(state["messages"])
    result = await _cs_agent.ainvoke(
        {
            "messages": state["messages"],
            "menu_results": state.get("menu_results"),
            "cs_results": state.get("cs_results"),
            "selected_order": state.get("selected_order"),
        }
    )
    new_messages = result["messages"][original_count:]

    return_dict: dict = {
        "messages": new_messages,
        "response": extract_response(result["messages"]),
    }
    entry = _extract_new_search_entry(new_messages, "search_cs")
    if entry:
        query, results = entry
        cache = dict(state.get("cs_results") or {})
        cache[query] = results
        return_dict["cs_results"] = cache
        return_dict["last_cs_query"] = query
    return return_dict
