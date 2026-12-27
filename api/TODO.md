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
- [x] `/knowledge/*`에 `X-Admin-Token` 검사 추가 (`ADMIN_API_TOKEN` 미설정 시 항상 403), CORS `*` 미들웨어 제거 (`docs/specs/deploy-hardening.md`)

## 리뷰 기록
- 2026-11-29 deploy-hardening 리뷰 ✅ 승인 (🔴 없음)
  - 🟡 `docs/API.md`에 관리자 토큰·403 미반영 → 반영함
  - 🟡 rebuild 경로 403 회귀 테스트 없음 → 추가함
  - 💡 공백만 있는 `ADMIN_API_TOKEN`이 통과 → `.strip()` 적용
  - 💡 프록시에서 `.`/`..` 세션 ID 형식 검사 (토큰이 있어 실제 위험 없음, 보류)
  - 💡 백엔드 포트는 내부 네트워크에만 둘 것 (배포 문서에 남길 것)

## 미완료
