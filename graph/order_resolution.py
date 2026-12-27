"""대화와 메뉴 검색 결과에서 주문할 메뉴·옵션을 찾는다."""

from __future__ import annotations

import json
import re
from typing import Literal

from graph.messages import latest_user_message
from graph.state import AgentState


def _normalize_menu_text(value: str) -> str:
    return re.sub(r"[^0-9a-zA-Z가-힣]+", "", value.replace("™", "")).lower()


def _menu_candidates_from_results(menu_results: dict | None) -> list[dict]:
    if not isinstance(menu_results, dict):
        return []

    candidates: list[dict] = []
    seen_names: set[str] = set()
    for results in menu_results.values():
        if not isinstance(results, list):
            continue
        for item in results:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or "").strip()
            if not name or name in seen_names:
                continue
            candidates.append(item)
            seen_names.add(name)
    return candidates


def _collect_option_names(value: object) -> list[str]:
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        try:
            return _collect_option_names(json.loads(text))
        except json.JSONDecodeError:
            return []

    if isinstance(value, list):
        names: list[str] = []
        for item in value:
            names.extend(_collect_option_names(item))
        return names

    if isinstance(value, dict):
        names = []
        name = str(value.get("name") or "").strip()
        if name:
            names.append(name)
        for key in ("items", "required_select", "optional_select"):
            names.extend(_collect_option_names(value.get(key)))
        return names

    return []


def _extract_options_for_direct_order(message: str, menu_item: dict) -> list[str]:
    normalized_message = _normalize_menu_text(message)
    option_names = _collect_option_names(menu_item.get("options", ""))
    if not option_names:
        option_names = [
            "한마리",
            "반마리",
            "순살 변경",
            "닭다리 변경",
            "윙&봉 변경",
            "콤보 변경",
            "콜라 1.25L",
            "콜라1.25L",
            "제로콜라1.25L",
        ]

    selected: list[str] = []
    seen_normalized: set[str] = set()
    for option_name in option_names:
        normalized_option = _normalize_menu_text(option_name)
        if not normalized_option or normalized_option not in normalized_message:
            continue
        if normalized_option in seen_normalized:
            continue
        selected.append(option_name)
        seen_normalized.add(normalized_option)
    return selected


def _extract_order_type(message: str) -> Literal["delivery", "pickup"]:
    normalized = message.replace(" ", "")
    if "포장" in normalized or "픽업" in normalized:
        return "pickup"
    return "delivery"


def _clarification_for_menu_candidates(candidates: list[dict]) -> dict:
    names = [str(item.get("name")) for item in candidates[:3] if item.get("name")]
    suffix = f" 후보: {', '.join(names)}" if names else ""
    return {
        "type": "clarification",
        "message": f"어떤 메뉴로 주문 준비할까요? 정확한 메뉴명을 선택해 주세요.{suffix}",
    }


def resolve_direct_order_from_menu_results(state: AgentState) -> dict | None:
    message = latest_user_message(state)
    candidates = _menu_candidates_from_results(state.get("menu_results"))
    if not candidates:
        return {"clarification": _clarification_for_menu_candidates(candidates)}

    normalized_message = _normalize_menu_text(message)
    matches = [
        item
        for item in candidates
        if _normalize_menu_text(str(item.get("name") or "")) in normalized_message
    ]
    if not matches:
        return {"clarification": _clarification_for_menu_candidates(candidates)}

    matches.sort(
        key=lambda item: len(_normalize_menu_text(str(item.get("name") or ""))),
        reverse=True,
    )
    top_length = len(_normalize_menu_text(str(matches[0].get("name") or "")))
    same_length_matches = [
        item
        for item in matches
        if len(_normalize_menu_text(str(item.get("name") or ""))) == top_length
    ]
    if len(same_length_matches) > 1:
        return {
            "clarification": _clarification_for_menu_candidates(same_length_matches)
        }

    menu_item = matches[0]
    return {
        "order": {
            "menu_name": str(menu_item["name"]),
            "menu_category": str(menu_item.get("category") or ""),
            "options": _extract_options_for_direct_order(message, menu_item),
            "order_type": _extract_order_type(message),
        }
    }
