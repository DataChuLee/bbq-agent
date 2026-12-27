from __future__ import annotations

import asyncio

from langchain_core.messages import AIMessage

from graph.intent import has_new_menu_constraints, looks_like_order_request
from graph.messages import latest_user_message
from graph.state import AgentState
from retrieval.menu_search import FOLLOWUP_TOP_K, NO_MATCH_MESSAGE
from tools.final_answer import format_menu_cards
from tools.search_menu import search_menu_results

FOLLOWUP_DISPLAY_LIMIT = 3


def _append_shown_menu_names(
    shown_menu_names: object,
    items: list[dict],
) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()

    if isinstance(shown_menu_names, list):
        for value in shown_menu_names:
            name = str(value or "").strip()
            if not name or name in seen:
                continue
            names.append(name)
            seen.add(name)

    for item in items:
        name = str(item.get("name") or "").strip()
        if not name or name in seen:
            continue
        names.append(name)
        seen.add(name)

    return names


def _unseen_menu_items(items: list[dict], shown_menu_names: object) -> list[dict]:
    shown = {
        str(name).strip()
        for name in (shown_menu_names if isinstance(shown_menu_names, list) else [])
        if str(name or "").strip()
    }
    unseen: list[dict] = []
    seen = set(shown)

    for item in items:
        name = str(item.get("name") or "").strip()
        if not name or name in seen:
            continue
        unseen.append(item)
        seen.add(name)

    return unseen


async def menu_agent_node(state: AgentState) -> dict:
    query = latest_user_message(state).strip()
    if looks_like_order_request(query):
        return {"messages": []}

    results = await asyncio.to_thread(search_menu_results, query, dict(state))
    if not results:
        return {
            "messages": [AIMessage(content=NO_MATCH_MESSAGE)],
            "response": {"type": "text", "message": NO_MATCH_MESSAGE},
        }

    cache = dict(state.get("menu_results") or {})
    cache[query] = results

    return {
        "messages": [AIMessage(content="메뉴 검색 결과를 카드로 준비했습니다.")],
        "response": format_menu_cards(results),
        "menu_results": cache,
        "last_menu_query": query,
        "shown_menu_names": _append_shown_menu_names(
            state.get("shown_menu_names") or [],
            results,
        ),
    }


async def menu_followup_node(state: AgentState) -> dict:
    last_query = str(state.get("last_menu_query") or "").strip()
    shown_menu_names = state.get("shown_menu_names") or []

    # 새로운 조건(식감·맵기·카테고리 등)이 있으면 현재 메시지로 검색한다
    current_message = latest_user_message(state)
    query = current_message if has_new_menu_constraints(current_message) else last_query

    if not query:
        message = (
            "이전 추천 조건을 찾지 못했습니다. 원하는 메뉴 조건을 다시 알려주세요."
        )
        return {
            "messages": [AIMessage(content=message)],
            "response": {"type": "text", "message": message},
            "shown_menu_names": shown_menu_names,
        }

    results = await asyncio.to_thread(
        search_menu_results,
        query,
        dict(state),
        k=FOLLOWUP_TOP_K,
        use_cache=False,
    )
    items = _unseen_menu_items(results, shown_menu_names)[:FOLLOWUP_DISPLAY_LIMIT]
    if not items:
        message = "조건에 맞는 다른 메뉴를 더 찾지 못했습니다. 조건을 바꿔서 다시 말씀해주세요."
        return {
            "messages": [AIMessage(content=message)],
            "response": {"type": "text", "message": message},
            "last_menu_query": query,
            "shown_menu_names": shown_menu_names,
        }

    return {
        "messages": [
            AIMessage(content=f"다른 추천 메뉴 {len(items)}가지를 골라봤어요.")
        ],
        "response": format_menu_cards(items),
        "last_menu_query": query,
        "shown_menu_names": _append_shown_menu_names(shown_menu_names, items),
    }
