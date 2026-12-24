# Tests

## 폴더 목적

애플리케이션 계약과 회귀 위험이 큰 동작을 자동 검증한다.

## 주요 엔트리포인트

- `test_sse_error_stream.py`: SSE 오류 이벤트와 부분 응답 저장 방지 계약을 검증한다.
- `test_search_preview_api.py`: OpenAPI 검색 경로와 search-preview 요청·응답 계약을 검증한다.

## 로컬 계약

- 외부 네트워크나 실제 OpenAI 호출 없이 실행 가능해야 한다. `conftest.py`가 `OPENAI_API_KEY`가 없을 때 placeholder를 넣으므로, 로컬에서도 테스트는 `.env`의 실제 키를 쓰지 않는다.
- `Data/` 대부분은 공개 저장소에서 제외된다 (추적 파일: `recommendation_criteria.json`. 고객 안내 원문 `BBQ_CS_customer*.csv`는 올리지 않는다). 제외된 파일을 읽는 테스트는 `_require_data()`처럼 CI에서만 건너뛰고 로컬에서는 실패하게 한다. CI는 `tests` 전체를 돌린다.
- 오류 시 SSE는 `error` 이벤트를 내보내고 assistant 메시지를 저장하지 않는다.

## 수정 원칙

- HTTP·SSE 계약을 변경하면 성공·오류 경로를 모두 테스트한다.
- 테스트 더블은 필요한 메서드만 구현해 외부 의존성을 격리한다.

## 브라우저 테스트

- `test_playwright_order.py`는 연습용 페이지(`fixtures/bbq_shop.html`)를 실제 Chromium으로 연다. `browser` 마커가 붙어 기본 실행에서는 빠지고, CI의 `browser-windows`가 돌린다.
- 로컬 실행: `pip install -r requirements-order.txt`, `python -m playwright install chromium` 후 `python -m pytest -m browser tests/test_playwright_order.py`
- 브라우저가 필요 없는 주문 실행기 테스트는 `test_order_browser.py`에 둔다.

## 검증 방법

```powershell
venv\Scripts\python.exe -m pytest tests\test_sse_error_stream.py -q
```
