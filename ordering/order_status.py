"""브라우저 실행 결과를 화면에 보여줄 주문 상태로 바꾼다."""

from __future__ import annotations

import re

ENGLISH_REVIEW_MARKERS = (
    "option is unavailable",
    "option is ambiguous",
    "option unavailable",
    "ambiguous option",
    "missing option",
    "not selected",
)
KOREAN_REVIEW_MARKERS = ("없", "모호")
# 담기에 성공한 요약에만 쓰이는 표현 (공백 제거 후 비교). 여기 없는 말이 하나라도 남으면 확인 필요로 본다
SAFE_WORDS = re.compile(
    # 문제가 없다는 뜻의 표현. "이상 없습니다"는 품절로도 읽혀 "이상 없이"만 허용한다
    r"이상없이|(문제|오류|누락|빠짐|모호한(점|부분|옵션)|(누락된|빠진)(것|옵션))"
    r"(이|가|은|는|도)?없(이|습니다|음|었고|었습니다)"
    r"|담(았|겼)(습니다|고|으며|음)|담김|담겨있습니다"
    r"|(이동|선택)(했습니다|하였습니다|했고|했으며|했음)"
    r"|결제는(진행)?하지않았습니다"
    r"|(선택|요청)(한|하신)|(정상|성공)적으로"
    # 주문서는 장바구니 전 단계라 허용하지 않는다
    r"|(현재)?(장바구니)?페이지(주소|url)|장바구니(페이지)?|메뉴|옵션|모두|모든|배달|포장|입니다"
    r"|으로|에서|을|를|이|가|은|는|의|에|로|과|와|도|및|후"
    r"|[\0.,!:()'\"-]"
)
# 요청한 옵션이 없을 때는 "옵션 없이"도 정상이다
SAFE_WORDS_WITHOUT_OPTIONS = re.compile(rf"(추가|별도)?옵션없이|{SAFE_WORDS.pattern}")
URL = re.compile(r"https?://[A-Za-z0-9./?=&_%#:-]+")
ADDED_TO_CART = re.compile(r"담(았|겼|김)|장바구니(로|에)이동(했|하였)")
# 지운 자리의 앞뒤 글자가 붙어 다른 표현이 되지 않게 한다
SEPARATOR = "\0"


def _compact(value: str) -> str:
    return "".join(value.split()).lower()


def _order_status_from_result(result: str, menu_name: str, options: list[str]) -> str:
    """LLM 요약에서 옵션 문제를 찾는다. 담기지 않은 주문을 완료로 알리지 않도록 애매하면 확인 필요로 둔다."""
    if any(marker in result.lower() for marker in ENGLISH_REVIEW_MARKERS):
        return "option_review"

    # 공백을 지우면 뒤 단어가 주소에 붙으므로 주소부터 지운다
    text = _compact(URL.sub(SEPARATOR, result))
    if not any(marker in text for marker in KOREAN_REVIEW_MARKERS):
        return "cart_ready"

    # "뼈 없는 치킨"처럼 이름에 든 글자를 문제로 읽지 않는다. "없음" 같은 이름은 실제 문제와 구분할 수 없어 남긴다
    names = {_compact(name) for name in [menu_name, *options]}
    for name in sorted(names, key=len, reverse=True):
        if name and not name.startswith("없"):
            text = text.replace(name, SEPARATOR)
    safe_words = SAFE_WORDS if options else SAFE_WORDS_WITHOUT_OPTIONS
    unknown = safe_words.sub("", text)
    if unknown or not ADDED_TO_CART.search(text):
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
    cart_verified = runner_payload.get("cart_verified")
    if missing_options:
        status = "option_review"
    elif cart_verified is not None:
        status = "cart_ready" if cart_verified else "option_review"
    else:
        status = _order_status_from_result(result, menu_name, options)
    message = _message_for_order_status(status, menu_name)
    next_action = _next_action_for_status(status)
    if cart_verified is False and not missing_options:
        # 이미 담겼을 수 있어, 다시 담으라고 바로 안내하면 두 번 주문하게 된다
        message = f"{menu_name.strip() or '선택한 메뉴'}이 담겼는지 확인이 필요해요."
        site_notice = str(runner_payload.get("site_notice") or "")
        if site_notice:
            message = f"{message} BBQ 사이트 안내: {site_notice}"
        next_action = "BBQ 공식 사이트의 장바구니를 확인하고, 없을 때만 담아 주세요."
    if cart_verified is not None:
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
