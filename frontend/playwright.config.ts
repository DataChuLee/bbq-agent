import { defineConfig, devices } from "@playwright/test";

/**
 * 채팅 화면 인수조건 테스트 (docs/specs/chat-redesign.md).
 * 백엔드 없이 /api/* 를 가짜 응답으로 바꿔 화면만 확인한다.
 *
 * - npm run test:e2e       개발 서버(next dev)로 실행
 * - npm run test:e2e:prod  운영 빌드로 실행 (playwright.prod.config.ts)
 *
 * 브라우저가 없으면 한 번 `npx playwright install chromium`을 실행한다.
 * 테스트는 `test.info().config.metadata.mode`("dev" | "prod")로 모드를 안다.
 */
export function makeConfig(mode: "dev" | "prod") {
  const port = mode === "prod" ? 3201 : 3200;
  return defineConfig({
    metadata: { mode },
    testDir: "./e2e",
    fullyParallel: true,
    retries: process.env.CI ? 1 : 0,
    reporter: "list",
    use: {
      baseURL: `http://localhost:${port}`,
      trace: "off",
    },
    projects: [
      {
        name: "desktop",
        use: {
          ...devices["Desktop Chrome"],
          viewport: { width: 1280, height: 900 },
        },
      },
    ],
    webServer: {
      command:
        mode === "prod"
          ? `npx next build && npx next start -p ${port}`
          : `npx next dev -p ${port}`,
      url: `http://localhost:${port}`,
      reuseExistingServer: false,
      timeout: 240_000,
      stdout: "ignore",
      stderr: "pipe",
    },
  });
}

export default makeConfig("dev");
