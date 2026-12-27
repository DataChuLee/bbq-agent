"""브라우저 없이 확인할 수 있는 주문 실행기 동작. CI의 기본 테스트에서 돌아간다."""

import subprocess
import sys
import time
from pathlib import Path

import pytest

from browser.playwright_order import OrderRequest, OrderStepError
from browser.profile_lock import profile_lock

ROOT = Path(__file__).resolve().parents[1]
HOLD_LOCK = """
import sys
from pathlib import Path
from browser.profile_lock import profile_lock
with profile_lock(Path(sys.argv[1])):
    print("locked", flush=True)
    input()
"""


def test_request_keeps_the_same_option_name_from_two_groups() -> None:
    request = OrderRequest.from_payload(
        {
            "menu_name": "치킨",
            "options": ["양념소스", "양념 소스", "콜라"],
            "option_details": [
                {"group_name": "소스", "option_name": "양념소스"},
                {"group_name": "사이드", "option_name": "양념소스"},
            ],
        }
    )

    assert request.options == [
        ("소스", "양념소스"),
        ("사이드", "양념 소스"),
        ("", "콜라"),
    ]


def test_second_order_is_refused_while_another_is_running(tmp_path) -> None:
    first = subprocess.Popen(
        [sys.executable, "-c", HOLD_LOCK, str(tmp_path)],
        cwd=ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert first.stdout is not None
        assert first.stdout.readline().strip() == "locked"
        with pytest.raises(OrderStepError, match="다른 주문"), profile_lock(tmp_path):
            pass
    finally:
        first.kill()
        first.communicate()

    # 강제로 끝난 주문이 다음 주문을 막으면 안 된다. Windows는 잠금이 풀리기까지 잠깐 걸린다
    for attempt in range(50):
        try:
            with profile_lock(tmp_path):
                break
        except OrderStepError:
            assert attempt < 49
            time.sleep(0.1)


def test_python_running_the_tests_is_the_one_used_for_orders() -> None:
    from ordering.runner import build_playwright_command

    assert build_playwright_command({}, "안내")[0] == sys.executable


def test_port_file_left_by_another_program_is_not_trusted(tmp_path) -> None:
    import http.server
    import threading

    from browser.chrome_session import ChromeSession

    class OtherProgram(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"webSocketDebuggerUrl": "ws://127.0.0.1/devtools/b"}')

        def log_message(self, *_args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), OtherProgram)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port_file = tmp_path / "DevToolsActivePort"
    port_file.write_text(f"{server.server_port}\n/devtools/a", encoding="utf-8")
    session = ChromeSession(tmp_path, executable="", headless=True)
    try:
        assert session.running_endpoint() is None
        port_file.write_text(f"{server.server_port}\n/devtools/b", encoding="utf-8")
        assert session.running_endpoint() is not None
    finally:
        server.shutdown()


def test_port_reused_by_a_non_http_program_is_not_trusted(tmp_path) -> None:
    import socketserver
    import threading

    from browser.chrome_session import ChromeSession

    class NotHttp(socketserver.BaseRequestHandler):
        def handle(self):
            self.request.recv(1024)
            self.request.sendall(b"hello\r\n")

    with socketserver.TCPServer(("127.0.0.1", 0), NotHttp) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        port_file = tmp_path / "DevToolsActivePort"
        port_file.write_text(
            f"{server.server_address[1]}\n/devtools/a", encoding="utf-8"
        )
        session = ChromeSession(tmp_path, executable="", headless=True)
        assert session.running_endpoint() is None
        server.shutdown()
