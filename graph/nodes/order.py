from __future__ import annotations

import asyncio
import json
import os
from typing import Any

from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from graph.messages import extract_response
from graph.order_resolution import resolve_direct_order_from_menu_results
from graph.prompts import ORDER_SYSTEM_PROMPT
from graph.state import AgentState, ReActState
from tools.prepare_bbq_order import prepare_bbq_order

_order_tools = [prepare_bbq_order]
_order_agent = create_react_agent(
    model=ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True),
    tools=_order_tools,
    prompt=ORDER_SYSTEM_PROMPT,
    state_schema=ReActState,
)


def _extract_order_tool_response(content: str) -> dict:
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        return {"type": "text", "message": content}

    if payload.get("type") == "order_status":
        status = str(payload.get("status") or "cart_ready")
        menu_name = str(payload.get("menu_name") or "").strip() or "선택한 메뉴"
        return {
            "type": "order_status",
            "status": status,
            "message": str(
                payload.get("message")
                or (
                    f"{menu_name}의 옵션 확인이 필요해요."
                    if status == "option_review"
                    else f"{menu_name}이 장바구니에 담겼어요."
                )
            ),
            "menu_name": menu_name,
            "expected_options": payload.get("expected_options") or [],
            "selected_options": payload.get("selected_options") or [],
            "missing_options": payload.get("missing_options") or [],
            "order_type": str(payload.get("order_type") or ""),
            "current_url": str(payload.get("current_url") or ""),
            "next_action": str(
                payload.get("next_action")
                or "BBQ 공식 사이트에서 장바구니와 결제를 확인해 주세요."
            ),
        }

    if payload.get("ok"):
        return {
            "type": "text",
            "message": str(payload.get("result") or "주문 준비를 시작했습니다."),
        }

    return {
        "type": "text",
        "message": str(payload.get("error") or "주문 준비 중 오류가 발생했습니다."),
    }


ORDER_DISABLED_MESSAGE = "지금은 주문 준비 기능을 제공하지 않아요. BBQ 공식 앱이나 웹사이트에서 주문해 주세요."


def _order_automation_enabled() -> bool:
    # 주문 자동화는 서버에서 브라우저를 띄우므로 배포 기본값은 꺼짐이다.
    return os.getenv("BBQ_ORDER_ENABLED", "").strip().lower() == "true"


async def order_browser_agent_node(state: AgentState) -> dict:
    if not _order_automation_enabled():
        return {
            "messages": [AIMessage(content=ORDER_DISABLED_MESSAGE)],
            "response": {"type": "text", "message": ORDER_DISABLED_MESSAGE},
            "selected_order": None,
        }

    selected_order = state.get("selected_order")
    if selected_order:
        tool_kwargs: dict[str, Any] = {
            "menu_category": selected_order.get("menu_category", "")
        }
        if selected_order.get("option_details"):
            tool_kwargs["option_details"] = selected_order.get("option_details")
        content = await asyncio.to_thread(
            prepare_bbq_order.func,  # type: ignore[attr-defined]
            selected_order["menu_name"],
            selected_order.get("options", []),
            selected_order["order_type"],
            dict(state),
            **tool_kwargs,
        )
        response = _extract_order_tool_response(content)
        message = AIMessage(content=response["message"])
        return {
            "messages": [message],
            "response": response,
            "selected_order": None,
        }

    direct_resolution = resolve_direct_order_from_menu_results(state)
    if direct_resolution:
        direct_order = direct_resolution.get("order")
        if direct_order:
            content = await asyncio.to_thread(
                prepare_bbq_order.func,  # type: ignore[attr-defined]
                direct_order["menu_name"],
                direct_order.get("options", []),
                direct_order["order_type"],
                dict(state),
                menu_category=direct_order.get("menu_category", ""),
            )
            response = _extract_order_tool_response(content)
            message = AIMessage(content=response["message"])
            return {
                "messages": [message],
                "response": response,
                "selected_order": None,
            }

        clarification = direct_resolution["clarification"]
        message = AIMessage(content=clarification["message"])
        return {
            "messages": [message],
            "response": clarification,
            "selected_order": None,
        }

    original_count = len(state["messages"])
    result = await _order_agent.ainvoke(
        {
            "messages": state["messages"],
            "menu_results": state.get("menu_results"),
            "cs_results": state.get("cs_results"),
            "selected_order": state.get("selected_order"),
        }
    )
    new_messages = result["messages"][original_count:]

    return {
        "messages": new_messages,
        "response": extract_response(result["messages"]),
    }
