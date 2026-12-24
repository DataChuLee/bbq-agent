"""browser/ 실행기를 별도 프로세스로 돌리고, 사용자 확인이 필요하면 재개 신호를 기다린다."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

from ordering.manual_checkpoint import (
    ManualCheckpointBroker,
    manual_checkpoint_broker,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BROWSER_DIR = PROJECT_ROOT / "browser"
BROWSER_PYTHON = BROWSER_DIR / ".venv" / "Scripts" / "python.exe"
BROWSER_RUNNER = BROWSER_DIR / "run_browser_task.py"
PLAYWRIGHT_ENGINE = "playwright"


def uses_playwright() -> bool:
    return os.getenv("BBQ_ORDER_ENGINE", "").strip().lower() == PLAYWRIGHT_ENGINE


def build_playwright_command(
    order: dict[str, Any], manual_checkpoint: str
) -> list[str]:
    return [
        sys.executable,
        "-m",
        "browser.run_playwright_order",
        "--order-json",
        json.dumps(order, ensure_ascii=False),
        "--manual-checkpoint",
        manual_checkpoint,
    ]


def build_runner_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    # 파일 경로로 실행하면 저장소 최상위가 import 경로에 없어 browser 패키지를 찾지 못한다
    env["PYTHONPATH"] = os.pathsep.join(
        filter(None, [str(PROJECT_ROOT), env.get("PYTHONPATH", "")])
    )
    env["BROWSER_USE_CONFIG_DIR"] = str(BROWSER_DIR / ".config" / "browseruse")
    env["BROWSER_USE_HOME"] = str(BROWSER_DIR / ".browser-use")
    env["PATH"] = (
        f"{BROWSER_DIR / '.venv' / 'Scripts'}{os.pathsep}{env.get('PATH', '')}"
    )
    return env


def parse_runner_output(stdout: str) -> dict[str, Any]:
    try:
        payload = json.loads(stdout)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for index in range(len(stdout) - 1, -1, -1):
        if stdout[index] != "{":
            continue
        try:
            payload, _end = decoder.raw_decode(stdout[index:].strip())
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            return payload

    raise json.JSONDecodeError("no JSON object found", stdout, 0)


def _read_stream(stream, chunks: list[str]) -> None:
    if stream is None:
        return

    while True:
        chunk = stream.readline()
        if not chunk:
            break
        chunks.append(chunk)


def _read_stderr_and_publish_checkpoint(
    stream,
    chunks: list[str],
    process,
    session_id: str,
    manual_checkpoint: str,
    timeout: int,
    broker: ManualCheckpointBroker,
) -> None:
    if stream is None:
        return

    checkpoint_sent = False
    while True:
        chunk = stream.readline()
        if not chunk:
            break
        chunks.append(chunk)
        if not session_id or checkpoint_sent or manual_checkpoint not in chunk:
            continue

        checkpoint_sent = True
        checkpoint = broker.publish(session_id, manual_checkpoint)
        if not checkpoint.resume_event.wait(timeout=timeout):
            broker.clear(session_id, checkpoint.run_id)
            process.kill()
            return

        if process.stdin is not None:
            process.stdin.write("\n")
            process.stdin.flush()


def run_browser_command(
    command: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout: int,
    session_id: str,
    manual_checkpoint: str,
    popen_factory=subprocess.Popen,
    broker: ManualCheckpointBroker = manual_checkpoint_broker,
) -> subprocess.CompletedProcess:
    process = popen_factory(
        command,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    stdout_chunks: list[str] = []
    stderr_chunks: list[str] = []
    stdout_thread = threading.Thread(
        target=_read_stream,
        args=(process.stdout, stdout_chunks),
        daemon=True,
    )
    stderr_thread = threading.Thread(
        target=_read_stderr_and_publish_checkpoint,
        args=(
            process.stderr,
            stderr_chunks,
            process,
            session_id,
            manual_checkpoint,
            timeout,
            broker,
        ),
        daemon=True,
    )

    stdout_thread.start()
    stderr_thread.start()

    try:
        returncode = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout_thread.join(timeout=1)
        stderr_thread.join(timeout=1)
        raise

    stdout_thread.join(timeout=1)
    stderr_thread.join(timeout=1)

    return subprocess.CompletedProcess(
        args=command,
        returncode=returncode,
        stdout="".join(stdout_chunks),
        stderr="".join(stderr_chunks),
    )
