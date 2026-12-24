# tools/

## 폴더 목적
- 그래프가 호출하는 도메인 tool을 정의한다.
- tool 출력은 사람이 아니라 다른 계층이 읽는 계약이므로 JSON 구조를 안정적으로 유지한다.
- 인덱스 로딩과 검색은 `retrieval/`, 주문 실행은 `ordering/`에 맡긴다. 세션 관리나 라우팅은 하지 않는다.

## 주요 엔트리포인트
| 파일 | 상태 | 역할 |
|---|---|---|
| `search_menu.py` | 사용 중 | 메뉴 검색 LangGraph tool 어댑터 |
| `search_cs.py` | 사용 중 | CS 검색 LangGraph tool 어댑터 |
| `prepare_bbq_order.py` | 사용 중 | 주문 준비 LangGraph tool. 지시문·프로세스 실행·결과 해석은 `ordering/`에 맡긴다 |
| `final_answer.py` | 사용 중 | 메뉴 카드 응답 포맷 helper (`graph/nodes/menu.py`에서 사용) |

## 로컬 계약
- 활성 tool은 모두 JSON 문자열을 반환한다. Python dict를 직접 반환하지 않는다.
- `search_menu(query, state)`는 `{"results": [...]}`를 기본으로 반환한다.
- `search_menu` 결과 각 항목은 최소 `name`, `category`, `price`, `allergy`, `texture`, `spiciness`, `nutrition`, `options`, `description` 키를 유지한다.
- `search_cs(query, state)`는 `{"results": [{"content", "cs_category", "claim_category"}]}` 형태를 유지한다.
- CS `content`는 검수한 고객 안내 문구(`customer_answer` + `customer_request`)다. 상담원용 원문(`page_content`)은 내부 정책이 섞여 있어 tool 출력과 출처 표시에 넣지 않는다.
- 두 검색 tool 모두 `state`에서 세션 캐시를 읽는다. 캐시 키는 원문 `query` 그대로다.
- `search_cs`는 에이전트 검색어에 마지막 고객 메시지 원문을 붙여 검색한다. 에이전트가 질문을 줄이며 "거부" 같은 단서를 버리기 때문이다(dev2 근거성 47/75 → 54/75). 세션 캐시는 붙이기 전 검색어로 찾는다.

## 객체 지향 로컬 계약
- tool 함수는 LangGraph와 연결되는 얇은 어댑터로 유지하고, 실제 검색 로직은 서비스 클래스에 위임한다.
- 반환 JSON 계약은 기존 tool 함수에서 유지한다.

## 수정 원칙
- 프론트 응답 타입에 직접 맞추기 위해 tool 출력 구조를 바꾸지 않는다. 최종 응답 계약은 `graph/`와 API 계층을 통해 노출된다.
- 사용하지 않는 helper를 살릴 때는 실제 호출 경로와 종료 조건을 먼저 문서화한다.

## 변경 영향
- Redis namespace/TTL(`search_menu.py`·`search_cs.py`의 상수) 변경: 반복 질의 응답 속도와 캐시 신선도 영향
- 반환 JSON 키 변경: `graph/messages.py`의 `extract_response()` 또는 후속 포맷팅 로직 영향

## 검증 방법
- `python -m scripts.smoke_graph`
- 검색 tool을 바꿨다면 메뉴 질의 1건, CS 질의 1건 직접 확인
