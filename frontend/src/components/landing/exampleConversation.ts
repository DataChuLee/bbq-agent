import { buildCartRequestMessage } from "@/lib/cartMessage";
import { SUGGESTED_QUESTIONS } from "@/lib/copy";
import { won } from "@/lib/format";
import type {
  MenuCardsMessage,
  OrderStatusMessage,
  TextMessage,
} from "@/types/chat";

/**
 * 랜딩 "대화 예시"용 고정 데이터. 실제 메뉴·가격표가 아니다.
 * 화면(LandingExample)과 스크린리더용 글(exampleTranscript)이 같은 데이터를 쓴다.
 */
const at = new Date("2026-12-07T09:00:00.000Z");

export const exampleQuestion: TextMessage = {
  id: "example-q",
  role: "user",
  type: "text",
  content: SUGGESTED_QUESTIONS[0],
  timestamp: at,
};

export const exampleMenus: MenuCardsMessage = {
  id: "example-menus",
  role: "assistant",
  type: "menu_cards",
  timestamp: at,
  cards: [
    {
      name: "황금올리브 순살",
      price: 22000,
      category: "치킨",
      description: "뼈 없이 튀긴 기본 후라이드",
      recommendationReason: "맵지 않고 먹기 편해요",
    },
    {
      name: "자메이카 통다리 순살",
      price: 23500,
      category: "치킨",
      description: "달콤한 소스 통다리",
      recommendationReason: "단맛이 강하고 맵지 않아요",
    },
    {
      name: "치즐링 순살",
      price: 23000,
      category: "치킨",
      description: "치즈 시즈닝을 뿌린 순살",
      recommendationReason: "고소한 치즈 맛",
    },
  ],
};

const picked = exampleMenus.cards[0];

export const exampleCartRequest: TextMessage = {
  id: "example-cart",
  role: "user",
  type: "text",
  content: buildCartRequestMessage(picked.name, [], "delivery"),
  timestamp: at,
};

export const exampleReceipt: OrderStatusMessage = {
  id: "example-receipt",
  role: "assistant",
  type: "order_status",
  timestamp: at,
  order: {
    status: "cart_ready",
    message: "",
    menuName: picked.name,
    expectedOptions: [],
    orderType: "delivery",
    currentUrl: "",
    nextAction: "",
  },
  priceSummary: { basePrice: picked.price, addPrice: 0, total: picked.price },
};

/** 스크린리더용 글. 예시 화면은 inert라 보조기기가 읽지 못한다 */
export const exampleTranscript: string[] = [
  `손님: ${exampleQuestion.content}`,
  `추천: ${exampleMenus.cards
    .map((card) => `${card.name} ${won(card.price)}원`)
    .join(", ")}`,
  `손님: ${exampleCartRequest.content}`,
  `결과: 장바구니에 담았어요. 합계 ${won(picked.price)}원`,
];
