# browser TODO

## 완료
- [x] 사용하지 않는 연결 확인 스크립트(`llm_test.py`, `llm_test_new.py`, `smoke_test.py`) 제거

- [x] 저장소 전체 ruff 포맷·lint 일괄 정리 (동작 변경 없음, 2026-11-28)
- [x] Playwright 주문 흐름(`playwright_order.py`), 닫히지 않는 브라우저 연결(`chrome_session.py`), 실행기(`run_playwright_order.py`) 추가

## 미완료
- [ ] 로그인한 상태로 "주문서에 담기" 이후(배달/포장 선택, 장바구니 담기, 장바구니 화면) 확인. 메뉴 찾기와 옵션 선택은 2026-12-24에 실제 사이트에서 확인함
- [ ] 기존 `bbq_deterministic_order.py`는 "주문서에 담기"만 누르고 장바구니에 담겼다고 보고함. 사이트는 이어서 "장바구니 담기"를 눌러야 담긴다
- [ ] Windows PC에서 주문이 끝난 뒤 브라우저 창이 닫히지 않고 남는지 확인
- [ ] "장바구니 담기" 직전에 주문서 항목이 이번 메뉴 하나뿐인지 확인 (로그인 후 주문서 화면 구조를 확인한 뒤)
