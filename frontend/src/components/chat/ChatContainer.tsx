"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";
import { ManualCheckpoint, Message, SelectedOrder } from "@/types/chat";
import {
  createSession,
  resumeManualCheckpoint,
  streamMessage,
} from "@/lib/api";
import { MessageList } from "./MessageList";
import { InputBar } from "./InputBar";

function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

export function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [streamingContent, setStreamingContent] = useState<string | null>(null);
  const [currentIntent, setCurrentIntent] = useState<string | null>(null);
  const [manualCheckpoint, setManualCheckpoint] =
    useState<ManualCheckpoint | null>(null);
  const [isResumingCheckpoint, setIsResumingCheckpoint] = useState(false);
  const [sessionError, setSessionError] = useState(false);
  const sessionIdRef = useRef<string | null>(null);

  useEffect(() => {
    createSession()
      .then((id) => {
        sessionIdRef.current = id;
      })
      .catch((err) => {
        console.error("세션 생성 실패:", err);
        setSessionError(true);
      });
  }, []);

  function handleRetry() {
    setSessionError(false);
    createSession()
      .then((id) => {
        sessionIdRef.current = id;
      })
      .catch(() => setSessionError(true));
  }

  async function handleSend(
    query: string,
    selectedOrder: SelectedOrder | null = null,
  ) {
    if (!sessionIdRef.current) return;

    const userMessage: Message = {
      id: generateId(),
      role: "user",
      type: "text",
      content: query,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setStreamingContent("");
    setCurrentIntent(null);

    await streamMessage(sessionIdRef.current, query, selectedOrder, {
      onIntent: (intent) => {
        setCurrentIntent(intent);
      },
      onToken: (token) => {
        setStreamingContent((prev) => (prev ?? "") + token);
      },
      onManualCheckpoint: (checkpoint) => {
        setStreamingContent(null);
        setManualCheckpoint(checkpoint);
        setIsResumingCheckpoint(false);
      },
      onMessage: (msg) => {
        setStreamingContent(null);
        setManualCheckpoint(null);
        setMessages((prev) => [...prev, msg]);
      },
      onDone: () => {
        setIsLoading(false);
        setStreamingContent(null);
        setCurrentIntent(null);
        setManualCheckpoint(null);
        setIsResumingCheckpoint(false);
      },
      onError: (err) => {
        console.error("스트리밍 오류:", err);
        setStreamingContent(null);
        setMessages((prev) => [
          ...prev,
          {
            id: generateId(),
            role: "assistant",
            type: "text",
            content:
              "죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.",
            timestamp: new Date(),
          },
        ]);
        setIsLoading(false);
        setCurrentIntent(null);
        setManualCheckpoint(null);
        setIsResumingCheckpoint(false);
      },
    });
  }

  async function handleResumeCheckpoint() {
    if (!sessionIdRef.current || !manualCheckpoint || isResumingCheckpoint)
      return;

    setIsResumingCheckpoint(true);
    try {
      await resumeManualCheckpoint(
        sessionIdRef.current,
        manualCheckpoint.runId,
      );
      setManualCheckpoint(null);
      setStreamingContent("");
    } catch (err) {
      console.error("체크포인트 재개 실패:", err);
      setIsResumingCheckpoint(false);
      setMessages((prev) => [
        ...prev,
        {
          id: generateId(),
          role: "assistant",
          type: "text",
          content:
            "브라우저 작업을 다시 시작하지 못했습니다. 잠시 후 다시 눌러주세요.",
          timestamp: new Date(),
        },
      ]);
    }
  }

  async function handleOrderSelected(selectedOrder: SelectedOrder) {
    const orderTypeText =
      selectedOrder.orderType === "delivery" ? "배달" : "포장";
    const optionText =
      selectedOrder.options.length > 0
        ? ` 옵션: ${selectedOrder.options.join(", ")}`
        : "";

    await handleSend(
      `${selectedOrder.menuName}${optionText} ${orderTypeText} 주문 준비해줘.`,
      selectedOrder,
    );
  }

  const header = (
    <header className="shrink-0 border-b-4 border-accent bg-foreground px-4 sm:px-6">
      <div className="mx-auto flex h-14 w-full max-w-4xl items-center gap-3">
        <Image
          src="/bbq-mascot.png"
          alt=""
          width={32}
          height={32}
          className="rounded-md bg-accent"
        />
        <h1 className="font-display text-xl leading-none text-white">
          bb·q AI
        </h1>
      </div>
    </header>
  );

  if (sessionError) {
    return (
      <div className="flex h-dvh flex-col">
        {header}
        <div className="flex flex-1 px-4 sm:px-6">
          <div className="mx-auto flex w-full max-w-4xl flex-col items-start justify-center gap-4">
            <p className="text-base font-bold text-foreground">
              서버에 연결하지 못했어요.
            </p>
            <p className="text-sm text-muted">
              백엔드가 실행 중인지 확인한 뒤 다시 연결해 주세요.
            </p>
            <button
              onClick={handleRetry}
              className="h-11 rounded-lg bg-accent px-5 text-sm font-bold text-white transition-colors hover:bg-accent-deep"
            >
              다시 연결
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-dvh flex-col">
      {header}
      <div className="flex min-h-0 flex-1 flex-col overflow-hidden">
        <MessageList
          messages={messages}
          isLoading={isLoading}
          onOrderSelected={handleOrderSelected}
          onSend={handleSend}
          manualCheckpoint={manualCheckpoint}
          isResumingCheckpoint={isResumingCheckpoint}
          onResumeCheckpoint={handleResumeCheckpoint}
          streamingContent={streamingContent}
          currentIntent={currentIntent}
        />
        <InputBar onSend={handleSend} isLoading={isLoading} />
      </div>
    </div>
  );
}
