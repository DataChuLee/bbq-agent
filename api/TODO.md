# API TODO

## 완료

- [x] 동기 응답을 `(response, intent, sources)` 계약으로 통일
- [x] SSE 내부 완료 이벤트를 `("done", response, intent, sources)` 계약으로 통일
- [x] 공개 SSE `message` 이벤트에 retrieval source 목록 포함
- [x] 미사용 `/search`를 제거하고 search-preview 단일 미리보기 경로 유지
- [x] 사용하지 않는 `KnowledgeStatusOut`, `ErrorDetail`, `ErrorResponse` 스키마 제거

- [x] 저장소 전체 ruff 포맷·lint 일괄 정리 (동작 변경 없음, 2026-11-28)
- [x] `manual_checkpoint.py`를 `ordering/`으로 이동
- [x] 인덱스 상태·미리보기가 tool의 내부 함수 대신 `retrieval/`과 `vectorstore/paths.py`를 쓰도록 변경

## 미완료
