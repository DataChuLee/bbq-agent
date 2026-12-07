"use client";

import { useEffect, useRef } from "react";
import Image from "next/image";
import {
  ManualCheckpoint,
  Message,
  PriceSummary,
  SelectedOrder,
} from "@/types/chat";
import { SHOW_SOURCES } from "@/lib/devFlags";
import { ManualCheckpointCard } from "./ManualCheckpointCard";
import { MessageBubble } from "./MessageBubble";
import { MenuCardList } from "./MenuCardList";
import { OrderStatusCard } from "./OrderStatusCard";
import { SourceList } from "./SourceList";
import { TypingIndicator } from "./TypingIndicator";

const SUGGESTIONS = [
  "안 매운 순살 있어?",
  "둘이 먹을 세트 추천해줘",
  "치즈 들어간 메뉴 보여줘",
];

interface MessageListProps {
  messages: Message[];
  isLoading: boolean;
  onAddToCart: (
    order: Omit<SelectedOrder, "orderType">,
    priceSummary: PriceSummary,
  ) => void;
  /** 빈 화면의 추천 질문을 눌렀을 때 바로 전송한다 */
  onSend: (query: string) => void;
  manualCheckpoint: ManualCheckpoint | null;
  isResumingCheckpoint: boolean;
  onResumeCheckpoint: () => void;
  /** 스트리밍 중 누적 토큰. null이면 스트리밍 없음 */
  streamingContent: string | null;
  currentIntent: string | null;
  /** 담기 버튼으로 보낸 요청이 진행 중이면 진행 표시를 "장바구니에 담는 중"으로 고정한다 */
  isCartPending: boolean;
}

export function MessageList({
  messages,
  isLoading,
  onAddToCart,
  onSend,
  manualCheckpoint,
  isResumingCheckpoint,
  onResumeCheckpoint,
  streamingContent,
  currentIntent,
  isCartPending,
}: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading, manualCheckpoint, streamingContent]);

  const isStreaming = streamingContent !== null;

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 sm:px-6">
      {messages.length === 0 && !isStreaming && (
        <section className="mx-auto flex w-full max-w-4xl flex-col items-start gap-6 pt-6 sm:pt-12">
          <div className="flex items-center gap-4">
            <Image
              src="/bbq-mascot.png"
              alt=""
              width={72}
              height={72}
              className="rounded-2xl bg-accent"
            />
            <h2 className="font-display text-3xl leading-tight text-foreground sm:text-4xl">
              오늘 뭐 시킬까요?
            </h2>
          </div>
          <p className="text-base text-muted">
            먹고 싶은 걸 그대로 말해 주세요.
          </p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion}
                type="button"
                onClick={() => onSend(suggestion)}
                disabled={isLoading}
                className="h-11 rounded-lg border border-line bg-white px-4 text-sm font-medium text-foreground transition-colors hover:border-accent hover:text-accent disabled:opacity-50"
              >
                {suggestion}
              </button>
            ))}
          </div>
        </section>
      )}

      <div className="mx-auto flex w-full max-w-4xl flex-col gap-5">
        <div
          className="flex flex-col gap-5"
          aria-live="polite"
          aria-relevant="additions"
        >
          {messages.map((message) => {
            if (message.type === "menu_cards") {
              return (
                <div key={message.id}>
                  <MenuCardList
                    isLoading={isLoading}
                    message={message}
                    onAddToCart={onAddToCart}
                  />
                  {SHOW_SOURCES && message.sources && message.sources.length > 0 ? (
                    <div className="ml-12">
                      <SourceList sources={message.sources} />
                    </div>
                  ) : null}
                </div>
              );
            }
            if (message.type === "order_status") {
              return <OrderStatusCard key={message.id} message={message} />;
            }
            return <MessageBubble key={message.id} message={message} />;
          })}
        </div>

        {manualCheckpoint ? (
          <ManualCheckpointCard
            checkpoint={manualCheckpoint}
            isResuming={isResumingCheckpoint}
            onResume={onResumeCheckpoint}
          />
        ) : null}

        {/* 스트리밍 중: 토큰이 쌓이면 말풍선으로, 아직 없으면 TypingIndicator */}
        {manualCheckpoint ? null : isStreaming && streamingContent ? (
          <MessageBubble
            message={{
              id: "streaming",
              role: "assistant",
              type: "text",
              content: streamingContent,
              timestamp: new Date(),
            }}
          />
        ) : isLoading ? (
          <TypingIndicator
            key={isCartPending ? "cart" : (currentIntent ?? "pending")}
            intent={currentIntent}
            label={isCartPending ? "장바구니에 담는 중" : undefined}
          />
        ) : null}
      </div>

      <div ref={bottomRef} />
    </div>
  );
}
