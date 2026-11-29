# .claude 하네스 TODO

## DONE
- [x] 기존 PowerShell 하네스(훅 5개, harness-* 스킬, /harness) 제거
- [x] 바탕화면 하네스 이식: guard·gate 훅, builder·reviewer, spec·tdd·eval·review·doc·commit·ship·gate-reset·github-writing 스킬
- [x] gate.py를 이 저장소 구조에 맞춤: venv python, 코드 폴더 TODO 검사, 바뀐 .py만 ruff·mypy
- [x] 흐름 충돌·컨텍스트 낭비 줄이려 이 프로젝트에서 superpowers·fullstack-dev-skills 끔 (`settings.json` enabledPlugins). ponytail은 써보고 결정
- [x] `ship` 스킬을 `agent-ship`으로 이름 변경 — Claude Code 기본 `/ship`과 이름이 겹쳐 로드되지 않았음 (agent-build.yml·관련 스킬·문서 참조도 갱신)

## NOW
- [ ] `agent/<요약>` 브랜치에서 첫 리뷰 → 커밋 → ship 한 바퀴 돌려 실제 동작 확인
- [ ] `.github/workflows/harness.yml`을 첫 PR에서 확인 (기존 `ci.yml`은 그대로 둠)
- [ ] 이 이식 PR 자체는 500줄 상한을 넘는다 (훅+테스트 약 1,600줄) → 사람이 예외로 머지하거나 나눠서 올림

- [x] 기존 백엔드 ruff 부채 일괄 정리 PR (68개 중 33개 포맷 불일치, lint 29건) — 안 하면 오래된 파일 한 줄 수정에도 파일 전체 포맷이 강제돼 500줄 상한에 걸림. 사람 승인 예외로 처리
- [x] `test_custom_rag_goldsets.py` 2개에 데이터 없으면 건너뛰기 + `ci.yml`을 전체 pytest로 (`docs/specs/ci-full-tests.md`)

- [ ] mypy 예외 목록(`pyproject.toml`)에서 핵심 경로부터 빼기: `main`, `graph.graph`, `graph.intent`, `tools.menu_retrieval`, `api.routers.sessions` (목록에 있는 동안은 새 타입 오류도 안 잡힘)
- [ ] 저장소 전체가 ruff 통과하므로 gate·harness.yml의 "바뀐 파일만" 검사를 저장소 전체로 넓힐지 검토

- [x] 에이전트 워크플로 이식: agent-spec·agent-build·agent-fix·claude-review + `.github/scripts` + 이슈 템플릿. ci.yml·harness.yml에 workflow_call 추가, ci.yml action SHA 고정
- [ ] Secret `CLAUDE_CODE_OAUTH_TOKEN` 등록, 라벨 `agent:spec`·`agent:build` 생성 (사람)
- [x] 작은 이슈 하나로 spec → build → review 실전 확인 (#5 → PR #6). 발견: 저장소 설정 "Actions의 PR 생성 허용"이 꺼져 있었음(켬), 샌드박스에서 OPENAI_API_KEY가 지워져 테스트 23건 실패(tests/conftest.py로 해결)
- [ ] `agent-fix` 실전 확인: PR에 소유자 `@claude ...` 댓글 → 수정 push (사용자가 다음에 해보기로 함)
- [ ] CI 안 Stop 게이트 한계: 에이전트가 커밋한 뒤 끝내면 바뀐 파일이 없어 게이트가 테스트를 안 돈다. 지금은 PR의 ci.yml이 실질 검증. commit 전 테스트를 강제할지 검토

## BLOCKER
- (없음)

## 리뷰 기록
- 2026-11-28 1차 ❌: settings.local.json 추적 해제(필수) 반영. 권장 반영: `_last_pass`에 HEAD 포함, git quotepath 끔(한글 경로 누락), FEATURE_CLAUDE 템플릿을 루트 규칙 순서로, harness.yml 도구 버전 고정·CLAUDE.md 대소문자 무시
