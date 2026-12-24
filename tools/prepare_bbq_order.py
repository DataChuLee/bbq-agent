from __future__ import annotations

import json
import os
import subprocess
from typing import Annotated, Any

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from ordering.instructions import build_order_task, build_resume_task
from ordering.order_status import build_order_status
from ordering.runner import (
    BROWSER_PYTHON,
    BROWSER_RUNNER,
    PROJECT_ROOT,
    build_playwright_command,
    build_runner_env,
    parse_runner_output,
    run_browser_command,
    uses_playwright,
)

DEFAULT_TIMEOUT_SECONDS = 300
DEFAULT_MAX_STEPS = 20
DEFAULT_MODEL = "gpt-4.1-mini"
MANUAL_CHECKPOINT_MESSAGE = (
    "브라우저에서 BBQ 로그인과 주소 입력/검색/선택을 직접 완료하세요. "
    "완료 후 이 화면의 계속 버튼을 누르면 주문 준비를 이어갑니다."
)


def _failure(error: str, **extra: str) -> str:
    payload: dict[str, object] = {"ok": False, "error": error, "result": ""}
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


@tool
def prepare_bbq_order(
    menu_name: str,
    options: list[str],
    order_type: str,
    state: Annotated[dict, InjectedState],
    menu_category: str = "",
    option_details: list[dict[str, Any]] | None = None,
) -> str:
    """Open BBQ in browser-use and prepare the selected menu/options for user checkout."""
    order = {
        "menu_name": menu_name,
        "menu_category": menu_category,
        "options": options,
        "order_type": order_type,
        "option_details": option_details or [],
    }
    if uses_playwright():
        command = build_playwright_command(order, MANUAL_CHECKPOINT_MESSAGE)
        return _run_order(command, order, state)

    if not BROWSER_PYTHON.exists():
        return _failure("browser-use python was not found", path=str(BROWSER_PYTHON))
    if not BROWSER_RUNNER.exists():
        return _failure("browser runner was not found", path=str(BROWSER_RUNNER))

    model = os.getenv("BROWSER_USE_LLM_MODEL", DEFAULT_MODEL)
    max_steps = os.getenv("BBQ_ORDER_MAX_STEPS", str(DEFAULT_MAX_STEPS))
    command = [
        str(BROWSER_PYTHON),
        str(BROWSER_RUNNER),
        "--order-json",
        json.dumps(order, ensure_ascii=False),
        "--task",
        build_order_task(menu_name, options, order_type, menu_category),
        "--model",
        model,
        "--max-steps",
        max_steps,
        "--headed",
        "--keep-open-on-completion",
        "--manual-checkpoint",
        MANUAL_CHECKPOINT_MESSAGE,
        "--resume-task",
        build_resume_task(
            menu_name, options, order_type, menu_category, option_details
        ),
    ]
    return _run_order(command, order, state)


def _run_order(command: list[str], order: dict[str, Any], state: dict) -> str:
    timeout = int(os.getenv("BBQ_ORDER_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS)))
    try:
        completed = run_browser_command(
            command,
            cwd=PROJECT_ROOT,
            env=build_runner_env(),
            timeout=timeout,
            session_id=str(state.get("session_id") or ""),
            manual_checkpoint=MANUAL_CHECKPOINT_MESSAGE,
        )
    except subprocess.TimeoutExpired:
        if uses_playwright():
            return _failure(
                "주문 준비 시간이 지났어요. 열려 있는 브라우저에서 장바구니를 확인해 주세요."
            )
        return _failure("browser runner timed out")

    stdout = completed.stdout.strip()
    if completed.returncode != 0:
        return _failure(
            "browser runner failed",
            stdout=stdout,
            stderr=(completed.stderr or "").strip(),
        )

    try:
        payload = parse_runner_output(stdout)
    except json.JSONDecodeError:
        return _failure(
            "browser runner returned invalid JSON",
            stdout=stdout,
            stderr=(completed.stderr or "").strip(),
        )

    if payload.get("ok"):
        if uses_playwright():
            # 결과가 빠졌을 때 완료로 해석되지 않게 한다
            payload.setdefault("cart_verified", False)
        payload = build_order_status(
            payload,
            menu_name=order["menu_name"],
            options=order["options"],
            order_type=order["order_type"],
        )

    return json.dumps(payload, ensure_ascii=False)
