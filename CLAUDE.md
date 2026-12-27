# BBQ Menu & CS Agent

## 문서 역할
- 루트 `CLAUDE.md`는 저장소 공통 작업 규칙의 단일 기준 문서다.
- 하위 폴더 `CLAUDE.md`는 해당 폴더 전용 책임, 계약, 수정 영향, 검증 기준만 다룬다.
- 하위 문서는 루트 문서를 보완하며, 공통 규칙을 중복해서 반복하지 않는다.

## 프로젝트 구조
- `main.py`: FastAPI 진입점. lifespan으로 서비스 초기화, 라우터 등록.
- `api/`: HTTP 레이어 — 스키마, 예외, 의존성, 서비스, 라우터, SSE 어댑터.
- `graph/`: LangGraph 상태, 의도 분기, 에이전트 실행 흐름 제어.
- `tools/`: 그래프가 호출하는 도구 정의 (메뉴 검색, CS 검색, 주문 준비).
- `retrieval/`: 메뉴·CS 검색 구현 — 조건 해석, 인덱스 조회, 재정렬, 검색 캐시.
- `ordering/`: 주문 준비 구현 — 브라우저 프로세스 실행, 사용자 확인 대기, 결과 해석.
- `vectorstore/`: 메뉴/CS 원천 데이터를 검색 인덱스로 빌드.
- `browser/`: BBQ 사이트 주문 준비 자동화. Playwright를 쓰고 별도 프로세스로 실행된다.
- `scripts/`: 사람이 직접 실행하는 수동 확인 도구. pytest 테스트는 `tests/`에만 둔다.
- `eval/`: 답변·검색 품질 평가. `benchmarks/`: 지연·비용·검색 비교 측정.
- `docs/specs/`: 기능 명세. `docs/archive/`: 끝난 설계·계획 기록 (현재 규칙이 아님).
- `qa_evidence/`: 실제 브라우저로 화면 증거(PNG·검사 결과)를 촬영하는 QA 도구 (`docs/QA_EVIDENCE.md`).
- `frontend/src/`: Next.js App Router, API 프록시, 채팅 UI, 공용 타입.

## API 엔드포인트 (v2)
| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/sessions` | 세션 생성 |
| GET | `/sessions/{id}` | 세션 메타데이터 조회 |
| GET | `/sessions/{id}/messages` | 메시지 이력 조회 (limit/offset) |
| POST | `/sessions/{id}/messages` | AI 없이 메시지 저장 |
| DELETE | `/sessions/{id}` | 세션 삭제 |
| POST | `/sessions/{id}/responses` | 동기 AI 응답 생성 |
| POST | `/sessions/{id}/responses/stream` | SSE 스트리밍 응답 (웹 메인 경로) |
| GET | `/knowledge/status` | 인덱스 상태 확인 (관리자 토큰) |
| GET | `/knowledge/documents` | 지식 문서 목록 (관리자 토큰) |
| POST | `/knowledge/indexes/rebuild` | 인덱스 재빌드 (202 비동기, 관리자 토큰) |
| POST | `/knowledge/retrieval/search-preview` | RAG 검색 미리보기 (관리자 토큰) |
| GET | `/health` | 헬스체크 |

## 폴더 경계
| 폴더 | 책임 | 여기서 하지 말 것 |
|---|---|---|
| `api/` | HTTP 계약, 요청/응답 직렬화, 서비스 조합 | 그래프 로직, 인덱스 빌드, LangChain 직접 호출 |
| `graph/` | 상태 정의, 의도 분기, 에이전트 orchestration, 검색 캐시 연결 | 검색 구현, 인덱스 빌드, UI 포맷 |
| `tools/` | 개별 tool 입출력 계약, 검색·주문 구현 호출, 결과 JSON 구성 | 세션 관리, 라우팅, 프론트 렌더링 |
| `retrieval/` | 질의 조건 해석, 인덱스 조회, 재정렬, 검색 결과 캐시 | LangGraph 도구 정의, 인덱스 빌드 |
| `ordering/` | `browser/` 실행기 호출, 사용자 확인 대기·재개, 결과 해석 | 세션 관리, LangGraph 도구 정의 |
| `vectorstore/` | 원천 데이터 로드, 문서/메타데이터 생성, 인덱스 산출물 저장 | 요청 처리, 실시간 API 응답 |
| `frontend/` | 채팅 UI, Route Handler, 프론트 타입 변환 | 백엔드 검색 규칙, 인덱스 생성 |

의존 방향은 `api → graph → tools → ordering·retrieval` 이고, 인덱스 경로는 `vectorstore/paths.py`를 함께 쓴다. 반대 방향 import는 `tests/test_import_boundaries.py`가 막는다.

## 주요 명령
- 백엔드 가상환경 생성: `python -m venv venv && .\venv\Scripts\activate`
- 백엔드 의존성 설치: `pip install -r requirements.txt`
- 주문 준비 설치: `pip install -r requirements-order.txt && python -m playwright install chromium`
- 백엔드 실행: `uvicorn main:app --reload`
- 그래프 확인: `python -m scripts.smoke_graph`
- 메뉴 인덱스 재빌드: `python -m vectorstore.build_menu_index`
- CS 인덱스 재빌드: `python -m vectorstore.build_cs_index`
- 프론트 의존성 설치: `cd frontend && npm install`
- 프론트 개발 서버: `cd frontend && npm run dev`
- 프론트 린트: `cd frontend && npm run lint`
- 화면 증거 촬영(선택): `pip install -r requirements-qa.txt && python -m playwright install chromium` 후 `python -m qa_evidence <scenario.json>`

## 하네스
- 작업 흐름(spec → tdd → review → commit → agent-ship), 게이트, 금지 사항은 `.claude/CLAUDE.md`를 따른다.
- 테스트·린트 도구 설정은 `pyproject.toml`에 있다. 의존성 기준은 `requirements.txt`다.

## 공통 작업 원칙
- 백엔드 에이전트 로직은 `graph/`, `tools/`, `retrieval/`, `ordering/`에 둔다.
- UI 관련 변경은 `frontend/src/` 안에서 처리한다.
- `CLAUDE.md`에는 작업 로그, 완료 현황판, 긴 회고를 쌓지 않는다.
- 크로스폴더 계약을 바꾸기 전에 관련 폴더 `CLAUDE.md`를 먼저 확인한다.
- 응답 타입, 세션 구조, 인덱스 경로나 메타데이터처럼 여러 폴더에 영향을 주는 규칙을 바꾸면 관련 문서도 함께 갱신한다.

## 코딩 규칙
- Python은 4칸 들여쓰기를 사용하고 PEP 8을 따른다.
- Python 함수, 변수, 모듈 이름은 `snake_case`를 사용한다.
- FastAPI와 LangGraph 코드는 가능한 범위에서 타입을 유지한다.
- 프론트엔드는 TypeScript를 사용하고, 컴포넌트 파일명은 `ChatContainer.tsx`처럼 PascalCase를 사용한다.
- 프론트 helper는 `src/lib/` 아래에서 camelCase를 사용한다.
- 큰 파일 하나에 여러 책임을 섞기보다 작은 모듈로 나눈다.

## 객체 지향 설계 규칙
- 상태, 의존성, 불변 조건을 함께 관리해야 하는 로직은 클래스 기반으로 작성한다.
- 단순 변환, 포맷팅, 순수 계산은 억지로 클래스로 감싸지 않고 함수로 둔다.
- 클래스는 하나의 책임만 가진다. HTTP 처리, 그래프 라우팅, 검색 실행, 응답 포맷팅을 한 클래스에 섞지 않는다.
- 외부 의존성은 클래스 내부에서 직접 생성하기보다 생성자나 팩토리를 통해 주입한다.
- 전역 상태보다 인스턴스 상태를 우선하고, 세션별 상태는 명시적으로 전달한다.
- 상속보다 composition을 우선한다. 공통 계약이 필요할 때만 `Protocol` 또는 추상 클래스를 사용한다.
- 클래스 이름은 역할을 드러내는 명사를 사용한다. 예: `MenuSearchService`, `CsSearchService`, `ResponseFormatter`.
- 메서드는 클래스의 상태나 책임과 직접 관련 있을 때만 둔다. 관련 없는 helper는 별도 함수나 모듈로 분리한다.

## 주석 규칙
- 주석은 꼭 필요한 경우에만 단다.
- 주석은 동작을 다시 읽어주는 말보다 의도, 이유, 주의점을 설명해야 한다.
- 주석은 처음 보는 사람이 바로 이해할 수 있게 쉽게 쓴다.
- 코드 주석은 한글로만 작성한다.

## 크로스폴더 계약
- 백엔드 최종 응답 타입은 `text`, `clarification`, `menu_cards`, `order_status`만 사용한다.
- `api/services/`는 세션별 `messages`, `menu_results`, `cs_results`를 유지하고 `graph/`에 전달한다.
- `graph/`의 `response`는 FastAPI 응답으로 전달되고, `frontend/src/app/api/chat/route.ts`에서 프론트엔드 `Message` 타입으로 변환된다.
- `vectorstore/`의 메타데이터 키는 `retrieval/`이 읽는 키와 일치해야 한다. 저장 경로는 `vectorstore/paths.py`에만 둔다.
- `/sessions/{id}/responses/stream`을 변경하면 `token` 이벤트와 최종 `message`·`done` 이벤트가 모두 유지되는지 확인한다.

## 검증 기준
- `graph/`, `tools/`, `retrieval/` 변경 후: `python -m scripts.smoke_graph`
- `frontend/` 변경 후: `cd frontend && npm run lint`
- 검색 데이터나 인덱스 로직 변경 후: 관련 인덱스 재빌드 + 메뉴 질의 1건, CS 질의 1건 수동 확인
- 스트리밍 또는 응답 계약 변경 후: `/sessions/{id}/responses`, `/sessions/{id}/responses/stream` 둘 다 확인

## 커밋과 PR 규칙
- 최근 히스토리처럼 짧고 직접적인 제목을 사용하되, 가능하면 변경 영역을 앞에 붙인다.
- 예시: `graph: route unknown intents to fallback`
- 커밋은 한 가지 관심사에 맞게 작게 나눈다.
- PR에는 요약, 영향받은 경로, 수동 테스트 방법, 화면 변경 시 스크린샷을 포함한다.
- 환경 변수나 인덱스 재빌드가 필요하면 PR 본문에 적는다.

## 보안과 설정
- 비밀 값은 `.env`에 저장하고 저장소에 커밋하지 않는다.
- `vectorstore/` 아래 대용량 인덱스 산출물은 원천 데이터가 바뀐 경우에만 갱신한다.

## 문서 유지 규칙
- 변경한 파일이 속한 폴더의 `CLAUDE.md`를 최신 규칙에 맞게 갱신한다.
- 변경한 파일이 속한 폴더의 `TODO.md`를 체크하거나, 없으면 생성한다.
- 새 하위 `CLAUDE.md`는 `폴더 목적`, `주요 엔트리포인트`, `로컬 계약`, `수정 원칙`, `검증 방법` 순서를 기본으로 삼는다.
