"use client";

import { AssistantAvatar } from "./AssistantAvatar";

/** 백엔드가 알려준 intent에 맞춘 한 줄 상태. 시간 기반 가짜 단계는 쓰지 않는다. */
const INTENT_LABEL: Record<string, string> = {
  menu: "메뉴 찾는 중",
  menu_followup: "다른 메뉴 찾는 중",
  cs: "문의 내용 확인 중",
};

interface TypingIndicatorProps {
  intent?: string | null;
  /** 주어지면 intent 대신 이 문구를 보인다 */
  label?: string;
}

export function TypingIndicator({ intent, label: override }: TypingIndicatorProps) {
  const label =
    override ?? (intent ? (INTENT_LABEL[intent] ?? "답변 준비 중") : null);

  return (
    <div className="flex items-start gap-3" role="status">
      <AssistantAvatar />
      <div className="flex h-11 items-center gap-3 rounded-xl bg-surface px-4">
        <span className="flex items-center gap-1" aria-hidden="true">
          {[0, 160, 320].map((delay) => (
            <span
              key={delay}
              className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent"
              style={{ animationDelay: `${delay}ms` }}
            />
          ))}
        </span>
        <span className="text-[13px] text-muted">{label ?? "잠시만요"}</span>
      </div>
    </div>
  );
}
