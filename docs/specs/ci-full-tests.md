# CI 전체 테스트 실행 SPEC
> 상태: 승인됨 (2026-11-28)
> 이슈: 없음

`ci.yml`이 24개 테스트 파일 중 13개만 돌린다. 데이터 없는 복사본에서 확인하니 실제로 데이터가 필요한 건 `test_custom_rag_goldsets.py`의 2개뿐이었다. 그 2개만 CI에서 건너뛰고 나머지는 전부 CI에서 돌린다.

## 왜 (문제)
CI가 테스트 절반을 이유 없이 빼고 있어 그 부분의 회귀를 PR에서 잡지 못한다.

## 무엇을 (요구사항)
- goldset 테스트 2개는 데이터 파일이 없을 때 CI에서는 건너뛰고, 로컬에서는 실패한다
- `ci.yml`은 목록 대신 `python -m pytest tests -q`를 돌린다 (Redis 끄기·frontend job 유지)

## 인수조건
- [x] CI 환경(`CI` 환경변수 있음)에서 데이터 파일이 없으면 건너뛰고 이유를 출력한다 — `test_require_data_skips_missing_file_in_ci`
- [x] 로컬(`CI` 없음)에서 데이터 파일이 없으면 실패한다 — `test_require_data_fails_missing_file_locally`
- [x] 데이터 파일이 있으면 지금처럼 실행된다 — `test_require_data_returns_existing_file`, 로컬 골든셋 2개 통과
- [x] 데이터 없는 복사본에서 `CI=true`로 `pytest tests`를 돌리면 실패 0건이다 — 140 passed, 2 skipped (Windows 로컬 확인, Linux는 첫 PR에서 확인)

## 범위 밖
- CI용 작은 테스트 데이터, `Data/`를 저장소에 올리기 (공개 저장소라 하지 않음)
- 기존 코드 ruff 포맷 부채 정리
