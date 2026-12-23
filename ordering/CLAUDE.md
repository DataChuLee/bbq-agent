# ordering/

## 폴더 목적
- 주문 준비에 필요한 구현을 둔다. LangGraph 도구 정의는 `tools/prepare_bbq_order.py`에 있다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `manual_checkpoint.py` | 로그인·주소 입력처럼 사용자가 직접 할 단계의 대기와 재개 |
| `runner.py` | `browser/` 실행기를 별도 프로세스로 돌리고 출력을 해석 |

## 로컬 계약
- `api`·`graph`·`tools`를 import하지 않는다.
- `api/`와 `runner.py`는 같은 `manual_checkpoint_broker`를 써야 한다. 다르면 계속 버튼이 동작하지 않는다.
- `browser/`는 자체 가상환경(`browser/.venv`)에서 실행되므로 import하지 않고 프로세스로만 호출한다.

## 검증 방법
- `python -m pytest tests/test_manual_checkpoint.py tests/test_prepare_bbq_order_tool.py tests/test_import_boundaries.py`
- 실제 주문 준비: `python -m scripts.prepare_order --menu "황금올리브"`
