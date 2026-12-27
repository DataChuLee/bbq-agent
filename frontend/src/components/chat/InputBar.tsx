"use client";

import { KeyboardEvent, useRef, useState } from "react";
import { NOTICE } from "@/lib/copy";
import { OrderType } from "@/types/chat";

const ORDER_TYPES: Array<[OrderType, string]> = [
  ["delivery", "배달"],
  ["pickup", "포장"],
];

interface InputBarProps {
  onSend: (message: string) => void;
  isLoading: boolean;
  /** 대화 전체에서 한 번 고르는 주문 방식. 담기 버튼이 이 값을 보낸다 */
  orderType: OrderType;
  onOrderTypeChange: (orderType: OrderType) => void;
}

export function InputBar({
  onSend,
  isLoading,
  orderType,
  onOrderTypeChange,
}: InputBarProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  function handleSend() {
    const trimmed = value.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      handleSend();
    }
  }

  function handleInput() {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }

  const canSend = value.trim().length > 0 && !isLoading;

  return (
    <div className="shrink-0 border-t border-line bg-white px-4 py-3 sm:px-6">
      <div className="mx-auto max-w-4xl">
        <div className="mb-2 flex items-center gap-3">
          <span className="text-[13px] text-muted" id="order-type-label">
            주문 방식
          </span>
          <div
            className="inline-grid grid-cols-2 overflow-hidden rounded-lg border border-foreground"
            role="group"
            aria-labelledby="order-type-label"
          >
            {ORDER_TYPES.map(([value, label]) => (
              <button
                key={value}
                type="button"
                aria-pressed={orderType === value}
                className={[
                  "h-9 min-w-16 px-3 text-sm font-bold transition-colors",
                  orderType === value
                    ? "bg-foreground text-white"
                    : "bg-white text-foreground hover:bg-surface",
                ].join(" ")}
                onClick={() => onOrderTypeChange(value)}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
        <div className="flex items-end gap-2">
          <div className="relative flex-1">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => setValue(e.target.value)}
              onKeyDown={handleKeyDown}
              onInput={handleInput}
              rows={1}
              placeholder="예) 바삭한데 안 매운 치킨"
              disabled={isLoading}
              aria-label="메시지 입력"
              aria-describedby="input-notice"
              className="block w-full resize-none overflow-hidden rounded-xl border border-line bg-white px-4 py-2.5 text-base leading-7 text-foreground placeholder:text-muted focus:border-foreground focus:outline-none disabled:opacity-60"
              style={{ minHeight: "48px", maxHeight: "160px" }}
            />
          </div>
          <button
            onClick={handleSend}
            disabled={!canSend}
            className="flex h-12 shrink-0 items-center justify-center rounded-lg bg-accent px-5 text-[15px] font-bold text-white transition-colors hover:bg-accent-deep disabled:cursor-not-allowed disabled:bg-line disabled:text-muted"
          >
            전송
          </button>
        </div>
        <p id="input-notice" className="mt-2 text-[13px] text-muted">
          {NOTICE}
        </p>
      </div>
    </div>
  );
}
