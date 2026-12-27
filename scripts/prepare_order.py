"""
Manual CLI for testing tools.prepare_bbq_order directly.

Examples:
    venv\\Scripts\\python.exe -m scripts.prepare_order --menu "황금올리브"
    venv\\Scripts\\python.exe -m scripts.prepare_order --menu "황금올리브" --option "콜라 1.25L" --order-type delivery
"""

from __future__ import annotations

import argparse
import json
import threading
from queue import Queue
from typing import Any

from ordering.manual_checkpoint import manual_checkpoint_broker
from tools.prepare_bbq_order import prepare_bbq_order

SESSION_ID = "manual-prepare-order"
DEFAULT_MENU = "\ud669\uae08\uc62c\ub9ac\ube0c"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the prepare_bbq_order tool directly."
    )
    parser.add_argument(
        "--menu",
        default=DEFAULT_MENU,
        help="Final selected BBQ menu name.",
    )
    parser.add_argument(
        "--option",
        action="append",
        default=[],
        help="Selected option. Repeat this flag for multiple options.",
    )
    parser.add_argument(
        "--order-type",
        choices=("delivery", "pickup"),
        default="delivery",
        help="Order type to prepare.",
    )
    return parser.parse_args(argv)


def _pretty_json(raw: str) -> str:
    try:
        return json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
    except json.JSONDecodeError:
        return raw


def _resume_on_enter(checkpoints: Queue[dict[str, Any]]) -> None:
    """채팅의 계속 버튼 대신, 터미널에서 Enter를 누르면 주문을 이어간다."""
    print(checkpoints.get()["checkpoint"]["message"])
    input("브라우저에서 마친 뒤 Enter를 누르세요: ")
    manual_checkpoint_broker.resume(SESSION_ID)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    # 이 실행을 구분하는 이름이 없으면 재개 신호가 전달되지 않아 로그인 단계에서 멈춘다
    # 주문을 시작하기 전에 등록해야 로그인 안내를 놓치지 않는다
    checkpoints = manual_checkpoint_broker.listen(SESSION_ID)
    threading.Thread(target=_resume_on_enter, args=(checkpoints,), daemon=True).start()
    result = prepare_bbq_order.func(
        args.menu, args.option, args.order_type, {"session_id": SESSION_ID}
    )
    print(_pretty_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
