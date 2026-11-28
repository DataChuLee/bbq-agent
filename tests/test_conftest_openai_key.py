import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# conftest를 import한 직후의 키 값을 출력한다. 이 테스트 프로세스의 환경을 더럽히지 않게 별도 프로세스로 본다
PROBE = "import os, tests.conftest; print(os.environ.get('OPENAI_API_KEY', ''))"


def _key_after_conftest(env: dict[str, str]) -> str:
    result = subprocess.run(
        [sys.executable, "-c", PROBE],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def test_conftest_sets_placeholder_when_key_missing() -> None:
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    assert _key_after_conftest(env) == "test-placeholder"


def test_conftest_keeps_existing_key() -> None:
    env = {**os.environ, "OPENAI_API_KEY": "already-set"}
    assert _key_after_conftest(env) == "already-set"
