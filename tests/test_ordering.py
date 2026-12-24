import subprocess

from ordering.order_status import build_order_status
from ordering.runner import (
    PROJECT_ROOT,
    build_playwright_command,
    build_runner_env,
)


def _status(**payload: object) -> dict[str, object]:
    return build_order_status(
        {"ok": True, **payload}, menu_name="치킨", options=[], order_type="delivery"
    )


def test_order_status_trusts_verified_cart() -> None:
    assert _status(cart_verified=True)["status"] == "cart_ready"


def test_order_status_without_evidence_is_not_ready() -> None:
    assert _status(result="장바구니에 담았습니다.")["status"] == "option_review"


def test_order_status_unverified_cart_warns_about_ordering_twice() -> None:
    status = _status(cart_verified=False)

    assert status["status"] == "option_review"
    assert "담겼는지 확인" in str(status["message"])
    assert "없을 때만" in str(status["next_action"])


def test_order_status_missing_option_asks_to_check_options() -> None:
    status = _status(cart_verified=False, missing_options=["콜라"])

    assert status["status"] == "option_review"
    assert "옵션 확인" in str(status["message"])


def test_order_status_missing_option_overrides_verified_cart() -> None:
    status = _status(cart_verified=True, missing_options=["콜라"])

    assert status["status"] == "option_review"


def test_order_runner_starts_the_way_the_server_calls_it() -> None:
    result = subprocess.run(
        [*build_playwright_command({}, "안내")[:3], "--help"],
        cwd=PROJECT_ROOT,
        env=build_runner_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr


def test_message_names_options_the_site_selected_by_itself() -> None:
    status = _status(cart_verified=True, extra_options=["한마리"])

    assert status["status"] == "cart_ready"
    assert "한마리" in str(status["message"])


def test_message_passes_on_what_the_site_said() -> None:
    status = _status(cart_verified=False, site_notice="영업이 끝났습니다.")

    assert "영업이 끝났습니다." in str(status["message"])


def test_order_reminds_to_close_the_window() -> None:
    assert "창을 닫아" in str(_status(cart_verified=True)["next_action"])
