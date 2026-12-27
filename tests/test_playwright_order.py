"""연습용 페이지를 실제 Chromium으로 열어 Playwright 주문 흐름을 확인한다."""

import json
import os
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.browser
sync_api = pytest.importorskip("playwright.sync_api")

ROOT = Path(__file__).resolve().parents[1]
SHOP_URL = (ROOT / "tests/fixtures/bbq_shop.html").as_uri()
CHROMIUM = os.getenv("BBQ_ORDER_BROWSER_PATH")


@pytest.fixture
def page():
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=CHROMIUM, args=["--no-sandbox"]
        )
        yield browser.new_page()
        browser.close()


def _run(page, query="", **changes):
    from browser.playwright_order import OrderRequest, PlaywrightOrder

    values = {
        "menu_name": "황금올리브치킨",
        "menu_category": "후라이드",
        "options": ["콜라 1.25L"],
        "order_type": "delivery",
        "option_details": [],
    }
    order = PlaywrightOrder(
        OrderRequest.from_payload({**values, **changes}),
        url=SHOP_URL + query,
        timeout_ms=1500,
        short_wait_ms=500,
    )
    order.open_site(page)
    return order.add_to_cart(page)


def _cart(page) -> list[list[str]]:
    return page.evaluate("cart")


def test_adds_the_exact_menu_and_options_to_the_cart(page) -> None:
    result = _run(page)

    assert result["ok"] is True
    assert result["cart_verified"] is True
    assert result["missing_options"] == []
    assert "/cart" in result["current_url"]
    # 이름이 더 긴 "콤보"가 먼저 나와도 정확히 같은 메뉴를 고른다
    assert _cart(page) == [["황금올리브치킨™", "음료 추가선택:콜라1.25L"]]


def test_never_clicks_the_payment_button(page) -> None:
    _run(page)

    assert page.evaluate("window.paid") is None


def test_closes_a_popup_before_ordering(page) -> None:
    assert _run(page, "?popup")["cart_verified"] is True


def test_same_option_name_in_two_groups_selects_both(page) -> None:
    details = [
        {"group_name": "소스 추가선택", "option_name": "양념소스"},
        {"group_name": "사이드 추가선택", "option_name": "양념소스"},
    ]

    _run(page, options=["양념소스", "양념소스"], option_details=details)

    assert _cart(page)[0][1:] == ["소스 추가선택:양념소스", "사이드 추가선택:양념소스"]


def test_stops_when_the_sheet_has_only_one_of_two_same_named_options(page) -> None:
    from browser.playwright_order import OrderStepError

    details = [
        {"group_name": "소스 추가선택", "option_name": "양념소스"},
        {"group_name": "사이드 추가선택", "option_name": "양념소스"},
    ]

    with pytest.raises(OrderStepError, match="옵션이 고른 것과 달라"):
        _run(
            page,
            "?mergeoption",
            options=["양념소스", "양념소스"],
            option_details=details,
        )

    assert _cart(page) == []


def test_does_not_guess_when_the_same_option_is_in_two_groups(page) -> None:
    result = _run(page, options=["양념소스"])

    assert result["missing_options"] == ["양념소스"]
    assert page.locator(".on").count() == 0


@pytest.mark.parametrize("query", ["", "?emptygroup"])
def test_does_not_take_the_option_from_another_group(page, query) -> None:
    details = [{"group_name": "사이드 추가선택", "option_name": "콜라 1.25L"}]

    result = _run(page, query, option_details=details)

    assert result["missing_options"] == ["콜라 1.25L"]
    assert _cart(page) == []


def test_keeps_an_option_that_is_already_selected(page) -> None:
    result = _run(page, "?preselected")

    assert result["cart_verified"] is True
    assert _cart(page)[0][1:] == ["음료 추가선택:콜라1.25L"]


def test_reports_an_option_the_site_selected_by_itself(page) -> None:
    result = _run(page, "?preselected", options=[], option_details=[])

    assert result["extra_options"] == ["콜라1.25L"]


def test_cart_stays_verified_when_only_opening_the_cart_fails(page) -> None:
    result = _run(page, "?stuck")

    assert result["cart_verified"] is True
    assert len(_cart(page)) == 1


def test_option_that_does_not_turn_on_is_missing(page) -> None:
    result = _run(page, "?deadoption")

    assert result["missing_options"] == ["콜라 1.25L"]
    assert _cart(page) == []


def test_missing_option_stops_before_adding_to_the_cart(page) -> None:
    result = _run(page, options=["콜라 1.25L", "없는옵션"])

    assert result["missing_options"] == ["없는옵션"]
    assert result["cart_verified"] is False
    assert _cart(page) == []


@pytest.mark.parametrize(
    ("query", "message"),
    [
        ("?required", "필수 옵션"),
        ("?refused", "필수 옵션을 선택해주세요"),
        ("?leftover", "주문서에 다른 메뉴"),
        ("?quantity=2", "주문서에 다른 메뉴"),
        ("?late=400&same", "주문서에 다른 메뉴"),
        ("?othermenu", "메뉴가 보이지 않아"),
        ("?dropoption", "옵션이 고른 것과 달라"),
        ("?addoption", "옵션이 고른 것과 달라"),
        ("?unreadable", "주문서 내용을 확인하지 못해"),
        ("?restless", "계속 바뀌어"),
        ("?switched=takeout", "배달 주문"),
        ("?switched=", "배달 주문"),
    ],
)
def test_stops_before_the_cart_and_explains_why(page, query, message) -> None:
    from browser.playwright_order import OrderStepError

    with pytest.raises(OrderStepError, match=message):
        _run(page, query)

    assert _cart(page) == []


@pytest.mark.parametrize("options", [[], ["콜라 1.25L"]])
@pytest.mark.parametrize("delay_ms", [100, 400, 800])
def test_order_sheet_left_from_before_is_noticed_even_when_late(
    page, delay_ms, options
) -> None:
    from browser.playwright_order import OrderStepError

    with pytest.raises(OrderStepError, match="주문서에 다른 메뉴"):
        _run(page, f"?late={delay_ms}", options=options)

    assert _cart(page) == []


def test_restarts_the_order_type_lost_during_login(page) -> None:
    result = _run(page, "?lost")

    assert result["cart_verified"] is True
    assert "mealType=delivery" in result["current_url"]


@pytest.mark.parametrize(
    "query", ["?othermenu", "?dropoption", "?unreadable", "?restless", "?quantity=2"]
)
def test_asks_to_empty_the_sheet_the_order_was_left_in(page, query) -> None:
    from browser.playwright_order import OrderStepError

    with pytest.raises(OrderStepError, match="비운 뒤 다시 주문"):
        _run(page, query)


def test_unknown_menu_is_reported_by_name(page) -> None:
    from browser.playwright_order import OrderStepError

    with pytest.raises(OrderStepError, match="없는메뉴"):
        _run(page, menu_name="없는메뉴")


def test_unrelated_alert_does_not_hide_a_successful_order(page) -> None:
    assert _run(page, "?notice")["cart_verified"] is True


@pytest.mark.parametrize(
    ("query", "notice"),
    [
        ("?silent", ""),
        ("?silent&linked", ""),
        ("?closed", "지금은 주문할 수 없는 매장입니다."),
    ],
)
def test_cart_is_not_reported_ready_without_evidence(page, query, notice) -> None:
    result = _run(page, query)

    assert result["cart_verified"] is False
    assert result["site_notice"] == notice


def test_missing_browser_explains_how_to_install(tmp_path) -> None:
    from ordering.runner import build_playwright_command, build_runner_env

    order = {"menu_name": "치킨", "options": [], "order_type": "delivery"}
    result = subprocess.run(
        build_playwright_command(order, "직접 로그인하세요"),
        cwd=ROOT,
        env=build_runner_env()
        | {
            "BBQ_ORDER_PROFILE_DIR": str(tmp_path / "profile"),
            "BBQ_ORDER_BROWSER_PATH": str(tmp_path / "없는브라우저"),
        },
        input="",
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert "playwright install chromium" in json.loads(result.stdout)["error"]


def test_runner_waits_for_the_user_and_leaves_the_browser_open(tmp_path) -> None:
    """서버가 부르는 방식 그대로 실행해, 멈춤·재개와 브라우저 유지까지 확인한다."""
    from browser.chrome_session import ChromeSession
    from ordering.runner import build_playwright_command, build_runner_env

    order = {
        "menu_name": "황금올리브치킨",
        "menu_category": "후라이드",
        "options": [],
        "order_type": "pickup",
    }
    command = build_playwright_command(order, "직접 로그인하세요")
    env = build_runner_env() | {
        "BBQ_ORDER_PROFILE_DIR": str(tmp_path / "profile"),
        "BBQ_ORDER_URL": SHOP_URL,
        "BBQ_ORDER_HEADLESS": "true",
    }
    process = subprocess.Popen(
        command,
        cwd=ROOT,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    session = ChromeSession(tmp_path / "profile", executable="", headless=True)
    try:
        assert process.stderr is not None
        seen = []
        for line in process.stderr:
            seen.append(line)
            if "직접 로그인하세요" in line:
                break
        assert process.poll() is None, "".join(seen)

        stdout, stderr = process.communicate("\n", timeout=40)

        payload = json.loads(stdout)
        assert payload["cart_verified"] is True, stderr
        assert process.returncode == 0
        assert session.running_endpoint() is not None
    finally:
        process.kill()
        endpoint = session.running_endpoint()
        if endpoint:
            with sync_api.sync_playwright() as playwright:
                browser = playwright.chromium.connect_over_cdp(endpoint)
                browser.new_browser_cdp_session().send("Browser.close")
