import { expect, test, type Page, type Request } from "@playwright/test";

import { menuCardsBody, mockBackend, openChat, tabTo } from "./support/mock";

/** docs/specs/landing-page.md 인수조건 */

// 소스 상수(src/lib/copy.ts)를 가져오지 않고 일부러 복사한다.
// 문장이 바뀌면 이 테스트가 깨져서, 두 화면의 고지가 같은지 사람이 다시 보게 된다.
const NOTICE =
  "BBQ 공식 서비스가 아니에요. 결제는 BBQ 공식 사이트에서 해 주세요.";

/** /api/* 로 나간 요청을 모은다 */
function collectApiRequests(page: Page): Request[] {
  const list: Request[] = [];
  page.on("request", (req) => {
    if (new URL(req.url()).pathname.startsWith("/api/")) list.push(req);
  });
  return list;
}

const landingHeading = (page: Page) =>
  page.getByRole("heading", { level: 1 });
const askLink = (page: Page) =>
  page.getByRole("link", { name: "메뉴 물어보기" });
const notice = (page: Page) =>
  page.getByTestId("landing").getByText(NOTICE, { exact: true });

test.describe("랜딩 첫 화면", () => {
  test("열면 랜딩이 보이고 백엔드를 부르지 않는다", async ({ page }) => {
    const api = collectApiRequests(page);
    await page.goto("/");
    await expect(page.getByTestId("landing")).toBeVisible();
    await expect(landingHeading(page)).toBeVisible();
    await page.waitForTimeout(2000);
    expect(api.map((r) => r.url())).toEqual([]);
  });

  test("세션 API가 실패해도 랜딩은 그대로 보인다", async ({ page }) => {
    await mockBackend(page, () => "", { sessionFails: true });
    await page.goto("/");
    await expect(askLink(page)).toBeVisible();
    await expect(page.getByText("지금은 메뉴를 불러올 수 없어요.")).toHaveCount(
      0,
    );
  });

  for (const viewport of [
    { width: 1280, height: 900 },
    { width: 390, height: 844 },
  ]) {
    test(`${viewport.width}×${viewport.height}에서 제목·버튼·고지가 스크롤 없이 보인다`, async ({
      page,
    }) => {
      await page.setViewportSize(viewport);
      await page.goto("/");
      for (const locator of [landingHeading(page), askLink(page), notice(page)]) {
        const box = await locator.boundingBox();
        expect(box, "요소가 그려져야 한다").not.toBeNull();
        expect(box!.y).toBeGreaterThanOrEqual(0);
        expect(box!.y + box!.height).toBeLessThanOrEqual(viewport.height);
      }
    });
  }

  test("고지는 16px 이상이고 채팅 입력창 아래 고지와 같은 문장이다", async ({
    page,
  }) => {
    await page.goto("/");
    const size = await notice(page).evaluate((el) =>
      parseFloat(getComputedStyle(el).fontSize),
    );
    expect(size).toBeGreaterThanOrEqual(16);

    await mockBackend(page, () => "");
    await openChat(page);
    await expect(page.locator("#input-notice")).toHaveText(NOTICE);
  });

  test("탭 제목과 설명에 '주문'·'공식'이 없다", async ({ page }) => {
    await mockBackend(page, () => "");
    for (const path of ["/", "/chat"]) {
      await page.goto(path);
      const title = await page.title();
      const description =
        (await page
          .locator('meta[name="description"]')
          .getAttribute("content")) ?? "";
      for (const word of ["주문", "공식"]) {
        expect(title).not.toContain(word);
        expect(description).not.toContain(word);
      }
    }
  });

  test("모서리 둥글기는 2xl·xl·lg·full만 쓴다", async ({ page }) => {
    await page.goto("/");
    const used = await page.getByTestId("landing").evaluate((root) => {
      const found = new Set<string>();
      for (const el of [root, ...root.querySelectorAll("*")]) {
        const cls = el.getAttribute("class") ?? "";
        for (const m of cls.matchAll(/(?:^|\s)(?:[\w-]+:)?(rounded(?:-[\w]+)?)/g))
          found.add(m[1]);
      }
      return [...found];
    });
    const allowed = ["rounded-2xl", "rounded-xl", "rounded-lg", "rounded-full"];
    expect(used.filter((c) => !allowed.includes(c))).toEqual([]);
  });
});

test.describe("채팅으로 넘어가기", () => {
  test("'메뉴 물어보기'를 누르면 /chat에서 입력창이 보이고 세션을 만든다", async ({
    page,
  }) => {
    await mockBackend(page, () => "");
    await page.goto("/");
    let sessionCount = 0;
    page.on("request", (r) => {
      if (new URL(r.url()).pathname === "/api/sessions") sessionCount += 1;
    });
    const session = page.waitForRequest("**/api/sessions");
    await askLink(page).click();
    await session;
    await expect(page).toHaveURL(/\/chat$/);
    if (test.info().config.metadata.mode === "prod") {
      // 운영 빌드에는 StrictMode 이중 실행이 없으므로 세션은 정확히 1번이다
      await page.waitForTimeout(500);
      expect(sessionCount).toBe(1);
    }
    await expect(page.getByRole("textbox", { name: "메시지 입력" })).toBeVisible();
  });

  test("채팅 헤더의 BBQ를 누르면 랜딩으로 돌아간다", async ({ page }) => {
    await mockBackend(page, () => "");
    await openChat(page);
    await page.getByRole("link", { name: "BBQ" }).click();
    await expect(page).toHaveURL(/\/$/);
    await expect(page.getByTestId("landing")).toBeVisible();
  });

  test("Tab만으로 '메뉴 물어보기'와 추천 질문에 닿고 테두리가 보인다", async ({
    page,
  }) => {
    await page.goto("/");
    await page.locator("body").click({ position: { x: 1, y: 1 } });
    for (const target of [
      askLink(page),
      page.getByTestId("landing-suggestion").first(),
    ]) {
      await tabTo(page, target);
      const outline = await target.evaluate(
        (el) => getComputedStyle(el).outlineStyle,
      );
      expect(outline).toBe("solid");
    }
  });
});

test.describe("대화 예시", () => {
  test("채팅과 같은 메뉴판·영수증 컴포넌트로 그린다", async ({ page }) => {
    await page.goto("/");
    const example = page.getByTestId("landing-example");
    await expect(page.getByText("대화 예시", { exact: true })).toBeVisible();
    await expect(example.getByTestId("menu-featured")).toBeVisible();
    await expect(example.getByTestId("receipt")).toBeVisible();
  });

  test("예시 안의 버튼은 눌러도 요청이 없고 Tab이 들어가지 않는다", async ({
    page,
  }) => {
    const api = collectApiRequests(page);
    await page.goto("/");
    const example = page.getByTestId("landing-example");
    // 한 줄 메뉴는 누르면 큰 자리로 올라간다. 막혀 있으면 큰 자리 메뉴가 그대로다
    const featured = example.getByTestId("menu-featured").locator("h3");
    const before = await featured.textContent();
    const row = example.getByTestId("menu-other").first();
    // 화면 밖 좌표는 눌러도 아무 일이 없어 빈 통과가 된다. 먼저 화면 안으로 가져온다
    await row.scrollIntoViewIfNeeded();
    const box = await row.boundingBox();
    expect(box).not.toBeNull();
    const viewport = page.viewportSize()!;
    const x = box!.x + box!.width / 2;
    const y = box!.y + box!.height / 2;
    expect(y).toBeGreaterThan(0);
    expect(y).toBeLessThan(viewport.height);
    await page.mouse.click(x, y);
    // inert가 없으면 이 줄이 큰 자리로 올라가 제목이 바뀐다
    await expect(featured).toHaveText(before!);

    await page.locator("body").click({ position: { x: 1, y: 1 } });
    for (let i = 0; i < 25; i += 1) {
      await page.keyboard.press("Tab");
      const inside = await example.evaluate((el) =>
        el.contains(document.activeElement),
      );
      expect(inside).toBe(false);
    }
    expect(api).toHaveLength(0);
    await expect(page.getByRole("dialog")).toHaveCount(0);
  });

  test("예시 대화가 스크린리더용 글로도 있다", async ({ page }) => {
    await page.goto("/");
    // 범위를 sr-only 글로 좁힌다. 추천 질문 링크에도 같은 문장이 있어서 넓게 보면 빈 통과가 된다
    const snapshot = await page
      .getByTestId("landing-example-text")
      .ariaSnapshot();
    expect(snapshot).toContain("손님: 안 매운 순살 있어?");
    expect(snapshot).toContain("자메이카 통다리 순살 23,500원");
    expect(snapshot).toContain("결과: 장바구니에 담았어요");
  });
});

test.describe("추천 질문으로 바로 시작", () => {
  test("추천 질문을 누르면 /chat에서 그 질문을 1번만 보내고 주소에서 q를 지운다", async ({
    page,
  }) => {
    const { requests } = await mockBackend(page, () =>
      menuCardsBody([{ name: "황금올리브 치킨", price: 20000 }]),
    );
    await page.goto("/");
    const suggestion = page.getByTestId("landing-suggestion").first();
    const question = (await suggestion.textContent())!.trim();
    await suggestion.click();

    // 랜딩 대화 예시에도 menu-board가 있으므로, 채팅 화면(입력창)과 요청을 먼저 기다린다
    await expect(page.getByRole("textbox", { name: "메시지 입력" })).toBeVisible();
    await expect.poll(() => requests.length).toBe(1);
    await expect(page).toHaveURL(/\/chat$/);
    expect(requests.map((r) => r.content)).toEqual([question]);

    await page.reload();
    await expect(page.getByRole("textbox", { name: "메시지 입력" })).toBeVisible();
    await page.waitForTimeout(1000);
    expect(requests).toHaveLength(1);
  });

  test("q가 200자를 넘으면 200자로 잘라 보낸다", async ({ page }) => {
    const { requests } = await mockBackend(page, () =>
      menuCardsBody([{ name: "황금올리브 치킨", price: 20000 }]),
    );
    const long = "가".repeat(250);
    await openChat(page, `/chat?q=${encodeURIComponent(`  ${long}  `)}`);
    await expect(page.getByTestId("menu-board")).toBeVisible();
    expect(requests.map((r) => r.content)).toEqual(["가".repeat(200)]);
  });

  for (const q of ["", "   "]) {
    test(`q가 ${q ? "공백뿐" : "빈 값"}이면 아무것도 보내지 않는다`, async ({
      page,
    }) => {
      const { requests } = await mockBackend(page, () => "");
      await openChat(page, `/chat?q=${encodeURIComponent(q)}`);
      await page.waitForTimeout(1000);
      expect(requests).toHaveLength(0);
      await expect(page).toHaveURL(/\/chat$/);
    });
  }

  test("랜딩으로 돌아갔다가 뒤로가기로 와도 질문을 다시 보내지 않는다", async ({
    page,
  }) => {
    const { requests } = await mockBackend(page, () =>
      menuCardsBody([{ name: "황금올리브 치킨", price: 20000 }]),
    );
    await page.goto("/");
    await page.getByTestId("landing-suggestion").first().click();
    await expect.poll(() => requests.length).toBe(1);
    await expect(page.getByTestId("menu-board")).toBeVisible();
    await page.getByRole("link", { name: "BBQ" }).click();
    await expect(page.getByTestId("landing")).toBeVisible();
    await page.goBack();
    await expect(page.getByRole("textbox", { name: "메시지 입력" })).toBeVisible();
    await page.waitForTimeout(1000);
    expect(requests).toHaveLength(1);
  });

  test("세션 실패 뒤 다시 연결에 성공하면 첫 질문을 그때 보낸다", async ({
    page,
  }) => {
    const { requests } = await mockBackend(
      page,
      () => menuCardsBody([{ name: "황금올리브 치킨", price: 20000 }]),
      { sessionFailsFirst: true },
    );
    await openChat(page, "/chat?q=hello");
    await expect(page.getByText("지금은 메뉴를 불러올 수 없어요.")).toBeVisible();
    expect(requests).toHaveLength(0);
    await page.getByRole("button", { name: "다시 연결" }).click();
    await expect.poll(() => requests.map((r) => r.content)).toEqual(["hello"]);
  });

  test("첫 질문과 이어지는 질문이 같은 세션으로 간다", async ({ page }) => {
    const { requests } = await mockBackend(
      page,
      () => menuCardsBody([{ name: "황금올리브 치킨", price: 20000 }]),
      { uniqueSessions: true },
    );
    await openChat(page, "/chat?q=hello");
    await expect(page.getByTestId("menu-board")).toBeVisible();
    // effect가 두 번 돌아 세션이 여러 번 만들어져도(StrictMode) 대화는 한 세션으로 이어져야 한다.
    // 2026-12-07 기준 개발 서버에서는 세션을 한 번만 만들어서, 이 테스트는 그 경우를 지키는 안전망이다
    await page.waitForTimeout(500);
    await page.getByRole("textbox", { name: "메시지 입력" }).fill("다른 거");
    await page.getByRole("button", { name: "전송" }).click();
    await expect.poll(() => requests.length).toBe(2);
    expect(requests[1].sessionId).toBe(requests[0].sessionId);
  });

  test("세션 만들기가 실패하면 q를 보내지 않고 오류 화면을 보인다", async ({
    page,
  }) => {
    const { requests } = await mockBackend(page, () => "", {
      sessionFails: true,
    });
    await openChat(page, "/chat?q=hello");
    await expect(page.getByText("지금은 메뉴를 불러올 수 없어요.")).toBeVisible();
    await page.waitForTimeout(500);
    expect(requests).toHaveLength(0);
  });
});
