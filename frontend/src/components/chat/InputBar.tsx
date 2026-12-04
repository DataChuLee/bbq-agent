"use client";

import { KeyboardEvent, useRef, useState } from "react";

interface InputBarProps {
  onSend: (message: string) => void;
  isLoading: boolean;
}

export function InputBar({ onSend, isLoading }: InputBarProps) {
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
        <div className="flex items-end gap-2">
          <div className="relative flex-1">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => setValue(e.target.value)}
              onKeyDown={handleKeyDown}
              onInput={handleInput}
              rows={1}
              placeholder="예) 안 매운 순살 있어?"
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
            className="flex h-12 shrink-0 items-center justify-center rounded-xl bg-accent px-5 text-[15px] font-bold text-white transition-colors hover:bg-accent-deep disabled:cursor-not-allowed disabled:bg-line disabled:text-muted"
          >
            전송
          </button>
        </div>
        <p id="input-notice" className="mt-2 text-[13px] text-muted">
          BBQ 공식 서비스가 아니에요. 결제는 BBQ 공식 사이트에서 해 주세요.
        </p>
      </div>
    </div>
  );
}
