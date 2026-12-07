# frontend/

## 폴더 목적
- Next.js App Router 기반 채팅 UI와 백엔드 프록시를 담당한다.
- 백엔드의 raw 응답을 프론트엔드 `Message` 유니온 타입으로 변환하는 경계는 `src/app/api/chat/route.ts`다.
- UI 컴포넌트는 백엔드 응답 구조를 직접 해석하지 않고 `src/types/chat.ts`를 기준으로 동작한다.

## 주요 엔트리포인트
| 경로 | 역할 |
|---|---|
| `src/app/page.tsx` | 랜딩 (서버 컴포넌트, `/api/*`를 부르지 않음) |
| `src/app/chat/page.tsx` | 채팅 페이지 (`?q=`는 `ChatContainer`가 읽음) |
| `src/components/landing/` | 랜딩 대화 예시 (`exampleConversation.ts` 고정 데이터) |
| `src/app/api/sessions/route.ts` | `POST /sessions` 프록시 — 세션 생성 |
| `src/app/api/chat/route.ts` | `POST /sessions/{id}/responses/stream` SSE 스트림 프록시 |
| `src/components/chat/` | 메시지, 메뉴 카드, 입력창, 로딩 UI |
| `src/lib/api.ts` | `createSession`, `streamMessage` (SSE 파싱 포함) |
| `src/types/chat.ts` | 프론트엔드 메시지 계약 |
| `src/lib/cartMessage.ts` | 담기 버튼이 보내는 사용자 문장 (`buildCartRequestMessage`) |
| `src/lib/devFlags.ts` | 개발 모드 전용 표시 (`SHOW_SOURCES`) |
| `src/lib/format.ts` | 금액 표기 `won` |
| `src/lib/copy.ts` | 여러 화면이 같이 쓰는 문장: 비공식 고지 `NOTICE`, 추천 질문 `SUGGESTED_QUESTIONS` |
| `src/lib/initialQuery.ts` | `/chat?q=` 정리 (앞뒤 공백 제거, 200자) |
| `e2e/` | Playwright 인수조건 테스트. `/api/*`를 가짜 응답으로 바꾼다 (`e2e/support/mock.ts`) |
| `playwright.config.ts` / `playwright.prod.config.ts` | 개발 서버 / 운영 빌드로 e2e 실행. 테스트는 `test.info().config.metadata.mode`로 모드를 안다 |

## 로컬 계약
- 세션은 `ChatContainer` 마운트 시 `createSession()`으로 생성한다. 생성된 ID는 `sessionIdRef`에 보관한다.
- 메시지 전송은 `streamMessage(sessionId, content, callbacks)`로 처리한다. 응답-응답이 아니라 SSE 스트림이다.
- SSE 이벤트 순서: `start → intent? → token*/manual_checkpoint* → message → done`. `message`의 `sources`를 최종 `Message`에 보존하고, `done`과 `error`에서 로딩·진행 상태를 종료한다.
- 백엔드 `message` 이벤트 페이로드는 `src/lib/api.ts`의 `toMessage()`에서 `Message` 유니온 타입으로 변환한다. `menu_cards` → `cards`, `content` 정규화 포함.
- `MessageList`는 `streamingContent: string | null` prop을 받아 스트리밍 중 토큰을 말풍선으로 표시한다.
- 새 응답 타입을 추가하면 `api.ts:toMessage`, `src/types/chat.ts`, 렌더러 순서로 확장한다.
- 입력창 Enter 전송 규칙을 바꿀 때는 한글 IME 조합 중 전송 방지를 유지한다.
- 추천 결과(`MenuCardList`)는 받은 순서의 첫 메뉴를 크게(`MenuCard`), 나머지는 한 줄(`MenuRow`)로 그린다. 프론트에서 다시 정렬하지 않는다. 메뉴 0개면 아무것도 그리지 않는다.
- 배달·포장(`orderType`)은 `ChatContainer` 상태 하나이고 `InputBar` 위에서만 고른다. 담기 버튼은 이 값을 `selectedOrder.orderType`으로 보낸다.
- 담기 문장은 `buildCartRequestMessage`로만 만든다. 백엔드는 이 문장도 의도 분류하므로 `graph/intent.py` `ORDER_MARKERS`에 걸려야 한다. 바꾸면 `e2e/fixtures/order-messages.json`을 고치고 `tests/test_order_message_marker.py`와 e2e를 함께 돌린다.
- 백엔드 `order_status`에는 가격이 없다. 담기 때 계산한 `PriceSummary`를 기억해 두었다가 메뉴명이 같은 주문 상태 메시지에만 붙인다 (`ChatContainer`).
- 키보드 이동을 검증하는 e2e는 `locator.focus()` 대신 `tabTo()`(Tab만 누름)를 쓴다. `focus()`로 건너뛰면 포커스 소실 버그를 가린다.
- 첫 메시지(`/chat?q=`)는 `ChatContainer`가 마운트 때 `window.location`에서 한 번 읽고 바로 주소에서 지운 뒤, 세션이 만들어지면 한 번만 보낸다 (`initialQueryRef`·`initialSentRef`). 서버 prop(`searchParams`)으로 받지 않는다: 뒤로가기 때 예전 값으로 다시 그려져 재전송된다.
- 세션 effect는 정리 함수로 `ignore`를 세워, effect가 두 번 돌 때 먼저 만든 세션 결과를 버린다.
- 랜딩 대화 예시에도 `menu-board`·`receipt`가 있다. 랜딩에서 채팅으로 넘어가는 e2e는 이 testid만 기다리지 말고 입력창이나 요청 수를 먼저 기다린다.
- 랜딩 대화 예시는 채팅 컴포넌트를 그대로 쓴다. 채팅 컴포넌트를 바꾸면 랜딩 화면도 바뀐다. 예시 영역은 `inert`라 보조기기가 못 읽으므로 `exampleTranscript`(sr-only)를 같은 데이터에서 만든다.
- 모서리 둥글기는 3단계만 쓴다: 큰 덩어리(메뉴판·확인 카드·모달) `rounded-2xl` / 말풍선·입력창 `rounded-xl` / 버튼·선택지 `rounded-lg`. 원형(아바타·점)만 `rounded-full`.

## 객체 지향 로컬 계약
- React UI는 함수형 컴포넌트와 hook 기반 상태 관리를 우선한다. 새 class component를 만들지 않는다.
- 백엔드 응답 변환, 세션 API 호출, 스트리밍 파서처럼 상태와 의존성이 묶인 클라이언트 로직은 작은 클래스나 모듈 객체로 분리할 수 있다.
- UI 컴포넌트가 API 클라이언트, 응답 정규화, 렌더링 정책을 한꺼번에 책임지지 않게 한다.
- 클래스나 모듈 객체를 만들 때는 브라우저 전역 상태에 직접 의존하지 말고 필요한 fetcher, base URL, callback을 인자로 받는다.
- 단순 JSX 분기, 표시 문자열, 순수 변환은 컴포넌트 내부 helper나 `src/lib/` 함수로 둔다.

## 수정 원칙
- 백엔드 응답 shape를 여러 컴포넌트가 직접 다루게 만들지 않는다. 타입 변환은 Route Handler에 집중한다.
- 시각 요소 변경과 데이터 계약 변경을 한 파일에 섞지 않는다.
- 현재 프로젝트가 사용하는 Next.js 버전을 기준으로 판단한다.
- Next.js 동작이나 파일 규칙이 헷갈리면 `node_modules/next/dist/docs/`와 실제 프로젝트 구조를 먼저 확인한다.
- 사용 중단 안내나 경고가 보이면 기존 기억보다 현재 버전 문서를 우선한다.

## 화면 카피
- 화자는 동네 BBQ 매장 카운터 직원이다. 친절하지만 짧게 말한다.
- 해요체, 한 문장에 한 가지만 말한다.
- 쓰지 않는다: "~도, ~도" 대구, 셋 나열, "바로·편리하게·정확하게" 같은 장점 자랑, 가운뎃점으로 이은 설명형 제목, 이모지.
- 추상적인 말 대신 구체적인 메뉴·상황으로 쓴다 (예: "안 매운 순살").
- 위 규칙은 서비스가 하는 말에 적용한다. 사용자 입력 예시(placeholder, 추천 질문 버튼)는 사용자 말투(반말)를 쓰고 개수 제한도 없다.
- 브랜드 표기: 헤더와 문장 모두 `BBQ`. b와 q 사이에 점을 넣지 않는다 (마스코트 이미지 속 로고는 원본 그대로 쓴다).
- 탭 제목·메타 설명처럼 고지가 보이지 않는 곳에는 공식 주문 페이지로 읽힐 표현("주문", "공식")을 쓰지 않는다.

## 변경 영향
- `route.ts` 변경: `src/lib/api.ts`, `src/types/chat.ts`, 채팅 렌더러 영향
- 메시지 타입 변경: 모든 채팅 렌더러와 초기 상태 생성 코드 영향
- 입력 UX 변경: `InputBar`, `ChatContainer`, 수동 QA 영향

## 검증 방법
- `cd frontend && npm run lint`
- `cd frontend && npm run test:e2e` (개발 서버), `npm run test:e2e:prod` (운영 빌드, 참고 자료 숨김 확인). 브라우저가 없으면 `npx playwright install chromium`
- 개발 서버가 CSS를 예전 것으로 내보내면 `.next/dev`를 지우고 다시 띄운다
- `cd frontend && npm run dev` 후 변경한 채팅 흐름 직접 확인
- 입력창 변경 시 빈 입력, 로딩 중 중복 전송, 한글 IME 입력을 함께 확인
