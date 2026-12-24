import subprocess
import sys

import pytest

from ordering.instructions import build_resume_task
from ordering.order_status import build_order_status
from ordering.runner import (
    BROWSER_RUNNER,
    PROJECT_ROOT,
    build_playwright_command,
    build_runner_env,
)


def _status(
    result: str,
    menu_name: str = "황금올리브",
    options: list[str] | None = None,
    missing_options: list[str] | None = None,
) -> str:
    payload = {"result": result, "missing_options": missing_options or []}
    order = build_order_status(payload, menu_name, options or [], "delivery")
    return str(order["status"])


@pytest.mark.parametrize(
    "result",
    [
        "Cart is ready",
        "장바구니에 담았습니다.",
        "장바구니에 문제 없이 담았습니다.",
        "문제없이 담겼습니다.",
        "누락된 옵션이 없습니다. 장바구니로 이동했습니다.",
        "모호한 옵션 없이 모두 담았습니다.",
        "추가 옵션 없이 장바구니에 담았습니다.",
    ],
)
def test_order_status_success_summary_returns_cart_ready(result: str) -> None:
    assert _status(result) == "cart_ready"


@pytest.mark.parametrize(
    "result",
    [
        "콜라 1.25L 옵션이 없습니다.",
        "콜라 1.25L는 더 이상 없습니다.",
        "문제 없이 메뉴를 골랐지만 콜라 1.25L가 없습니다.",
        "콜라 옵션이 모호합니다.",
        "콜라 옵션 없이 담았습니다.",
        # 이름을 지운 자리에서 앞뒤 글자가 붙어 무해한 표현이 되면 안 된다
        "누락된 옵션 콜라 1.25L이 없습니다",
        "누락된 옵션은 콜라 1.25L 없음",
        # 무해한 표현이 있어도 실패가 함께 적혀 있으면 확인이 필요하다
        "문제 없이 메뉴를 선택했지만 콜라 1.25L를 담지 못했습니다",
        "모호한 옵션 없이 진행했으나 장바구니 담기에 실패했습니다",
        "문제 없이 메뉴를 골랐지만 콜라 1.25L가 선택되지 않았습니다",
        "문제 없이 치킨을 담았고 콜라 1.25L는 제외했습니다",
        "모호한 옵션 없이 모두 선택했습니다",
        "문제 없이 치킨을 담았고 콜라 1.25L는 건너뛰었습니다",
        "문제 없이 황금올리브를 담았습니다. 콜라 1.25L는 누락되었습니다.",
        "문제 없이 황금올리브를 담았습니다. 누락된 옵션: 콜라 1.25L",
        "황금올리브는 문제 없이 담았지만 콜라 1.25L는 빠졌습니다.",
        "문제 없이 황금올리브를 담았습니다. 콜라 1.25L는 매진입니다.",
        "문제 없이 황금올리브만 담았습니다.",
        "이상 없이 콜라 1.5L로 담았습니다.",
        "문제 없이 담겼는지 확인 바랍니다.",
        "문제 없이 담았습니다. 결제 전 콜라 1.25L가 선택되지 않았습니다.",
        "문제 없이 담았습니다. https://www.bbq.co.kr/cart Coke 1.25L sold out",
        "문제 없이 담았습니다. 현재 옵션 페이지입니다.",
        "문제 없이 주문서에 담았습니다.",
        "문제 없이 담았습니다. 콜라 1.25L는 이 이상 없습니다.",
        "문제가 없는지 확인이 필요합니다",
        "재고가 1개 이상 없습니다",
        "더는 이상 없습니다",
        "Option is unavailable: Coke",
        "option is ambiguous",
        "option unavailable",
        "ambiguous option",
        "missing option",
        "not selected",
    ],
)
def test_order_status_option_problem_returns_option_review(result: str) -> None:
    assert _status(result, options=["콜라 1.25L"]) == "option_review"


def test_order_status_required_option_missing_returns_option_review() -> None:
    assert _status("필수 옵션 없이는 담을 수 없습니다") == "option_review"
    assert _status("필수 옵션 없이 담으려다 실패했습니다") == "option_review"
    assert _status("필수 옵션 없이 진행했습니다") == "option_review"
    assert _status("필수 선택 옵션 없이 담았습니다") == "option_review"
    assert _status("사이즈 옵션 없이 담았습니다") == "option_review"


def test_order_status_success_with_options_returns_cart_ready() -> None:
    result = "콜라 1.25L를 문제 없이 담았습니다. 결제는 진행하지 않았습니다."
    assert _status(result, options=["콜라 1.25L"]) == "cart_ready"
    result = (
        "황금올리브와 콜라 1.25L를 오류 없이 장바구니에 담았습니다. "
        "현재 페이지 URL: https://www.bbq.co.kr/order/cart"
    )
    assert _status(result, options=["콜라 1.25L"]) == "cart_ready"


def test_order_status_overlapping_names_returns_cart_ready() -> None:
    assert _status("순살 없음을 담았습니다", "순살", ["순살 없음"]) == "cart_ready"


def test_order_status_option_named_none_keeps_real_problem() -> None:
    assert _status("콜라가 없음", options=["없음"]) == "option_review"


def test_order_status_name_containing_marker_returns_cart_ready() -> None:
    result = "뼈없는 치킨과 양념 없는 소스를 장바구니에 담았습니다."
    assert _status(result, "뼈 없는 치킨", ["양념 없는 소스"]) == "cart_ready"


def test_order_status_missing_options_override_success_summary() -> None:
    assert _status("Cart is ready", missing_options=["콜라"]) == "option_review"


def test_resume_task_menu_variant_warns_against_base_menu() -> None:
    task = build_resume_task("황금올리브 핫크리스피", [], "delivery", "후라이드")
    assert (
        "Do not select 황금올리브 when the selected menu is 황금올리브 핫크리스피."
        in task
    )
    assert "- no extra options" in task


def test_resume_task_without_option_details_lists_option_names() -> None:
    task = build_resume_task("황금올리브", ["콜라 1.25L"], "pickup", "")
    assert "- unknown group -> 콜라 1.25L (compact=콜라1.25L" in task
    assert "Menu category tab: unknown" in task


def _playwright_status(**payload: object) -> dict[str, object]:
    return build_order_status(
        {"ok": True, **payload}, menu_name="치킨", options=[], order_type="delivery"
    )


def test_order_status_trusts_verified_cart_without_a_summary() -> None:
    assert _playwright_status(cart_verified=True)["status"] == "cart_ready"


def test_order_status_unverified_cart_warns_about_ordering_twice() -> None:
    status = _playwright_status(cart_verified=False)

    assert status["status"] == "option_review"
    assert "담겼는지 확인" in str(status["message"])
    assert "없을 때만" in str(status["next_action"])


def test_order_status_missing_option_asks_to_check_options() -> None:
    status = _playwright_status(cart_verified=False, missing_options=["콜라"])

    assert status["status"] == "option_review"
    assert "옵션 확인" in str(status["message"])


@pytest.mark.parametrize(
    "command",
    [
        [sys.executable, str(BROWSER_RUNNER)],
        build_playwright_command({}, "안내")[:3],
    ],
)
def test_order_runner_starts_the_way_the_server_calls_it(command: list[str]) -> None:
    result = subprocess.run(
        [*command, "--help"],
        cwd=PROJECT_ROOT,
        env=build_runner_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr


def test_message_names_options_the_site_selected_by_itself() -> None:
    status = _playwright_status(cart_verified=True, extra_options=["한마리"])

    assert status["status"] == "cart_ready"
    assert "한마리" in str(status["message"])


def test_message_passes_on_what_the_site_said() -> None:
    status = _playwright_status(cart_verified=False, site_notice="영업이 끝났습니다.")

    assert "영업이 끝났습니다." in str(status["message"])


def test_playwright_order_reminds_to_close_the_window() -> None:
    assert "창을 닫아" in str(_playwright_status(cart_verified=True)["next_action"])
