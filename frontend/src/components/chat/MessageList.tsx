"use client";

import { useEffect, useRef } from "react";
import Image from "next/image";
import { ManualCheckpoint, Message, SelectedOrder } from "@/types/chat";
import { ManualCheckpointCard } from "./ManualCheckpointCard";
import { MessageBubble } from "./MessageBubble";
import { MenuCardList } from "./MenuCardList";
import { OrderStatusCard } from "./OrderStatusCard";
import { SourceList } from "./SourceList";
import { TypingIndicator } from "./TypingIndicator";

const SUGGESTIONS = [
  "매운 치킨 추천해줘",
  "혼자 먹기 좋은 메뉴 뭐 있어?",
  "주문 취소는 어떻게 해?",
];

interface MessageListProps {
  messages: Message[];
  isLoading: boolean;
  onOrderSelected: (selectedOrder: SelectedOrder) => void;
  /** 빈 화면의 추천 질문을 눌렀을 때 바로 전송한다 */
  onSend: (query: string) => void;
  manualCheckpoint: ManualCheckpoint | null;
  isResumingCheckpoint: boolean;
  onResumeCheckpoint: () => void;
  /** 스트리밍 중 누적 토큰. null이면 스트리밍 없음 */
  streamingContent: string | null;
  currentIntent: string | null;
}

export function MessageList({
  messages,
  isLoading,
  onOrderSelected,
  onSend,
  manualCheckpoint,
  isResumingCheckpoint,
  onResumeCheckpoint,
  streamingContent,
  currentIntent,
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
              무엇을 드시고 싶으세요?
            </h2>
          </div>
          <p className="text-base text-muted">
            메뉴 추천, 주문 준비, 배달·취소 문의를 도와드려요.
          </p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((suggestion) => (
              <button
                key={suggestion}
                type="button"
                onClick={() => onSend(suggestion)}
                disabled={isLoading}
                className="h-11 rounded-full border border-line bg-white px-4 text-sm font-medium text-foreground transition-colors hover:border-accent hover:text-accent disabled:opacity-50"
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
                    onOrderSelected={onOrderSelected}
                  />
                  {message.sources && message.sources.length > 0 ? (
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
            key={currentIntent ?? "pending"}
            intent={currentIntent}
          />
        ) : null}
      </div>

      <div ref={bottomRef} />
    </div>
  );
}
