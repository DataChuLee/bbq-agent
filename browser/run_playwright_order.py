"""Playwright 주문 실행기. 서버가 별도 프로세스로 부르고, 결과를 JSON 한 줄로 출력한다."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from browser.chrome_session import ChromeSession
from browser.playwright_order import (
    BBQ_URL,
    OrderRequest,
    OrderStepError,
    PlaywrightOrder,
)
from browser.profile_lock import profile_lock

DEFAULT_PROFILE_DIR = Path(__file__).resolve().parent / ".playwright-profile"
INSTALL_GUIDE = (
    "주문용 브라우저가 설치되지 않았어요. "
    "`pip install -r requirements-order.txt`와 "
    "`python -m playwright install chromium`을 실행해 주세요."
)


def _wait_for_user(message: str) -> None:
    # 서버는 이 안내가 stderr에 보이면 채팅에 계속 버튼을 띄우고, 누르면 Enter를 보낸다
    print(message, file=sys.stderr, flush=True)
    input()


def run_order(order: dict[str, Any], manual_checkpoint: str) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    flow = PlaywrightOrder(
        OrderRequest.from_payload(order), url=os.getenv("BBQ_ORDER_URL", BBQ_URL)
    )
    profile_dir = Path(os.getenv("BBQ_ORDER_PROFILE_DIR", str(DEFAULT_PROFILE_DIR)))
    with profile_lock(profile_dir), sync_playwright() as playwright:
        executable = (
            os.getenv("BBQ_ORDER_BROWSER_PATH") or playwright.chromium.executable_path
        )
        if not Path(executable).is_file():
            raise OrderStepError(INSTALL_GUIDE)
        chrome = ChromeSession(
            profile_dir,
            executable=executable,
            headless=os.getenv("BBQ_ORDER_HEADLESS", "").lower() == "true",
        )
        with chrome.page(playwright) as page:
            flow.open_site(page)
        _wait_for_user(manual_checkpoint)
        with chrome.page(playwright) as page:
            return flow.add_to_cart(page)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order-json", required=True)
    parser.add_argument("--manual-checkpoint", required=True)
    args = parser.parse_args()

    try:
        payload = run_order(json.loads(args.order_json), args.manual_checkpoint)
    except ModuleNotFoundError as exc:
        if exc.name != "playwright":
            raise
        payload = {"ok": False, "error": INSTALL_GUIDE}
    except OrderStepError as exc:
        payload = {"ok": False, "error": str(exc)}
    except Exception as exc:
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
        payload = {
            "ok": False,
            "error": "주문 준비 중 문제가 생겼어요. 열려 있는 브라우저에서 이어서 주문해 주세요.",
        }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
