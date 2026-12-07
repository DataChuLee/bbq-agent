/**
 * "참고 자료"(RAG 근거)는 개발 모드에서만 보인다 (docs/specs/chat-redesign.md 결정 4).
 * NODE_ENV는 빌드 때 고정되므로 운영 빌드에서는 관련 UI가 렌더링되지 않는다.
 */
export const SHOW_SOURCES = process.env.NODE_ENV !== "production";
