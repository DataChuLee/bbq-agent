"""담기 버튼 자동 메시지가 백엔드 담기 규칙에 걸리는지 확인한다.

예시 문장은 frontend/e2e/fixtures/order-messages.json 하나를 프론트 테스트와 함께 쓴다.
규칙에 걸리지 않으면 LLM 분류로 넘어가 cs로 갈 수 있다 (docs/specs/chat-redesign.md 결정 5).
"""

import json
from pathlib import Path

import pytest

from graph.intent import heuristic_classify, looks_like_order_request

FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "frontend"
    / "e2e"
    / "fixtures"
    / "order-messages.json"
)
CASES = json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]


@pytest.mark.parametrize("case", CASES, ids=[c["expected"] for c in CASES])
def test_order_message_matches_order_rule_without_llm(case: dict) -> None:
    assert looks_like_order_request(case["expected"])


@pytest.mark.parametrize("case", CASES, ids=[c["expected"] for c in CASES])
def test_order_message_classified_menu_even_after_menu_search(case: dict) -> None:
    # 메뉴 검색 뒤라 last_menu_query가 있어도 follow-up("추가" 등)보다 담기가 먼저다
    assert (
        heuristic_classify(case["expected"], last_menu_query="매운 치킨 추천해줘")
        == "menu"
    )


def test_old_order_message_does_not_match_order_rule() -> None:
    # 바꾸기 전 문장은 규칙에 걸리지 않아 LLM 분류에 맡겨졌다 (변경 이유 기록)
    assert not looks_like_order_request(
        "황금올리브 핫윙 옵션: 순살 배달 주문 준비해줘."
    )


def test_order_message_fixture_has_cases() -> None:
    assert len(CASES) >= 3
