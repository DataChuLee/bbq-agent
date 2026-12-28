# tests TODO

## 완료
- [x] 답변 근거 일치율 집계에서 비사실 항목을 제외하는지 검증
- [x] SSE 실행 오류 시 error 이벤트를 보내고 부분 응답을 저장하지 않는지 검증
- [x] 커스텀 RAG 검색 메트릭 단위 테스트 추가
- [x] 메뉴/CS 골든셋 정답 ID 검증 테스트 추가
- [x] CS 전처리와 메뉴 필터 fallback 규칙 테스트 추가
- [x] 메뉴 rule filter 우선 검색, CS 검색 서비스, intent 휴리스틱 단위 테스트 추가
- [x] Redis retriever 캐시 hit/miss/장애 fallback 테스트 추가
- [x] CS 검색 기본 경로가 실험에서 선택한 원문 질의를 유지하는지 테스트 추가
- [x] 동기 응답과 SSE 완료 이벤트의 source 계약 검증
- [x] CS 검색 실패와 정상 빈 결과를 구분하는 회귀 테스트 추가
- [x] 일반 대화 fallback과 조건 추가 메뉴 follow-up 테스트 추가
- [x] OpenAPI에서 legacy `/search` 제거와 search-preview 계약 유지 검증
- [x] 메뉴 메타데이터 검수에서 찾은 오분류 회귀 테스트 추가
- [x] 부정 질의, 제외 조건 추출, 제품군 보존 완화 순서 테스트 추가
- [x] 골든셋 테스트가 CI에서는 Data/ 없으면 건너뛰고 로컬에서는 실패하도록 (`docs/specs/ci-full-tests.md`)

- [x] 저장소 전체 ruff 포맷·lint 일괄 정리 (동작 변경 없음, 2026-11-28)
- [x] 주문 자동화 기본 꺼짐, 관리 API 토큰, CORS 제거 회귀 테스트 추가 (`test_deploy_hardening.py`)
- [x] 골든셋 `_require_data()` 주석·skip 메시지를 "Data/ 대부분 제외"로 정정 (`docs/specs/goldset-data-wording.md`, #5)
- [x] `conftest.py`로 `OPENAI_API_KEY` 없을 때 테스트용 placeholder 지정 (`docs/specs/test-openai-key-default.md`)
- [x] `qa_evidence` 테스트 이식 (단위 2개 파일 기본 실행, 브라우저 2개 파일은 `browser` 마커로 기본 제외)
- [x] 담기 버튼 자동 메시지가 백엔드 담기 규칙에 걸리는지 검증 (`test_order_message_marker.py`, 예시는 `frontend/e2e/fixtures/order-messages.json`과 공유, `docs/specs/chat-redesign.md`)
- [x] CS 전처리 테스트를 `test_cs_query_rules.py`로 옮겨 eval 복사본을 거치지 않고 `tools/cs_query_rules.py`를 직접 import
- [x] `benchmarks/`의 메트릭 테스트 2개를 옮겨 기본 pytest·CI에서 실행
- [x] 하위 폴더가 상위 계층을 import하지 못하게 막는 테스트 추가 (`test_import_boundaries.py`)
- [x] 브라우저 실행이 시간 초과되면 프로세스를 종료하는지 검증
- [x] 주문 상태 판정과 지시문 생성 단위 테스트 추가 (`test_ordering.py`)
- [x] 검색 테스트의 patch 대상을 실제로 쓰이는 `retrieval.menu_search`로 수정 (예전에는 쓰이지 않는 이름을 바꾸고 있었음)
- [x] Redis 캐시가 pickle 값을 실행하지 않고 깨진 값을 무시하는지 검증
- [x] Playwright 주문 흐름을 연습용 페이지와 실제 Chromium으로 검증, 주문 실행기를 서버와 같은 방식으로 띄워 보는 테스트 추가
- [x] 브라우저 없이 되는 주문 실행기 테스트를 `test_order_browser.py`로 나누고, 브라우저 테스트를 Windows CI에서 실행
- [x] browser-use 테스트 제거, 주문 도구 테스트를 Playwright 실행기 기준으로 정리
- [x] Redis가 없거나 응답하지 않을 때 캐시가 재시도 없이 빨리 포기하는지 검증

## 미완료
