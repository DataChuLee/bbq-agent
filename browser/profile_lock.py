"""로그인 프로필 하나로 두 주문이 동시에 실행되지 않게 막는다."""

from __future__ import annotations

import contextlib
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import IO

from browser.playwright_order import OrderStepError

LOCK_FILE_NAME = "bbq-order.lock"


@contextmanager
def profile_lock(profile_dir: Path) -> Iterator[None]:
    """운영체제 잠금이라, 주문이 강제로 끝나도 저절로 풀린다."""
    profile_dir.mkdir(parents=True, exist_ok=True)
    with (profile_dir / LOCK_FILE_NAME).open("a+b") as lock_file:
        try:
            _lock(lock_file)
        except OSError as exc:
            raise OrderStepError(
                "다른 주문을 준비하고 있어요. 끝난 뒤 다시 주문해 주세요."
            ) from exc
        try:
            yield
        finally:
            _unlock(lock_file)


def _lock(lock_file: IO[bytes]) -> None:
    if sys.platform == "win32":
        import msvcrt

        lock_file.seek(0)
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)


def _unlock(lock_file: IO[bytes]) -> None:
    # Windows는 파일을 닫은 뒤 잠금이 풀리기까지 시간이 걸릴 수 있어 직접 푼다
    if sys.platform == "win32":
        import msvcrt

        # 풀지 못해도 파일을 닫으면 풀리므로, 끝난 주문을 오류로 만들지 않는다
        with contextlib.suppress(OSError):
            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
