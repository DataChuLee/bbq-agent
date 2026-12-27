"""대화 메시지에서 고객 발화와 최종 응답을 읽는다."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


def extract_response(messages: list) -> dict:
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(str(msg.content))
                if "type" in data:
                    return data
            except Exception:
                continue
    for msg in reversed(messages):
        if (
            isinstance(msg, AIMessage)
            and msg.content
            and not getattr(msg, "tool_calls", None)
        ):
            return {"type": "text", "message": msg.content}
    return {
        "type": "text",
        "message": "\uc751\ub2f5\uc744 \uc0dd\uc131\ud558\uc9c0 \ubabb\ud588\uc2b5\ub2c8\ub2e4.",
    }


def latest_user_message(state: Mapping[str, Any]) -> str:
    for message in reversed(state.get("messages", [])):
        if isinstance(message, HumanMessage):
            return str(message.content)
    return ""
