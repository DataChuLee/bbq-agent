import type { OrderType } from "@/types/chat";

/** 마지막 글자 받침에 맞춰 "로"/"으로"를 고른다. 받침 없음·ㄹ받침·한글이 아니면 "로". */
function withRo(word: string): string {
  const last = word.trim().slice(-1);
  if (!last) return word;
  const code = last.charCodeAt(0) - 0xac00;
  if (code < 0 || code > 11171) return `${word}로`;
  const jong = code % 28;
  return jong === 0 || jong === 8 ? `${word}로` : `${word}으로`;
}

/**
 * 담기 버튼이 보내는 사용자 메시지.
 * 백엔드 담기 규칙(graph/intent.py ORDER_MARKERS)에 걸리도록 "장바구니에 담아줘"로 끝난다.
 * 예시는 e2e/fixtures/order-messages.json 과 tests/test_order_message_marker.py 가 함께 검사한다.
 */
export function buildCartRequestMessage(
  menuName: string,
  options: string[],
  orderType: OrderType,
): string {
  const orderTypeText = orderType === "delivery" ? "배달" : "포장";
  const optionText = options.length > 0 ? ` ${withRo(options.join(", "))}` : "";
  return `${menuName}${optionText} ${orderTypeText} 장바구니에 담아줘.`;
}
