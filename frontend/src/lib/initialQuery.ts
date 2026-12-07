export const MAX_INITIAL_QUERY_LENGTH = 200;

/**
 * 랜딩 추천 질문이 넘긴 `/chat?q=` 값을 첫 메시지로 정리한다.
 * 앞뒤 공백을 지우고 200자(코드 포인트 기준)까지만 남긴다. 남는 게 없으면 null.
 */
export function normalizeInitialQuery(value: string | null): string | null {
  const trimmed = (value ?? "").trim();
  if (!trimmed) return null;
  return Array.from(trimmed).slice(0, MAX_INITIAL_QUERY_LENGTH).join("");
}
