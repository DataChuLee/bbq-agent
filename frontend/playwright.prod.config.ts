import { makeConfig } from "./playwright.config";

/** 운영 빌드(next build && next start)로 같은 테스트를 돌린다. 셸 환경 변수 문법 없이 Windows에서도 동작 */
export default makeConfig("prod");
