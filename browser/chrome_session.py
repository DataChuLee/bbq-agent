"""주문이 끝나도 닫히지 않는 브라우저를 띄우고, 필요할 때만 연결한다."""

from __future__ import annotations

import http.client
import json
import subprocess
import sys
import time
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page, Playwright

START_TIMEOUT_SECONDS = 20


class ChromeSession:
    """Playwright가 직접 띄운 브라우저는 프로세스와 함께 닫힌다. 사용자가 결제를 이어가야 하므로 따로 띄운다."""

    def __init__(self, profile_dir: Path, *, executable: str, headless: bool) -> None:
        self._profile_dir = profile_dir
        self._executable = executable
        self._headless = headless
        self._target_id = ""

    def running_endpoint(self) -> str | None:
        """이 프로필로 이미 떠 있는 브라우저의 주소. 없으면 None."""
        port_file = self._profile_dir / "DevToolsActivePort"
        try:
            port, path = port_file.read_text(encoding="utf-8").splitlines()[:2]
            endpoint = f"http://127.0.0.1:{port}"
            # 회사 프록시 설정이 있어도 내 컴퓨터로 바로 연결한다
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(f"{endpoint}/json/version", timeout=2) as response:
                debugger_url = str(json.load(response).get("webSocketDebuggerUrl"))
        except (OSError, ValueError, AttributeError, http.client.HTTPException):
            return None
        # 브라우저가 꺼진 뒤 같은 포트를 다른 프로그램이 쓸 수 있어, 고유 경로까지 같을 때만 믿는다
        return endpoint if debugger_url.endswith(path) else None

    def ensure_running(self) -> str:
        endpoint = self.running_endpoint()
        if endpoint:
            return endpoint

        self._profile_dir.mkdir(parents=True, exist_ok=True)
        (self._profile_dir / "DevToolsActivePort").unlink(missing_ok=True)
        subprocess.Popen(
            self._command(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            **_detached_options(),
        )
        deadline = time.monotonic() + START_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            endpoint = self.running_endpoint()
            if endpoint:
                return endpoint
            time.sleep(0.2)
        raise RuntimeError("주문용 브라우저를 열지 못했어요.")

    @contextmanager
    def page(self, playwright: Playwright) -> Iterator[Page]:
        """블록을 나가면 연결만 끊는다. 연결된 동안에는 사이트의 확인 창이 자동으로 닫혀 사용자가 쓸 수 없다."""
        browser = playwright.chromium.connect_over_cdp(self.ensure_running())
        try:
            yield self._current_page(browser)
        finally:
            browser.close()

    def _current_page(self, browser: Browser) -> Page:
        context = browser.contexts[0]
        if not self._target_id:
            page = context.new_page()
            self._target_id = _target_id(page)
            return page
        for page in context.pages:
            if _target_id(page) == self._target_id:
                return page
        raise RuntimeError("주문하던 브라우저 탭이 닫혔어요. 다시 주문해 주세요.")

    def _command(self) -> list[str]:
        command = [
            self._executable,
            f"--user-data-dir={self._profile_dir}",
            "--remote-debugging-port=0",
            "--no-first-run",
            "--no-default-browser-check",
            # 창이 좁으면 버튼 구성이 다른 모바일 화면이 나온다
            "--window-size=1400,1000",
        ]
        return [*command, "--headless=new"] if self._headless else command


def _target_id(page: Page) -> str:
    session = page.context.new_cdp_session(page)
    try:
        return str(session.send("Target.getTargetInfo")["targetInfo"]["targetId"])
    finally:
        session.detach()


def _detached_options() -> dict[str, Any]:
    if sys.platform == "win32":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        return {"creationflags": flags}
    return {"start_new_session": True}
