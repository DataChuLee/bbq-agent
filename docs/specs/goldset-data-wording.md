# 골든셋 테스트의 Data/ 제외 문구 정정 SPEC
> 상태: 승인됨 (agent:build, 이슈 #5)
> 이슈: #5

`tests/test_custom_rag_goldsets.py`의 `_require_data()` 주석과 건너뛰기 메시지가 "Data/ 전체가 저장소에서 제외된다"로 읽히지만, 실제로는 `Data/recommendation_criteria.json`이 추적됩니다. 문구만 "대부분 제외"로 고치고 동작은 바꾸지 않습니다.

## 왜 (문제)
12행 주석("공개 저장소라 Data/는 올리지 않는다")과 16행 skip 메시지("Data/는 저장소에서 제외")가 사실과 다릅니다. `.gitignore`는 `/Data`를 제외하지만 `git ls-files Data`에는 `recommendation_criteria.json`이 나옵니다. `tests/CLAUDE.md`는 이미 "대부분"으로 고쳐져 있어 서로 어긋납니다.

## 무엇을 (요구사항)
- 주석과 `pytest.skip` 메시지가 "Data/ 대부분이 공개 저장소에서 제외된다"는 뜻이 된다
- CI에서는 건너뛰고 로컬에서는 실패하는 동작은 그대로 둔다
- `pytest.fail` 메시지는 바꾸지 않는다. 사실과 어긋나지 않기 때문이다.

## 인수조건
- [x] `CI=true`이고 파일이 없을 때 skip하며, 메시지에 파일명이 있고 "Data/ 전체 제외"로 읽히는 표현이 없다
- [x] `CI`가 없고 파일이 없을 때 지금처럼 실패하며 메시지에 경로가 들어간다
- [x] 파일이 있으면 경로를 그대로 반환한다
- [x] 기존 `test_require_data_*` 3개가 수정 없이 통과한다 (skip 테스트는 `match="CI"`에 의존하므로 메시지에 "CI"를 유지한다)

## 범위 밖
- `_require_data()` 로직·환경변수 판정 변경
- `Data/` 추적 대상 변경, 다른 파일의 문구 정리 (`tests/CLAUDE.md`는 이미 정정됨)

## 결정
1. skip 메시지: `f"CI에는 {path.name}이(가) 없음 (Data/ 대부분은 공개 저장소에서 제외)"`. 주석은 "공개 저장소라 Data/ 대부분은 올리지 않는다(추적 파일은 recommendation_criteria.json뿐)".
2. 새 문구 검사 테스트는 추가하지 않는다 (기존 3개가 동작을 지킨다).
