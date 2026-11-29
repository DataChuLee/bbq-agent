# 배포 전 차단 (주문 자동화 끄기·관리 API 보호) SPEC
> 상태: 승인됨 (2026-11-29)
> 이슈: 없음 (ponytail-audit 1·2번)

공개 배포 전에, 누구나 서버 자원과 비용을 쓰게 만드는 두 경로를 막는다.
서버에서 브라우저를 띄우는 주문 자동화는 끄고, 인덱스 재빌드 같은 관리 API는 관리자만 부르게 한다.

## 왜 (문제)
- 주문 요청("담아줘", 옵션 선택 주문)이 오면 서버 컴퓨터에서 브라우저와 LLM이 최대 300초 동안 돈다. 사용자는 그 브라우저를 볼 수 없고, 아무나 반복해서 부를 수 있다.
- `/knowledge/*`(재빌드·검색 미리보기)에 인증이 없고 CORS가 `*`다. 프론트 프록시가 `sessionId`를 인코딩하지 않아 `../knowledge/indexes/rebuild?` 같은 값으로 관리 API에 닿는다.

## 무엇을 (요구사항)
- 주문 자동화는 환경 변수 `BBQ_ORDER_ENABLED`가 `true`일 때만 동작한다. 기본값은 꺼짐이다.
- 꺼져 있으면 주문 노드는 브라우저를 띄우지 않고 안내 문구(text 응답)만 돌려준다.
- `/knowledge/*` 전체는 `X-Admin-Token` 헤더가 환경 변수 `ADMIN_API_TOKEN`과 같을 때만 허용한다. 값이 설정되지 않았으면 항상 거절한다.
- 브라우저가 백엔드를 직접 부르지 않으므로(Next 서버 프록시 경유) CORS 미들웨어를 제거한다.
- 프론트 프록시 두 곳(`api/chat`, `manual-checkpoints/.../resume`)은 경로에 넣는 값을 `encodeURIComponent`로 인코딩한다.

## 인수조건 (테스트로 옮겨질 문장)
- [x] `BBQ_ORDER_ENABLED`가 없을 때 주문 노드는 `prepare_bbq_order`를 부르지 않고 text 안내를 돌려준다
- [x] `BBQ_ORDER_ENABLED=true`일 때 기존 주문 노드 동작(테스트)이 그대로 통과한다
- [x] `ADMIN_API_TOKEN`이 없을 때 `/knowledge/status` 요청은 403이다
- [x] 헤더가 없거나 틀리면 403, 맞으면 200이다
- [x] `/sessions`, `/health`는 헤더 없이 그대로 동작한다
- [x] CORS 응답 헤더(`access-control-allow-origin`)가 나가지 않는다
- [x] 프론트 lint 통과

## 범위 밖
- 프론트의 주문 버튼 UI 숨기기 (누르면 백엔드 안내 문구가 나온다)
- 주문 자동화 코드 삭제 (나중에 다시 켤 수 있게 남긴다)
- 세션 저장소, 인덱스 배포, Redis 캐시 (감사 3~7번)
