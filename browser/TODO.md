# browser TODO

## 완료
- [x] 사용하지 않는 연결 확인 스크립트(`llm_test.py`, `llm_test_new.py`, `smoke_test.py`) 제거

- [x] 저장소 전체 ruff 포맷·lint 일괄 정리 (동작 변경 없음, 2026-11-28)
- [x] Playwright 주문 흐름(`playwright_order.py`), 닫히지 않는 브라우저 연결(`chrome_session.py`), 실행기(`run_playwright_order.py`) 추가
- [x] "장바구니 담기" 직전에 주문서에 이번 메뉴와 옵션만 있는지 확인
- [x] 같은 로그인 프로필로 두 주문이 동시에 실행되지 않게 잠금(`profile_lock.py`) 추가
- [x] 주소 등록이나 로그인 뒤 주문 방식이 빠진 화면에 머물면 배달/포장을 다시 고르고 이어감
- [x] browser-use(AI) 실행기와 `bbq_deterministic_order.py` 제거
- [x] 담기 전에 멈추면 주문서를 비우라고 안내하고, 주문서가 계속 바뀌면 담지 않음
- [x] 폴더 안내 문서(`CLAUDE.md`) 추가

## 미완료
- [ ] 회원으로 로그인한 상태에서 확인. 비회원의 배달(주소 입력 포함)·포장은 2026-12-24에 실제 사이트에서 장바구니 화면까지 확인함
- [ ] Windows PC에서 주문이 끝난 뒤 브라우저 창이 닫히지 않고 남는지 확인
