# graph/

## 폴더 목적
- LangGraph 상태와 노드 구성을 관리한다.
- 사용자 입력을 `menu`, `cs`, `fallback` 경로로 라우팅한다.
- 세션 캐시(`menu_results`, `cs_results`)를 tool 호출과 연결한다.
- 검색 구현이나 UI 포맷 로직은 이 폴더에 넣지 않는다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `state.py` | 그래프 전체가 공유하는 `AgentState`, CS·주문 에이전트용 `ReActState` 정의 |
| `graph.py` | 노드 연결, 라우팅 함수, compiled graph |
| `nodes/` | 노드 구현: `classifier`, `menu`(첫 검색·후속 추천), `cs`, `order`, `fallback` |
| `order_resolution.py` | 대화와 메뉴 검색 결과에서 주문할 메뉴·옵션 찾기 |
| `messages.py` | 고객 발화와 최종 응답 추출 helper |
| `prompts.py` | CS·주문·fallback 시스템 프롬프트 |
| `intent.py` | 휴리스틱 intent 분류, 주문/메뉴 follow-up 감지, LLM 분류 prompt 생성 |

## 로컬 계약
- `AgentState`는 최소 `messages`, `intent`, `response`, `menu_results`, `cs_results`를 유지한다.
- `messages`는 LangChain `BaseMessage` 목록으로 유지한다. 문자열이나 임의 dict로 바꾸지 않는다.
- `menu_results`, `cs_results`는 `{query: results}` 형태의 세션 캐시다.
- 노드는 LLM 클라이언트를 import 시점에 만든다. 환경변수 로드는 `nodes/__init__.py`가 먼저 한다.
- 각 노드는 최종적으로 `response: dict`를 남겨야 하며, 최종 타입은 `text`, `clarification`, `menu_cards`, `order_status` 중 하나여야 한다.
- `messages.py`의 `extract_response()`는 우선 `ToolMessage`의 typed JSON을 읽고, 없으면 마지막 일반 `AIMessage`를 `text` 응답으로 변환한다.
- `route_intent()`는 `menu_agent`, `menu_followup`, `cs_agent`, `fallback`만 반환한다.
- `order_browser_agent`는 서버에서 브라우저를 띄우므로 `BBQ_ORDER_ENABLED=true`일 때만 실행한다. 꺼져 있으면 `ORDER_DISABLED_MESSAGE` text 응답만 돌려준다.
- 의도 분류는 `graph/intent.py`의 `classify_intent()` 하나로 한다(규칙 → LLM). 메뉴 규칙은 "추천"·"메뉴" 같은 요청어가 있을 때만 확정한다. "치킨"·"순살"은 불만 글에도 흔해서다.
- 조각 수·순살 비율·매장 식사 가격은 답이 CS 데이터에 있으므로 `cs`다. 가맹·채용·영업시간·이벤트는 데이터가 없어 `unknown`이다. 분류 규칙이나 프롬프트를 바꾸면 `eval.run_intent_golden --split dev`로 다시 잰다.
- CS 에이전트는 `search_cs`가 준 검수 고객 문구만 전한다. 문구에 없는 연락처·보상 약속·고객 행동을 덧붙이지 않는다. 프롬프트를 바꾸면 `eval.run_cs_grounding --split dev --system customer`로 노출·근거성·포괄성을 다시 잰다.

## 객체 지향 로컬 계약
- 그래프 노드 자체는 LangGraph 계약에 맞춰 함수형 인터페이스를 유지한다.
- 여러 노드가 공유하는 정책, 포맷팅, 분기 조건은 작은 클래스로 분리할 수 있다.
- 클래스가 `AgentState` 전체를 장기간 보관하지 않도록 한다. 필요한 값만 메서드 인자로 받는다.
- 그래프 클래스가 검색 실행, 인덱스 로딩, UI 응답 포맷팅까지 직접 책임지지 않게 한다.

## 수정 원칙
- `graph/`는 orchestration 전용이다. 검색 규칙, 데이터 가공, 카드 포맷팅을 이 폴더로 끌어오지 않는다.
- 새 tool을 연결하거나 응답 타입을 추가하면 `api/services/response.py`, `api/schemas.py`, `frontend/src/app/api/chat/route.ts`, `frontend/src/types/chat.ts`까지 같이 본다.
- `AgentState` 키를 바꾸면 `api/services/`의 세션 저장 구조와 `scripts/smoke_graph.py`를 함께 수정한다.
- classifier 기준이나 fallback 정책을 바꿀 때는 `menu`, `menu_followup`, `cs`가 아닌 입력이 어떻게 처리되는지까지 검증한다.

## 변경 영향
- `response` 구조 변경: `api/services/response.py`, 프론트 Route Handler, 프론트 타입/렌더러 영향
- 캐시 구조 변경: `api/services/session.py`, `api/services/response.py`, `tools/search_menu.py`, `tools/search_cs.py` 영향
- 노드 추가/삭제: 라우팅 함수, 테스트 흐름, 스트리밍 이벤트 해석 영향

## 검증 방법
- `python -m scripts.smoke_graph`
- 메뉴 질의 1건과 CS 질의 1건을 실제로 호출해 응답 타입이 기대와 맞는지 확인
- 스트리밍이나 fallback을 건드렸다면 `/sessions/{id}/responses/stream`과 unknown 입력도 함께 확인
