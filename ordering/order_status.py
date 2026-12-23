"""브라우저 실행 결과를 화면에 보여줄 주문 상태로 바꾼다."""

from __future__ import annotations


def _order_status_from_result(result: str) -> str:
    normalized = result.lower()
    option_review_markers = (
        "option is unavailable",
        "option is ambiguous",
        "option unavailable",
        "ambiguous option",
        "missing option",
        "not selected",
        "없",
        "모호",
    )
    if any(marker in normalized for marker in option_review_markers):
        return "option_review"
    return "cart_ready"


def _next_action_for_status(status: str) -> str:
    if status == "option_review":
        return "BBQ 공식 사이트에서 옵션을 확인한 뒤 장바구니에 담아 주세요."
    return "BBQ 공식 사이트에서 장바구니와 결제를 확인해 주세요."


def _message_for_order_status(status: str, menu_name: str) -> str:
    display_name = menu_name.strip() or "선택한 메뉴"
    if status == "option_review":
        return f"{display_name}의 옵션 확인이 필요해요."
    return f"{display_name}이 장바구니에 담겼어요."


def build_order_status(
    runner_payload: dict,
    menu_name: str,
    options: list[str],
    order_type: str,
) -> dict[str, object]:
    result = str(runner_payload.get("result") or "")
    missing_options = runner_payload.get("missing_options") or []
    status = "option_review" if missing_options else _order_status_from_result(result)
    return {
        "ok": True,
        "type": "order_status",
        "status": status,
        "message": _message_for_order_status(status, menu_name),
        "menu_name": menu_name,
        "expected_options": options,
        "selected_options": runner_payload.get("selected_options") or [],
        "missing_options": missing_options,
        "order_type": order_type,
        "current_url": str(runner_payload.get("current_url") or ""),
        "next_action": _next_action_for_status(status),
    }
