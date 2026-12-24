import json
import subprocess
from unittest.mock import patch

from tools.prepare_bbq_order import prepare_bbq_order

RUN = "tools.prepare_bbq_order.run_browser_command"


def _completed(stdout: str, returncode: int = 0) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(
        args=[], returncode=returncode, stdout=stdout, stderr=""
    )


@patch(RUN)
def test_order_is_passed_to_the_runner_and_the_result_is_returned(mock_run) -> None:
    mock_run.return_value = _completed(
        json.dumps({"ok": True, "cart_verified": True, "current_url": "https://x/cart"})
    )
    details = [{"group_name": "음료 추가선택", "option_name": "콜라 1.25L"}]

    payload = json.loads(
        prepare_bbq_order.func(
            "황금올리브치킨",
            ["콜라 1.25L"],
            "delivery",
            {"session_id": "s1"},
            menu_category="후라이드",
            option_details=details,
        )
    )

    command = mock_run.call_args.args[0]
    assert "browser.run_playwright_order" in command
    assert json.loads(command[command.index("--order-json") + 1]) == {
        "menu_name": "황금올리브치킨",
        "menu_category": "후라이드",
        "options": ["콜라 1.25L"],
        "order_type": "delivery",
        "option_details": details,
    }
    # 안내 문구가 서로 다르면 계속 버튼이 뜨지 않는다
    checkpoint = command[command.index("--manual-checkpoint") + 1]
    assert mock_run.call_args.kwargs["manual_checkpoint"] == checkpoint
    assert mock_run.call_args.kwargs["session_id"] == "s1"

    assert payload["type"] == "order_status"
    assert payload["status"] == "cart_ready"
    assert payload["message"] == "황금올리브치킨이 장바구니에 담겼어요."
    assert payload["menu_name"] == "황금올리브치킨"
    assert payload["expected_options"] == ["콜라 1.25L"]
    assert payload["order_type"] == "delivery"
    assert payload["current_url"] == "https://x/cart"


@patch(RUN)
def test_last_json_is_read_from_noisy_output(mock_run) -> None:
    mock_run.return_value = _completed(
        '경고 {문구} {"ok": true, "cart_verified": true}'
    )

    payload = json.loads(prepare_bbq_order.func("치킨", [], "delivery", {}))

    assert payload["status"] == "cart_ready"


@patch(RUN)
def test_result_without_evidence_is_not_ready(mock_run) -> None:
    mock_run.return_value = _completed('{"ok": true}')

    payload = json.loads(prepare_bbq_order.func("치킨", [], "delivery", {}))

    assert payload["status"] == "option_review"


@patch(RUN)
def test_reason_the_runner_stopped_is_kept(mock_run) -> None:
    mock_run.return_value = _completed(
        '{"ok": false, "error": "메뉴를 찾지 못했어요."}'
    )

    payload = json.loads(prepare_bbq_order.func("치킨", [], "delivery", {}))

    assert payload == {"ok": False, "error": "메뉴를 찾지 못했어요."}


@patch(RUN)
def test_broken_runner_is_reported_as_a_failure(mock_run) -> None:
    for broken in (_completed("", returncode=1), _completed("JSON 아님")):
        mock_run.return_value = broken
        payload = json.loads(prepare_bbq_order.func("치킨", [], "delivery", {}))
        assert payload["ok"] is False
        assert "주문 준비" in payload["error"]


@patch(RUN, side_effect=subprocess.TimeoutExpired(cmd="order", timeout=1))
def test_timeout_asks_to_check_the_cart(_mock_run) -> None:
    assert "장바구니를 확인" in prepare_bbq_order.func("치킨", [], "delivery", {})


def test_manual_script_resumes_after_enter(capsys) -> None:
    from ordering.manual_checkpoint import manual_checkpoint_broker
    from scripts import prepare_order

    def fake_order(_menu, _options, _order_type, state):
        checkpoint = manual_checkpoint_broker.publish(
            state["session_id"], "로그인하세요"
        )
        return json.dumps({"resumed": checkpoint.resume_event.wait(timeout=5)})

    with (
        patch.object(prepare_order, "prepare_bbq_order") as order_tool,
        patch("builtins.input", return_value=""),
    ):
        order_tool.func = fake_order
        prepare_order.main(["--menu", "치킨"])

    assert '"resumed": true' in capsys.readouterr().out
