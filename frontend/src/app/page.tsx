import Image from "next/image";
import Link from "next/link";

import { LandingExample } from "@/components/landing/LandingExample";
import { NOTICE, SUGGESTED_QUESTIONS } from "@/lib/copy";

/**
 * 랜딩 (docs/specs/landing-page.md). 서버 컴포넌트이고 /api/*를 부르지 않는다.
 * 빨강 넓은 면은 첫 화면 띠 한 곳, 노랑은 "메뉴 물어보기" 버튼 한 곳에만 쓴다.
 */
export default function Landing() {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="shrink-0 bg-foreground px-4 sm:px-6">
        <div className="mx-auto flex h-14 w-full max-w-4xl items-center gap-3">
          <Image
            src="/bbq-mascot.png"
            alt=""
            width={32}
            height={32}
            className="rounded-lg bg-accent"
          />
          <span className="font-display text-xl leading-none text-white">
            BBQ
          </span>
        </div>
      </header>

      <main data-testid="landing" className="flex flex-1 flex-col">
        <section className="bg-accent px-4 py-10 text-white sm:px-6 sm:py-16">
          <div className="mx-auto flex w-full max-w-4xl flex-col items-start gap-6">
            <h1 className="font-display text-[2.75rem] leading-[1.1] sm:text-7xl">
              먹고 싶은 걸
              <br />
              말하면 골라 드려요
            </h1>
            <p className="rounded-lg bg-white px-3 py-2 text-base font-bold text-foreground">
              {NOTICE}
            </p>
            <Link
              href="/chat"
              className="flex h-14 items-center rounded-lg bg-accent-yellow px-7 text-lg font-bold text-foreground transition-colors hover:bg-white"
            >
              메뉴 물어보기
            </Link>
            <ul className="flex flex-wrap gap-2">
              {SUGGESTED_QUESTIONS.map((question) => (
                <li key={question}>
                  <Link
                    href={`/chat?q=${encodeURIComponent(question)}`}
                    data-testid="landing-suggestion"
                    className="flex h-11 items-center rounded-lg border border-white/60 px-4 text-sm font-medium text-white transition-colors hover:bg-white hover:text-accent"
                  >
                    {question}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="px-4 py-12 sm:px-6">
          <div className="mx-auto grid w-full max-w-4xl gap-8 lg:grid-cols-[1fr_1.4fr] lg:items-start">
            <div>
              <dl className="flex flex-col border-t-2 border-foreground">
                <div className="flex gap-4 border-b border-dashed border-line py-4">
                  <dt className="w-16 shrink-0 font-display text-lg">해 줘요</dt>
                  <dd className="text-base">
                    메뉴를 골라 주고, BBQ 공식 사이트 장바구니에 담아 줘요.
                  </dd>
                </div>
                <div className="flex gap-4 border-b border-dashed border-line py-4">
                  <dt className="w-16 shrink-0 font-display text-lg">안 해요</dt>
                  <dd className="text-base">
                    결제는 하지 않아요. 결제는 BBQ 공식 사이트에서 직접 해요.
                  </dd>
                </div>
              </dl>
            </div>
            <div className="flex flex-col gap-4">
              <h2 className="font-display text-3xl leading-tight">대화 예시</h2>
              <LandingExample />
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
