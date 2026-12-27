# ordering/

## 폴더 목적
- 주문 준비에 필요한 구현을 둔다. LangGraph 도구 정의는 `tools/prepare_bbq_order.py`에 있다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `manual_checkpoint.py` | 로그인·주소 입력처럼 사용자가 직접 할 단계의 대기와 재개 |
| `order_status.py` | 실행 결과를 `order_status` 응답으로 변환 |
| `runner.py` | `browser/` 실행기를 별도 프로세스로 돌리고 출력을 해석 |

## 로컬 계약
- `api`·`graph`·`tools`를 import하지 않는다.
- `api/`와 `runner.py`는 같은 `manual_checkpoint_broker`를 써야 한다. 다르면 계속 버튼이 동작하지 않는다. 테스트에서는 전역을 patch하지 말고 `broker` 인자로 바꾼다.
- `browser/`는 import하지 않고 프로세스로만 호출한다. 서버와 같은 파이썬으로 실행하고 AI를 쓰지 않는다.
  - 설치: `pip install -r requirements-order.txt` 후 `python -m playwright install chromium`
  - 채팅에서 주문을 쓰려면 `BBQ_ORDER_ENABLED=true`가 필요하다 (`graph/nodes/order.py`가 확인).
  - 선택 환경 변수: `BBQ_ORDER_BROWSER_PATH`(사용할 브라우저), `BBQ_ORDER_PROFILE_DIR`(로그인 정보를 둘 폴더), `BBQ_ORDER_HEADLESS`·`BBQ_ORDER_URL`(테스트 전용. 주소를 바꾸면 로그인 창이 다른 사이트로 열리므로 서버에는 설정하지 않는다)
- Playwright 주문 창은 로그인 상태를 `browser/.playwright-profile`에 남기고, 창이 열려 있는 동안 같은 PC의 다른 프로그램이 조작할 수 있는 포트를 연다. 결제를 마치면 창을 닫고, 로그인 정보를 지우려면 이 폴더를 삭제한다. 공용 PC에서는 쓰지 않는다.
- 사이트의 "장바구니로 이동하기" 창은 서버가 담기를 받아들였을 때만 뜬다. 이 창을 확인하지 못하면 `cart_verified`는 거짓이다.
- "장바구니 담기"는 주문서 전체를 담으므로, 누르기 직전에 주문서에 이번 메뉴 하나와 화면에서 켜진 옵션만 있는지 확인한다. 같은 프로필로는 한 번에 한 주문만 실행된다.
- 실행기는 `cart_verified`와 `missing_options`를 돌려준다. `cart_verified`가 참이고 빠진 옵션이 없을 때만 `cart_ready`이고, 나머지는 모두 `option_review`다.

## 검증 방법
- `python -m pytest tests/test_ordering.py tests/test_manual_checkpoint.py tests/test_prepare_bbq_order_tool.py tests/test_import_boundaries.py`
- Playwright 흐름(실제 Chromium, 연습용 페이지): `python -m pytest -m browser tests/test_playwright_order.py`
- 실제 주문 준비: `python -m scripts.prepare_order --menu "황금올리브"`
