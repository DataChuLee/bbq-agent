# scripts/

## 폴더 목적
- 사람이 직접 실행하는 수동 확인 도구를 둔다. 자동 테스트는 `tests/`에 둔다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `smoke_graph.py` | 그래프와 대화하며 응답 확인. `--order-smoke`는 주문 준비 1회 실행 |
| `prepare_order.py` | `prepare_bbq_order` 도구를 직접 실행 |

## 로컬 계약
- 저장소 루트에서 `python -m scripts.<이름>`으로 실행한다. 파일 경로로 실행하면 `graph`·`tools`를 import하지 못한다.
- `smoke_graph.py`는 실제 LLM을 호출하고, 주문 실행은 실제 브라우저를 띄운다. `--order-smoke`는 `BBQ_ORDER_ENABLED=true`가 없으면 안내 문구만 나온다.

## 수정 원칙
- 서비스 로직을 넣지 않는다. `graph/`·`tools/`를 호출하는 얇은 CLI로 유지한다.

## 검증 방법
- `python -m pytest tests/test_graph_browser_smoke.py tests/test_prepare_bbq_order_cli.py`
