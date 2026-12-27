"""브라우저 실행 결과를 화면에 보여줄 주문 상태로 바꾼다."""

from __future__ import annotations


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
    missing_options = runner_payload.get("missing_options") or []
    # 담겼다는 근거가 없으면 완료로 알리지 않는다
    cart_verified = bool(runner_payload.get("cart_verified"))
    status = "cart_ready" if cart_verified and not missing_options else "option_review"
    message = _message_for_order_status(status, menu_name)
    next_action = _next_action_for_status(status)
    if not cart_verified and not missing_options:
        # 이미 담겼을 수 있어, 다시 담으라고 바로 안내하면 두 번 주문하게 된다
        message = f"{menu_name.strip() or '선택한 메뉴'}이 담겼는지 확인이 필요해요."
        site_notice = str(runner_payload.get("site_notice") or "")
        if site_notice:
            message = f"{message} BBQ 사이트 안내: {site_notice}"
        next_action = "BBQ 공식 사이트의 장바구니를 확인하고, 없을 때만 담아 주세요."
    next_action += " 끝나면 주문 창을 닫아 주세요."
    extra_options = runner_payload.get("extra_options") or []
    if extra_options:
        names = ", ".join(map(str, extra_options))
        message = f"{message} BBQ 사이트의 기본 옵션도 함께 선택됐어요: {names}"
    return {
        "ok": True,
        "type": "order_status",
        "status": status,
        "message": message,
        "menu_name": menu_name,
        "expected_options": options,
        "selected_options": runner_payload.get("selected_options") or [],
        "missing_options": missing_options,
        "order_type": order_type,
        "current_url": str(runner_payload.get("current_url") or ""),
        "next_action": next_action,
    }
