# browser/

## 폴더 목적
- BBQ 사이트에서 메뉴와 옵션을 골라 장바구니에 담는다. Playwright로 정해진 순서만 따르고 AI는 쓰지 않는다.
- 로그인·주소 입력·결제는 사용자가 직접 한다. 결제 버튼은 누르지 않는다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `run_playwright_order.py` | 실행기. `ordering/runner.py`가 별도 프로세스로 부르고, 결과를 JSON 한 줄로 받는다 |
| `playwright_order.py` | 사이트를 여는 단계와 장바구니에 담는 단계 |
| `chrome_session.py` | 주문이 끝나도 닫히지 않는 브라우저를 띄우고 연결 |
| `profile_lock.py` | 같은 로그인 프로필로 두 주문이 동시에 실행되지 않게 잠금 |

## 로컬 계약
- 다른 폴더의 코드를 import하지 않는다. 결과 필드와 환경 변수는 `ordering/CLAUDE.md`를 따른다.
- 사용자를 기다릴 때는 안내를 stderr에 출력하고 Enter를 기다린다. stdout에는 결과 JSON만 쓴다.
- `OrderStepError`의 메시지는 채팅 화면에 그대로 보인다. 사용자가 다음에 할 일을 알 수 있게 쓴다.
- 잠금은 실행기가 끝나면 풀린다. 열려 있는 주문 창은 다음 주문이 새 탭으로 다시 쓴다.

## 수정 원칙
- 확신할 수 없으면 담지 않고 멈춘다. 담긴 뒤의 실패는 오류로 바꾸지 않는다. 다시 주문하면 두 번 담기기 때문이다.
- 사이트의 버튼과 메뉴는 글자가 정확히 같을 때만 누른다.
- 사이트 구조가 바뀌면 `tests/fixtures/bbq_shop.html`도 실제 화면에 맞게 고친다.

## 검증 방법
- `python -m pytest tests/test_order_browser.py`
- 실제 Chromium과 연습용 페이지: `python -m pytest -m browser tests/test_playwright_order.py`
