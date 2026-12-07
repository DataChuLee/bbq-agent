/**
 * docs/specs/chat-redesign.md 인수조건.
 * 백엔드는 가짜 응답(e2e/support/mock.ts)으로 바꾼다.
 */
import { expect, test, type Page } from "@playwright/test";
import fixture from "./fixtures/order-messages.json";
import { buildCartRequestMessage } from "../src/lib/cartMessage";
import {
  THREE_MENUS,
  ask,
  clarificationBody,
  menuCardsBody,
  mockBackend,
  openChat,
  orderStatusBody,
  tabTo,
} from "./support/mock";

async function showMenus(page: Page, menus = THREE_MENUS) {
  const backend = await mockBackend(page, (body) =>
    body.selectedOrder
      ? orderStatusBody({ menu_name: body.selectedOrder.menuName })
      : menuCardsBody(menus),
  );
  await openChat(page);
  await ask(page, "매운 치킨 추천해줘");
  return backend;
}

const featured = (page: Page) => page.getByTestId("menu-featured");
const others = (page: Page) => page.getByTestId("menu-other");

test.describe("추천 결과 = 전단지 메뉴판", () => {
  test("메뉴 3개면 첫 메뉴만 크게, 나머지 2개는 한 줄로 보인다", async ({
    page,
  }) => {
    await showMenus(page);
    await expect(featured(page)).toHaveCount(1);
    const big = featured(page);
    await expect(
      big.getByRole("heading", { name: "황금올리브 핫윙" }),
    ).toBeVisible();
    await expect(
      big.getByRole("img", { name: "황금올리브 핫윙" }),
    ).toBeVisible();
    await expect(big.getByText("21,000원", { exact: true })).toBeVisible();
    await expect(big.getByText("매운맛 선호에 가장 잘 맞아요")).toBeVisible();
    await expect(
      big.getByRole("button", { name: /장바구니에 담기$/ }),
    ).toBeVisible();

    await expect(others(page)).toHaveCount(2);
    await expect(others(page).nth(0)).toContainText("자메이카 통다리");
    await expect(others(page).nth(0)).toContainText("23,000원");
    await expect(others(page).nth(1)).toContainText("핫황금올리브 치킨");
    await expect(
      page.getByRole("button", { name: /장바구니에 담기$/ }),
    ).toHaveCount(1);
  });

  test("메뉴 1개면 큰 자리만 있고 한 줄 목록은 없다", async ({ page }) => {
    await showMenus(page, THREE_MENUS.slice(0, 1));
    await expect(featured(page)).toHaveCount(1);
    await expect(page.getByTestId("menu-others")).toHaveCount(0);
  });

  test("메뉴 0개인 menu_cards 메시지는 아무것도 그리지 않는다", async ({
    page,
  }) => {
    await showMenus(page, []);
    await expect(page.getByText("매운 치킨 추천해줘")).toBeVisible();
    // 스트림이 끝나 입력창이 다시 켜진 뒤에 "없음"을 확인한다
    await expect(
      page.getByRole("textbox", { name: "메시지 입력" }),
    ).toBeEnabled();
    await expect(page.getByRole("status")).toHaveCount(0);
    await expect(page.getByTestId("menu-board")).toHaveCount(0);
    await expect(page.getByText(/골라봤어요/)).toHaveCount(0);
  });

  test("한 줄 메뉴를 누르면 큰 자리와 자리를 바꾼다", async ({ page }) => {
    await showMenus(page);
    await others(page).filter({ hasText: "자메이카 통다리" }).click();
    await expect(featured(page).getByRole("heading")).toHaveText(
      "자메이카 통다리",
    );
    await expect(others(page).nth(0)).toContainText("황금올리브 핫윙");
    await expect(others(page)).toHaveCount(2);
  });

  test("첫 메뉴에 사진이 없으면 사진 영역과 마스코트 없이 이름·가격을 크게 보인다", async ({
    page,
  }) => {
    await showMenus(page, [THREE_MENUS[2], THREE_MENUS[0]]);
    const big = featured(page);
    await expect(
      big.getByRole("heading", { name: "핫황금올리브 치킨" }),
    ).toBeVisible();
    await expect(big.locator("img")).toHaveCount(0);
  });

  test("사진을 불러오지 못하면 사진 영역이 사라진다", async ({ page }) => {
    const broken = { ...THREE_MENUS[0], imageURL: "/does-not-exist.png" };
    await showMenus(page, [broken]);
    await expect(
      featured(page).getByRole("heading", { name: "황금올리브 핫윙" }),
    ).toBeVisible();
    await expect(featured(page).locator("img")).toHaveCount(0);
  });

  test("메뉴 이름과 가격은 Black Han Sans로 쓴다", async ({ page }) => {
    await showMenus(page);
    const font = (loc: ReturnType<Page["locator"]>) =>
      loc.evaluate((el) => getComputedStyle(el).fontFamily);
    expect(await font(featured(page).getByRole("heading"))).toMatch(
      /Black Han Sans/,
    );
    expect(await font(featured(page).getByTestId("menu-price"))).toMatch(
      /Black Han Sans/,
    );
    expect(await font(others(page).first().getByTestId("menu-price"))).toMatch(
      /Black Han Sans/,
    );
  });

  test("추천 표시와 메뉴 분류 라벨이 없다", async ({ page }) => {
    await showMenus(page);
    const board = page.getByTestId("menu-board");
    await expect(featured(page)).toBeVisible();
    await expect(board.getByText("추천", { exact: true })).toHaveCount(0);
    await expect(board.getByText("치킨", { exact: true })).toHaveCount(0);
  });
});

test.describe("배달·포장은 대화에서 한 번만", () => {
  test("배달·포장 선택은 입력창 위 한 곳뿐이고 처음 값은 배달이다", async ({
    page,
  }) => {
    await showMenus(page);
    const groups = page.getByRole("group", { name: "주문 방식" });
    await expect(groups).toHaveCount(1);
    await expect(groups.getByRole("button", { name: "배달" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    await expect(groups.getByRole("button", { name: "포장" })).toHaveAttribute(
      "aria-pressed",
      "false",
    );
  });

  test("포장을 고르고 담으면 orderType이 pickup으로 간다", async ({ page }) => {
    const { requests } = await showMenus(page);
    await page
      .getByRole("group", { name: "주문 방식" })
      .getByRole("button", { name: "포장" })
      .click();
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    await expect.poll(() => requests.length).toBe(2);
    expect(requests[1].selectedOrder?.orderType).toBe("pickup");
  });

  test("담은 뒤 배달로 바꾸고 다른 메뉴를 담으면 delivery로 간다", async ({
    page,
  }) => {
    const { requests } = await showMenus(page);
    const group = page.getByRole("group", { name: "주문 방식" });
    await group.getByRole("button", { name: "포장" }).click();
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    await expect.poll(() => requests.length).toBe(2);
    await expect(page.getByTestId("receipt")).toBeVisible();

    await group.getByRole("button", { name: "배달" }).click();
    await others(page).filter({ hasText: "자메이카 통다리" }).click();
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    await expect.poll(() => requests.length).toBe(3);
    expect(requests[2].selectedOrder?.menuName).toBe("자메이카 통다리");
    expect(requests[2].selectedOrder?.orderType).toBe("delivery");
  });
});

test.describe("같은 행동은 같은 말로", () => {
  test("담기 버튼은 합계를 보여주고 옵션을 고르면 합계가 바뀐다", async ({
    page,
  }) => {
    await showMenus(page);
    const big = featured(page);
    await expect(
      big.getByRole("button", { name: "21,000원 장바구니에 담기" }),
    ).toBeVisible();
    await big.getByRole("button", { name: /옵션 고르기|개 선택/ }).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByText("순살", { exact: true }).click();
    await dialog.getByRole("button", { name: "선택 완료" }).click();
    await expect(
      big.getByRole("button", { name: "23,000원 장바구니에 담기" }),
    ).toBeVisible();
  });

  test("담기 버튼을 누르면 사용자 말풍선이 담기 문장으로 보인다", async ({
    page,
  }) => {
    await showMenus(page);
    const big = featured(page);
    await big.getByRole("button", { name: /옵션 고르기|개 선택/ }).click();
    const dialog = page.getByRole("dialog");
    await dialog.getByText("순살", { exact: true }).click();
    await dialog.getByRole("button", { name: "선택 완료" }).click();
    await big.getByRole("button", { name: /장바구니에 담기$/ }).click();
    await expect(
      page.getByText(fixture.cases[0].expected, { exact: true }),
    ).toBeVisible();
  });

  for (const c of fixture.cases) {
    test(`담기 문장 생성: ${c.expected}`, () => {
      expect(
        buildCartRequestMessage(
          c.menuName,
          c.options,
          c.orderType as "delivery" | "pickup",
        ),
      ).toBe(c.expected);
    });
  }

  test("화면 문구에 '주문 준비'가 없다", async ({ page }) => {
    await showMenus(page);
    await expect(page.getByText(/주문 준비/)).toHaveCount(0);
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    await expect(page.getByTestId("receipt")).toBeVisible();
    await expect(page.getByText(/주문 준비/)).toHaveCount(0);
  });

  test("옵션 모달에 '옵션 선택' 라벨이 없다", async ({ page }) => {
    await showMenus(page);
    await featured(page)
      .getByRole("button", { name: /옵션 고르기|개 선택/ })
      .click();
    const dialog = page.getByRole("dialog");
    await expect(
      dialog.getByRole("heading", { name: "황금올리브 핫윙" }),
    ).toBeVisible();
    await expect(dialog.getByText("옵션 선택", { exact: true })).toHaveCount(0);
  });

  test("되묻기 말풍선 위에 '조금만 더 알려주세요' 라벨이 없다", async ({
    page,
  }) => {
    await mockBackend(page, () => clarificationBody("몇 명이서 드실 건가요?"));
    await openChat(page);
    await ask(page, "치킨");
    await expect(page.getByText("몇 명이서 드실 건가요?")).toBeVisible();
    await expect(page.getByText("조금만 더 알려주세요")).toHaveCount(0);
  });

  test("담기 요청이 진행 중이면 '장바구니에 담는 중'이 보인다", async ({
    page,
  }) => {
    let release: () => void = () => {};
    const gate = new Promise<void>((r) => (release = r));
    await mockBackend(page, async (body) => {
      if (!body.selectedOrder) return menuCardsBody(THREE_MENUS);
      await gate;
      return orderStatusBody({ menu_name: body.selectedOrder.menuName });
    });
    await openChat(page);
    await ask(page, "매운 치킨 추천해줘");
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    await expect(page.getByRole("status")).toContainText("장바구니에 담는 중");
    release();
    await expect(page.getByTestId("receipt")).toBeVisible();
  });
});

test.describe("주문 상태 = 영수증", () => {
  async function orderWith(
    page: Page,
    status: Parameters<typeof orderStatusBody>[0],
  ) {
    await mockBackend(page, (body) =>
      body.selectedOrder ? orderStatusBody(status) : menuCardsBody(THREE_MENUS),
    );
    await openChat(page);
    await ask(page, "매운 치킨 추천해줘");
    await featured(page)
      .getByRole("button", { name: /장바구니에 담기$/ })
      .click();
    return page.getByTestId("receipt");
  }

  test("영수증에 상태 띠·메뉴명·주문 방식·옵션·합계가 보인다", async ({
    page,
  }) => {
    const receipt = await orderWith(page, {
      status: "cart_ready",
      menu_name: "황금올리브 핫윙",
      selected_options: ["한마리"],
      order_type: "delivery",
    });
    await expect(receipt).toContainText("장바구니에 담았어요");
    await expect(
      receipt.getByRole("heading", { name: "황금올리브 핫윙" }),
    ).toBeVisible();
    await expect(receipt).toContainText("배달");
    await expect(receipt).toContainText("한마리");
    await expect(receipt.getByTestId("receipt-total")).toContainText(
      "21,000원",
    );
  });

  test("담기 버튼 없이 주문 상태가 오면(합계를 모르면) 합계 줄이 없다", async ({
    page,
  }) => {
    await mockBackend(page, () =>
      orderStatusBody({ status: "cart_ready", menu_name: "황금올리브 핫윙" }),
    );
    await openChat(page);
    await ask(page, "황금올리브 핫윙 배달 장바구니에 담아줘.");
    const receipt = page.getByTestId("receipt");
    await expect(receipt).toBeVisible();
    await expect(receipt.getByTestId("receipt-total")).toHaveCount(0);
  });

  test("담지 못했으면(failed) 합계 줄이 없다", async ({ page }) => {
    const receipt = await orderWith(page, {
      status: "failed",
      menu_name: "황금올리브 핫윙",
    });
    await expect(receipt).toContainText("장바구니에 담지 못했어요");
    await expect(receipt.getByTestId("receipt-total")).toHaveCount(0);
  });

  test("메뉴명이 다르면 합계 줄이 없다", async ({ page }) => {
    const receipt = await orderWith(page, {
      status: "cart_ready",
      menu_name: "다른 메뉴",
    });
    await expect(receipt).toBeVisible();
    await expect(receipt.getByTestId("receipt-total")).toHaveCount(0);
  });

  test("missing_options가 있으면 확인할 옵션 줄이 빨간 글씨로 보인다", async ({
    page,
  }) => {
    const receipt = await orderWith(page, {
      status: "option_review",
      menu_name: "황금올리브 핫윙",
      missing_options: ["사이드 추가"],
    });
    const row = receipt.getByTestId("receipt-missing");
    await expect(row).toContainText("사이드 추가");
    const color = await row
      .locator("dd")
      .evaluate((el) => getComputedStyle(el).color);
    expect(color).toBe("rgb(232, 25, 44)");
  });

  test("missing_options가 없으면 확인할 옵션 줄이 없다", async ({ page }) => {
    const receipt = await orderWith(page, {
      status: "cart_ready",
      menu_name: "황금올리브 핫윙",
    });
    await expect(receipt).toBeVisible();
    await expect(receipt.getByTestId("receipt-missing")).toHaveCount(0);
  });
});

test.describe("빈 화면·오류", () => {
  test("첫 화면 추천 질문을 누르면 그 문장이 그대로 전송된다", async ({
    page,
  }) => {
    const { requests } = await mockBackend(page, () =>
      menuCardsBody(THREE_MENUS),
    );
    await openChat(page);
    await page.getByRole("button", { name: "안 매운 순살 있어?" }).click();
    await expect.poll(() => requests.length).toBe(1);
    expect(requests[0].content).toBe("안 매운 순살 있어?");
  });

  test("세션 생성이 실패하면 '백엔드' 없이 다시 연결 안내가 보인다", async ({
    page,
  }) => {
    await mockBackend(page, () => "", { sessionFails: true });
    await openChat(page);
    await expect(page.getByRole("button", { name: "다시 연결" })).toBeVisible();
    await expect(page.getByText(/백엔드/)).toHaveCount(0);
  });

  test("참고 자료 버튼은 개발 모드에서만 보인다 (운영 빌드: test:e2e:prod)", async ({
    page,
  }) => {
    const isProd = test.info().config.metadata.mode === "prod";
    await showMenus(page);
    await expect(featured(page)).toBeVisible();
    await expect(page.getByRole("button", { name: /참고 자료/ })).toHaveCount(
      isProd ? 0 : 1,
    );
  });
});

test.describe("품질 바닥선", () => {
  for (const width of [390, 1280]) {
    test(`${width}px 화면에서 가로 스크롤이 없다`, async ({ page }) => {
      await page.setViewportSize({ width, height: 844 });
      await mockBackend(page, (body) =>
        body.selectedOrder
          ? orderStatusBody({
              menu_name: "황금올리브 핫윙",
              missing_options: ["사이드 추가"],
            })
          : menuCardsBody(THREE_MENUS),
      );
      await openChat(page);
      await ask(page, "매운 치킨 추천해줘");
      await featured(page)
        .getByRole("button", { name: /장바구니에 담기$/ })
        .click();
      await expect(page.getByTestId("receipt")).toBeVisible();
      const overflow = await page.evaluate(() => {
        const els = [
          document.documentElement,
          ...document.querySelectorAll("*"),
        ];
        return els.some(
          (el) =>
            el.scrollWidth > el.clientWidth + 1 &&
            getComputedStyle(el).overflowX !== "hidden" &&
            getComputedStyle(el).overflowX !== "clip" &&
            el.clientWidth > 0 &&
            (el === document.documentElement ||
              getComputedStyle(el).overflowX === "auto" ||
              getComputedStyle(el).overflowX === "scroll"),
        );
      });
      expect(overflow).toBe(false);
    });
  }

  test("키보드 Tab만으로 한 줄 메뉴·배달포장·담기를 조작하고 포커스가 보인다", async ({
    page,
  }) => {
    const { requests } = await showMenus(page);
    // 첫 화면의 입력창에서 시작해 Shift+Tab만으로 한 줄 메뉴까지 간다
    await page.getByRole("textbox", { name: "메시지 입력" }).focus();
    const row = others(page).filter({ hasText: "자메이카 통다리" });
    await tabTo(page, row, { shift: true });
    await page.keyboard.press("Enter");
    await expect(featured(page).getByRole("heading")).toHaveText(
      "자메이카 통다리",
    );
    // 고른 줄이 사라져도 포커스는 body로 떨어지지 않고 큰 자리 제목으로 간다
    await expect(featured(page).getByRole("heading")).toBeFocused();

    const cart = featured(page).getByRole("button", {
      name: /장바구니에 담기$/,
    });
    await tabTo(page, cart);
    const outline = await cart.evaluate(
      (el) => getComputedStyle(el).outlineStyle,
    );
    expect(outline).not.toBe("none");

    const pickup = page
      .getByRole("group", { name: "주문 방식" })
      .getByRole("button", { name: "포장" });
    await tabTo(page, pickup);
    await page.keyboard.press("Space");
    await expect(pickup).toHaveAttribute("aria-pressed", "true");

    await tabTo(page, cart, { shift: true });
    await page.keyboard.press("Enter");
    await expect.poll(() => requests.length).toBe(2);
    expect(requests[1].selectedOrder?.menuName).toBe("자메이카 통다리");
    expect(requests[1].selectedOrder?.orderType).toBe("pickup");
  });

  test("옵션 모달을 키보드로 열고, 옵션을 고르고, Tab이 모달 밖으로 나가지 않는다", async ({
    page,
  }) => {
    await showMenus(page);
    const big = featured(page);
    await page.getByRole("textbox", { name: "메시지 입력" }).focus();
    const optionButton = big.getByRole("button", {
      name: /옵션 고르기|개 선택/,
    });
    await tabTo(page, optionButton, { shift: true });
    await page.keyboard.press("Enter");
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible();

    // Tab을 모달 안 요소 수보다 많이 눌러도 포커스는 모달 안에 있다
    for (let i = 0; i < 12; i += 1) {
      await page.keyboard.press("Tab");
      expect(
        await dialog.evaluate((el) => el.contains(document.activeElement)),
      ).toBe(true);
    }

    await tabTo(page, dialog.getByRole("radio", { name: /한마리/ }));
    await page.keyboard.press("ArrowDown");
    await expect(dialog.getByRole("radio", { name: /순살/ })).toBeChecked();
    await tabTo(page, dialog.getByRole("button", { name: "선택 완료" }));
    await page.keyboard.press("Enter");
    await expect(dialog).toHaveCount(0);
    await expect(
      big.getByRole("button", { name: "23,000원 장바구니에 담기" }),
    ).toBeVisible();
    // 닫으면 연 버튼으로 포커스가 돌아온다
    await expect(optionButton).toBeFocused();
  });

  test("옵션 모달은 Escape로 닫힌다", async ({ page }) => {
    await showMenus(page);
    await featured(page)
      .getByRole("button", { name: /옵션 고르기|개 선택/ })
      .click();
    await expect(page.getByRole("dialog")).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("dialog")).toHaveCount(0);
  });
});
