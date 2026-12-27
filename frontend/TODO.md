# Frontend TODO

## 완료
- [x] 타입 정의 (`src/types/chat.ts`) 및 `Message` 유니온 구성
- [x] 프록시가 경로에 넣는 `sessionId`·`runId`를 `encodeURIComponent`로 인코딩 (`docs/specs/deploy-hardening.md`)
- [x] Mock API (`src/lib/mockApi.ts`) 추가
- [x] API 레이어 (`src/lib/api.ts`) 구성
- [x] `ChatContainer` 채팅 상태 관리 및 에러 핸들링
- [x] `MessageList` 자동 스크롤 및 빈 상태 UI
- [x] `MessageBubble` text / clarification 렌더링
- [x] `MenuCard` / `MenuCardList` 메뉴 카드 렌더링
- [x] `InputBar` 자동 높이, Enter 전송, Shift+Enter 줄바꿈
- [x] `TypingIndicator` 로딩 애니메이션
- [x] `globals.css` Tailwind v4 및 전체 높이 레이아웃
- [x] Production build 통과
- [x] `react-markdown` + `remark-gfm` 적용
- [x] `MenuCard` allergy / options 조건부 표시와 가격 강조
- [x] `MenuCardList` 헤더 강조 및 BBQ 브랜딩 반영
- [x] 실제 백엔드 API 연동 (`src/lib/api.ts`)
- [x] `/api/chat` Next.js Route Handler 추가
- [x] `frontend/CLAUDE.md`를 폴더 전용 작업 지침으로 재구성
- [x] 프론트 전용 규칙을 `frontend/CLAUDE.md`로 통합
- [x] 프론트 중복 지침 파일 정리
- [x] `frontend/CLAUDE.md`에 객체 지향 로컬 계약 추가
- [x] ReadableStream/SSE 응답과 분할 프레임 파싱 지원
- [x] intent 진행 상태와 menu/CS source 표시 통합
- [x] 사용하지 않는 `src/lib/mockApi.ts` 제거
- [x] "AI 템플릿" 느낌 걷어내기: 떠 있는 카드 프레임·글로우 그림자·호버 들썩임·자간 대문자 라벨·액센트 바·이모지 타일 제거, 메뉴판형 `MenuCard`, 영수증형 `OrderStatusCard`, 공용 `AssistantAvatar`
- [x] 빈 화면 추천 질문을 실제 전송 버튼으로 연결 (`MessageList.onSend`)
- [x] `TypingIndicator`를 시간 기반 가짜 단계 대신 intent 한 줄 상태로 교체
- [x] 헤더는 로고 + `BBQ`만 두고, 화면 카피를 매장 직원 말투로 정리 (말투 기준은 `CLAUDE.md` "화면 카피")
- [x] 접근성 개선: 메시지 목록 `aria-live`, 로딩 `role="status"`, 배달/포장 `aria-pressed`
- [x] 채팅 화면 리디자인 (`docs/specs/chat-redesign.md`): 추천 결과를 전단지 메뉴판(1위 크게, 나머지 한 줄, 한 줄 누르면 자리 바꿈)으로, 주문 상태를 톱니 가장자리 영수증(합계 줄)으로, 배달·포장을 입력창 위 한 곳으로, 담기 문구를 "장바구니에 담기"로 통일, 라벨·모서리 정리, 참고 자료는 개발 모드에서만
- [x] 화면 회귀 테스트: `@playwright/test` + 가짜 SSE로 SPEC 인수조건 검증 (`e2e/`, `npm run test:e2e`, 운영 빌드는 `npm run test:e2e:prod`)
- [x] 옵션 모달 Escape 닫기, 열 때 포커스 이동, Tab 가두기, 닫을 때 포커스 복귀
- [x] 한 줄 메뉴를 고르면 포커스를 큰 자리 제목으로 옮김 (고른 줄이 사라져 포커스가 body로 떨어지던 문제)
- [x] 랜딩 페이지 (`docs/specs/landing-page.md`): `/` 랜딩(백엔드 호출 없음), 채팅은 `/chat`. 대화 예시는 채팅 컴포넌트를 `inert`로 그리고 같은 내용을 sr-only 글로 둠. 추천 질문은 `/chat?q=`로 한 번만 전송. 고지·추천 질문은 `src/lib/copy.ts` 한 곳

## 미완료
- [ ] 대화 히스토리 백엔드 전송
- [ ] 에러 바운더리 컴포넌트 추가
- [ ] 화면 캡처 비교(스크린샷 diff)는 아직 없음. 인수조건 테스트는 `e2e/`
- [ ] e2e 테스트를 CI(`frontend` 잡)에서 실행

## 리뷰 기록
- 2026-12-07 랜딩 페이지 1차 리뷰 (❌ 수정 후 재검토) — 모두 반영
  - 🔴 스크린리더 글 테스트 빈 통과: 스냅샷 범위를 `landing-example-text`로 좁히고 예시에만 있는 메뉴명·가격·결과 문장 단언. 숨기면 실패하는 것 확인
  - 🟡 뒤로가기 재전송: e2e로 재현됨 → `q`를 서버 prop 대신 마운트 때 `window.location`에서 읽고 지우도록 변경
  - 🟡 StrictMode 세션 덮어쓰기: 개발 서버에서 세션은 1번만 만들어져 재현 안 됨. `ignore` 정리 함수와 안전망 테스트는 추가
  - 🟡 예시 클릭 테스트 빈 통과: 1차 수정(클릭 좌표 `elementFromPoint` 검사)은 좌표가 화면 밖이라 여전히 빈 통과였음(2차 리뷰 🔴). "`inert`를 빼면 실패"도 뒤쪽 Tab 검사 덕분이었음 → 2차에서 수정, 아래 참고
  - 🟡 빈 `q` 경우 추가, 테스트 쪽 고지 복사 이유 주석
  - 💡 재연결 성공 후에도 첫 질문 전송(반영). 결합 이모지 200자 경계·빨강 위 포커스 테두리 대비는 미반영(영향 작음)
- 2026-12-07 랜딩 페이지 3차 리뷰 ✅ (🔴 없음). 🟡 승인 뒤 바뀐 SPEC 항목(고지 문장 통일, 헤더 BBQ 링크, 다시 연결 후 첫 질문 전송, 운영 빌드 세션 1번, sr-only 글)은 PR에서 소유자 확인 필요. 💡 보류: 다시 연결 테스트에 "나중에 또 보내지 않음" 단언 추가 / 다시 연결 테스트는 개발 모드 StrictMode 이중 실행 시 깨진다는 주석 / `handleRetry` 언마운트 보호
- 2026-12-07 랜딩 페이지 2차 리뷰 (❌ 수정 후 재검토) — 모두 반영
  - 🔴 예시 클릭 테스트: 한 줄 메뉴를 `scrollIntoViewIfNeeded`로 화면 안에 둔 뒤 누르고, 큰 자리 제목이 그대로인지 확인. `elementFromPoint` 검사는 삭제(Chrome은 inert 요소를 클릭 대상으로 잡지 않아 맞지 않음). 클릭 검사만 돌려 `inert`를 빼면 "자메이카 통다리 순살"로 바뀌어 실패하는 것 확인
  - 🟡 운영 빌드에서는 세션 요청을 정확히 1번으로 확인 (`metadata.mode === "prod"`). SPEC 변경분은 PR에서 소유자 확인 필요
  - 💡 다시 연결 성공 후 첫 질문 전송을 SPEC에 적고 e2e 추가(첫 세션만 실패시키는 `sessionFailsFirst` 목). `normalizeInitialQuery` 입력을 `string | null`로 축소
  - 추가 발견: 운영 빌드에서 랜딩 예시의 `menu-board` 때문에 "1번만" 테스트가 채팅 이동 전에 통과 조건을 봄 → 입력창·요청 수를 먼저 기다리게 수정
- 2026-12-07 채팅 화면 리디자인 1차 리뷰 ❌ (🔴 1). 🔴 한 줄 메뉴 선택 후 포커스 소실 + e2e가 `focus()`로 가림 → 큰 자리 제목으로 포커스 이동, Tab만 쓰는 테스트(`tabTo`)로 교체(수정 코드를 빼면 실패 확인). 🟡 반영: `test:e2e:prod`를 별도 설정 파일로(Windows), 실패 영수증 합계 숨김, 옵션 모달 Tab 가두기·키보드 선택 테스트, 합계 모름 테스트, 메뉴 0개 테스트 고정 대기 제거, "주문 방식" 보이는 글자와 접근 이름 통일. 💡 반영: `won`을 `src/lib/format.ts`로, SPEC 한 줄 메뉴 문구 정리, `:focus-visible` 주석, 빈 옵션명 처리. 미반영: 자리 바꿈 시 옵션 선택 초기화(의도한 동작), `mask` 접두사(오래된 브라우저는 톱니 없이 사각형)
- 2026-12-04 시각 리디자인 1차 리뷰 ✅ (🔴 없음). 반영: `aria-live`를 확정 메시지 목록으로 한정, 무료 옵션 "+0원" 숨김, 빈 카테고리 줄 제거, 빈 화면 마스코트 `alt=""`, 미사용 `order` intent 라벨 삭제, 들여쓰기 정리
- 2026-12-04 헤더·카피 리뷰 ✅ (🔴 없음). 반영: 첫 화면 설명을 카피 기준에 맞게 축약, 고지 문구 "BBQ 공식 사이트"로 통일, 고지 `aria-describedby` 연결. 탭 제목은 사용자 결정으로 "BBQ 메뉴 고르기"로 변경, 마스코트 이미지는 원본 유지
- 보류(💡): 세션 생성 전 추천 버튼 클릭이 조용히 무시됨 → 세션 준비 state로 비활성화 검토 / `order.currentUrl` http(s) 검증은 데이터 계약 변경이라 `api.ts:toMessage`에서 별도 작업
