# retrieval/

## 폴더 목적
- 메뉴·CS 검색을 구현한다. 인덱스 로딩, 조건 해석, 검색, 재정렬, 결과 정규화를 맡는다.
- LangGraph 도구 정의는 `tools/`, 인덱스 빌드는 `vectorstore/`에 있다.

## 주요 엔트리포인트
| 파일 | 역할 |
|---|---|
| `menu_search.py` | Chroma + rule filter + SelfQuery fallback 기반 `MenuSearchService` |
| `menu_query_rules.py` | 메뉴 자연어 조건을 Chroma metadata filter로 변환 |
| `recommendation_criteria.py` | 상황 추천 기준(`Data/recommendation_criteria.json`) 매칭과 재정렬 |
| `cs_search.py` | FAISS + BM25 EnsembleRetriever 기반 `CsSearchService`. 계층 분류 검색(`CsHierarchicalRetriever`)은 실험용(서비스 미사용) |
| `cs_query_rules.py` | CS 질의 전처리 |
| `cache.py` | Redis 기반 retriever 결과 캐시 |

## 로컬 계약
- `api/`, `graph/`, `tools/`, `ordering/`을 import하지 않는다.
- 인덱스 경로와 메뉴 컬렉션 이름은 `vectorstore/paths.py`에서 가져온다. 여기서 다시 정의하지 않는다.
- 메뉴 조건 질의는 `menu_query_rules.py`의 규칙 기반 metadata filter를 먼저 사용하고, 결과가 없으면 완화된 filter와 fallback 검색을 순서대로 사용한다. 질의에 제품군이 있으면 제품군이 빠진 완화 후보는 건너뛴다.
- "X 말고/빼고"와 "X 알레르기/안 들어간"은 제외 조건이다. 3배수로 가져온 뒤 메뉴명·설명·알레르기에 X가 있는 항목을 빼고 k개로 자른다.
- 질의에 맵기·식감·조리 방식 같은 속성이 직접 있으면 상황 추천 기준(`recommendation_criteria`)보다 그 조건을 우선한다.
- LLM으로 CS 구분을 먼저 분류하는 방식은 dev2에서 1위 정답이 54 → 65/75로 올랐지만 답변 근거성은 54 → 55/75로 차이가 없어 서비스에 넣지 않았다. 당시 분류기 코드는 지워졌고 결과만 남아 있다.
- Redis 캐시는 retriever 문서 결과만 저장하는 성능 최적화 계층이다. Redis 조회/쓰기 실패 시 검색 결과 생성은 계속 진행해야 한다. Redis가 없거나 응답하지 않아도 검색이 멈추지 않도록 연결은 주소당 0.2초, 응답은 1초까지만 기다리고 재시도하지 않는다.
- Redis 값은 JSON으로만 저장하고 읽는다. pickle은 읽는 순간 코드가 실행될 수 있어 쓰지 않는다. 메타데이터 값은 문자열·숫자·불리언만 쓴다. tuple은 list로 바뀌고, set·날짜처럼 JSON에 없는 값이 있으면 캐시되지 않는다.
- 기본 Redis TTL은 메뉴 `86400`초, CS `3600`초다. `REDIS_CACHE_ENABLED=false`면 Redis 캐시를 사용하지 않는다.

## 객체 지향 로컬 계약
- retriever 초기화, 검색 실행, 결과 정규화가 함께 움직이는 로직은 서비스 클래스로 묶는다.
- 서비스 클래스는 인덱스 경로, retriever, top-k 같은 의존성을 생성자에서 받는다.
- 서비스 클래스는 세션 관리나 라우팅을 직접 하지 않는다. 필요한 캐시 데이터는 호출 시 명시적으로 전달한다.
- Redis 캐시는 서비스 클래스에 주입하며, 서비스가 Redis client를 직접 생성하지 않는다.

## 수정 원칙
- retriever 초기화 경로, collection 이름, top-k를 바꾸면 캐시된 인덱스와 문서도 같이 검증한다.
- 메타데이터 키를 바꾸면 `vectorstore/CLAUDE.md`와 빌드 스크립트도 함께 갱신한다.
- 검색 가중치나 질의 정규화를 바꾸면 CS·메뉴 답변 품질이 달라지므로 `eval/`로 다시 잰다.

## 검증 방법
- `python -m pytest tests/test_menu_retrieval_service.py tests/test_cs_retrieval_service.py tests/test_menu_query_rules.py tests/test_cs_query_rules.py tests/test_recommendation_criteria.py tests/test_retrieval_cache.py`
- 메뉴 질의 1건, CS 질의 1건을 실제로 확인한다. 인덱스 경로나 스키마를 바꿨다면 먼저 재빌드한다.
