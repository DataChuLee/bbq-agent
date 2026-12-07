import type { Locator, Page, Request } from "@playwright/test";

/** 백엔드 SSE 한 프레임 */
export function sse(event: Record<string, unknown>): string {
  return `data: ${JSON.stringify(event)}\n\n`;
}

const now = "2026-12-07T09:00:00.000Z";

export type MockMenu = {
  name: string;
  price: number;
  category?: string;
  description?: string;
  recommendation_reason?: string;
  imageURL?: string;
  options?: string;
  allergy?: string;
};

/** 부분육 필수 1개 + 사이드 선택 옵션 (OptionSelectorModal JSON 형식) */
export const OPTIONS_JSON = JSON.stringify([
  {
    group_name: "부분육 변경",
    required_select_count: 1,
    max_select_count: 1,
    items: [
      { name: "한마리", add_price: 0 },
      { name: "순살", add_price: 2000 },
      { name: "윙봉", add_price: 3000 },
    ],
  },
  {
    group_name: "사이드 추가",
    required_select_count: 0,
    max_select_count: 3,
    optional_select: [
      { name: "치즈볼", add_price: 4500 },
      { name: "콜라 1.25L", add_price: 2500 },
    ],
  },
]);

export const THREE_MENUS: MockMenu[] = [
  {
    name: "황금올리브 핫윙",
    category: "치킨",
    price: 21000,
    description: "매콤한 소스를 입힌 윙 부위 치킨",
    recommendation_reason: "매운맛 선호에 가장 잘 맞아요",
    imageURL: "/bbq-mascot.png",
    options: OPTIONS_JSON,
    allergy: "대두, 밀, 닭고기",
  },
  {
    name: "자메이카 통다리",
    category: "치킨",
    price: 23000,
    description: "자메이카 소스 통다리 구이",
    recommendation_reason: "은은한 매운맛",
    imageURL: "/bbq-mascot.png",
  },
  {
    name: "핫황금올리브 치킨",
    category: "치킨",
    price: 22500,
    description: "핫 시즈닝을 뿌린 황금올리브",
    recommendation_reason: "대표 메뉴의 매운 버전",
  },
];

export function menuCardsBody(menus: MockMenu[], withSources = true): string {
  return (
    sse({ event: "intent", intent: "menu" }) +
    sse({
      event: "message",
      message: {
        id: `m-${menus.length}-${Math.random()}`,
        role: "assistant",
        type: "menu_cards",
        content: null,
        items: menus,
        created_at: now,
      },
      sources: withSources
        ? [
            {
              source_type: "menu",
              content: "황금올리브 핫윙 메뉴 정보",
              score: 0.8,
            },
          ]
        : [],
    }) +
    sse({ event: "done" })
  );
}

export type MockOrderStatus = {
  status?: string;
  message?: string;
  menu_name?: string;
  selected_options?: string[];
  missing_options?: string[];
  order_type?: "delivery" | "pickup" | "";
  next_action?: string;
};

export function orderStatusBody(order: MockOrderStatus): string {
  return (
    sse({
      event: "message",
      message: {
        id: `o-${Math.random()}`,
        role: "assistant",
        type: "order_status",
        content: null,
        items: [order],
        created_at: now,
      },
    }) + sse({ event: "done" })
  );
}

export function clarificationBody(text: string): string {
  return (
    sse({
      event: "message",
      message: {
        id: `c-${Math.random()}`,
        role: "assistant",
        type: "clarification",
        content: text,
        items: null,
        created_at: now,
      },
    }) + sse({ event: "done" })
  );
}

export type ChatResponder = (
  body: ChatRequestBody,
  index: number,
) => string | Promise<string>;

export type ChatRequestBody = {
  sessionId: string;
  content: string;
  selectedOrder?: {
    menuName: string;
    options: string[];
    orderType: "delivery" | "pickup";
  } | null;
};

/**
 * /api/sessions 와 /api/chat 을 가짜 응답으로 바꾼다.
 * 반환값의 requests 에 /api/chat 요청 본문이 순서대로 쌓인다.
 */
export async function mockBackend(
  page: Page,
  responder: ChatResponder,
  opts: {
    sessionFails?: boolean;
    /** 첫 세션 요청만 실패시킨다 (다시 연결 흐름) */
    sessionFailsFirst?: boolean;
    uniqueSessions?: boolean;
  } = {},
): Promise<{ requests: ChatRequestBody[] }> {
  const requests: ChatRequestBody[] = [];
  let sessionCount = 0;
  await page.route("**/api/sessions", (route) => {
    sessionCount += 1;
    return opts.sessionFails || (opts.sessionFailsFirst && sessionCount === 1)
      ? route.fulfill({
          status: 502,
          contentType: "application/json",
          body: "{}",
        })
      : route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify({
            sessionId: opts.uniqueSessions ? `s-${sessionCount}` : "s-e2e",
          }),
        });
  });
  await page.route("**/api/chat", async (route) => {
    const body = (route.request() as Request).postDataJSON() as ChatRequestBody;
    requests.push(body);
    const text = await responder(body, requests.length - 1);
    await route.fulfill({
      status: 200,
      contentType: "text/event-stream",
      body: text,
    });
  });
  return { requests };
}

/** 채팅 화면을 열고 세션이 만들어질 때까지 기다린다. path로 `/chat?q=…`도 연다 */
export async function openChat(page: Page, path = "/chat"): Promise<void> {
  const session = page.waitForResponse("**/api/sessions");
  await page.goto(path);
  await session;
}

/** 입력창으로 질문을 보낸다 */
export async function ask(page: Page, text: string): Promise<void> {
  await page.getByRole("textbox", { name: "메시지 입력" }).fill(text);
  await page.getByRole("button", { name: "전송" }).click();
}

/**
 * Tab(또는 Shift+Tab)만 눌러 target에 포커스가 갈 때까지 이동한다.
 * locator.focus()로 건너뛰지 않으므로 실제 키보드 이동 순서를 검증한다.
 */
export async function tabTo(
  page: Page,
  target: Locator,
  { shift = false, max = 30 }: { shift?: boolean; max?: number } = {},
): Promise<void> {
  for (let i = 0; i < max; i += 1) {
    if (await target.evaluate((el) => el === document.activeElement)) return;
    await page.keyboard.press(shift ? "Shift+Tab" : "Tab");
  }
  throw new Error(`Tab ${max}번 안에 대상에 닿지 못함`);
}
