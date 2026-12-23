# 테스트용 OpenAI 키 기본값 SPEC
> 상태: 승인됨 (2026-11-28)
> 이슈: 없음 (이슈 #5 agent-build 실행에서 발견)

테스트가 실행 환경에 `OPENAI_API_KEY`가 있다고 가정한다. 일부 모듈이 import 시점에 OpenAI 클라이언트를 만들기 때문에, 에이전트 샌드박스처럼 키가 지워진 환경에서는 23개 실패 + 1개 수집 오류가 난다. 실제 문제가 아닌데 실패가 나면 테스트 결과를 믿을 수 없다.

## 무엇을 (요구사항)
- `tests/conftest.py`가 키가 없을 때만 테스트용 placeholder를 넣는다
- 이미 있는 키는 덮어쓰지 않는다

## 인수조건
- [x] 키 없이 `pytest tests`를 돌리면 실패 0건이다 — `.env` 없는 복사본에서 키 없이 `CI=true`: 142 passed, 2 skipped (수정 전 23 failed + 1 error), `test_conftest_sets_placeholder_when_key_missing`
- [x] 키가 이미 있으면 덮어쓰지 않는다 — `test_conftest_keeps_existing_key`
- [x] 키를 직접 지정하는 기존 테스트(`test_browser_runner.py`)는 그대로 통과한다 — 로컬 전체 144 passed

## 범위 밖
- import 시점에 OpenAI 클라이언트를 만드는 구조 변경

## 참고
- `load_dotenv`는 이미 있는 환경변수를 덮어쓰지 않는다. 그래서 로컬에서도 테스트는 `.env`의 실제 키 대신 placeholder를 쓴다 (실제 API 호출·비용 방지, `tests/CLAUDE.md` 로컬 계약과 일치). `python -m scripts.smoke_graph`는 pytest가 아니라 영향 없다.
- 앞으로 `tests/` 아래 eval 테스트는 키 값이 `"test-placeholder"`여도 '키 없음'으로 보고 건너뛰어야 한다. 실제 키는 셸 환경변수로 넣는다 (`.claude/skills/eval/SKILL.md`에 반영).
