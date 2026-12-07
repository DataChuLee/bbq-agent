"use client";

import { useEffect, useEffectEvent, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import {
  ManualCheckpoint,
  Message,
  OrderType,
  PriceSummary,
  SelectedOrder,
} from "@/types/chat";
import {
  createSession,
  resumeManualCheckpoint,
  streamMessage,
} from "@/lib/api";
import { buildCartRequestMessage } from "@/lib/cartMessage";
import { normalizeInitialQuery } from "@/lib/initialQuery";
import { MessageList } from "./MessageList";
import { InputBar } from "./InputBar";

function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

type PendingCart = { menuName: string; priceSummary: PriceSummary };

export function ChatContainer() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [streamingContent, setStreamingContent] = useState<string | null>(null);
  const [currentIntent, setCurrentIntent] = useState<string | null>(null);
  const [manualCheckpoint, setManualCheckpoint] =
    useState<ManualCheckpoint | null>(null);
  const [isResumingCheckpoint, setIsResumingCheckpoint] = useState(false);
  const [sessionError, setSessionError] = useState(false);
  const [orderType, setOrderType] = useState<OrderType>("delivery");
  /** 담기 버튼으로 보낸 요청이 진행 중일 때 true. 진행 표시를 의도와 관계없이 고정한다 */
  const [isCartPending, setIsCartPending] = useState(false);
  const sessionIdRef = useRef<string | null>(null);
  const pendingCartRef = useRef<PendingCart | null>(null);
  /**
   * 랜딩 추천 질문이 `/chat?q=`로 넘긴 첫 메시지. 마운트 때 주소에서 한 번 읽고 바로 지운다
   * (undefined = 아직 안 읽음). 서버 prop으로 받으면 뒤로가기 때 예전 값으로 다시 그려져 재전송된다.
   */
  const initialQueryRef = useRef<string | null | undefined>(undefined);
  /** 첫 메시지는 한 번만 보낸다 */
  const initialSentRef = useRef(false);

  function handleRetry() {
    setSessionError(false);
    createSession()
      .then((id) => {
        sessionIdRef.current = id;
        sendInitialQuery();
      })
      .catch(() => setSessionError(true));
  }

  function finishStream() {
    setIsLoading(false);
    setStreamingContent(null);
    setCurrentIntent(null);
    setManualCheckpoint(null);
    setIsResumingCheckpoint(false);
    setIsCartPending(false);
    pendingCartRef.current = null;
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
        const pending = pendingCartRef.current;
        const withPrice =
          msg.type === "order_status" &&
          pending &&
          pending.menuName === msg.order.menuName
            ? { ...msg, priceSummary: pending.priceSummary }
            : msg;
        setMessages((prev) => [...prev, withPrice]);
      },
      onDone: finishStream,
      onError: (err) => {
        console.error("스트리밍 오류:", err);
        setMessages((prev) => [
          ...prev,
          {
            id: generateId(),
            role: "assistant",
            type: "text",
            content: "답을 받지 못했어요. 잠시 뒤 다시 보내 주세요.",
            timestamp: new Date(),
          },
        ]);
        finishStream();
      },
    });
  }

  function sendInitialQuery() {
    const query = initialQueryRef.current;
    if (!query || initialSentRef.current) return;
    initialSentRef.current = true;
    void handleSend(query);
  }
  const onSessionReady = useEffectEvent(sendInitialQuery);

  useEffect(() => {
    if (initialQueryRef.current === undefined) {
      const url = new URL(window.location.href);
      initialQueryRef.current = normalizeInitialQuery(url.searchParams.get("q"));
      if (url.searchParams.has("q")) {
        // 새로고침·뒤로가기로 다시 보내지 않게 주소에서 지운다
        url.searchParams.delete("q");
        window.history.replaceState(
          window.history.state,
          "",
          url.pathname + url.search + url.hash,
        );
      }
    }
    // effect가 두 번 돌면(StrictMode) 먼저 만든 세션은 버린다. 늦게 끝난 쪽이 덮어쓰지 않게
    let ignore = false;
    createSession()
      .then((id) => {
        if (ignore) return;
        sessionIdRef.current = id;
        onSessionReady();
      })
      .catch((err) => {
        if (ignore) return;
        console.error("세션 생성 실패:", err);
        setSessionError(true);
      });
    return () => {
      ignore = true;
    };
  }, []);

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
          content: "장바구니 담기를 다시 시작하지 못했어요. 잠시 뒤 다시 눌러 주세요.",
          timestamp: new Date(),
        },
      ]);
    }
  }

  async function handleAddToCart(
    order: Omit<SelectedOrder, "orderType">,
    priceSummary: PriceSummary,
  ) {
    const selectedOrder: SelectedOrder = { ...order, orderType };
    pendingCartRef.current = { menuName: order.menuName, priceSummary };
    setIsCartPending(true);
    await handleSend(
      buildCartRequestMessage(order.menuName, order.options, orderType),
      selectedOrder,
    );
  }

  const header = (
    <header className="shrink-0 border-b-4 border-accent bg-foreground px-4 sm:px-6">
      <div className="mx-auto flex h-14 w-full max-w-4xl items-center gap-3">
        <Link href="/" className="flex items-center gap-3 rounded-lg">
          <Image
            src="/bbq-mascot.png"
            alt=""
            width={32}
            height={32}
            className="rounded-lg bg-accent"
          />
          <h1 className="font-display text-xl leading-none text-white">
            BBQ
          </h1>
        </Link>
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
              지금은 메뉴를 불러올 수 없어요.
            </p>
            <p className="text-sm text-muted">잠시 뒤 다시 연결해 주세요.</p>
            <button
              type="button"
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
          onAddToCart={handleAddToCart}
          onSend={handleSend}
          manualCheckpoint={manualCheckpoint}
          isResumingCheckpoint={isResumingCheckpoint}
          onResumeCheckpoint={handleResumeCheckpoint}
          streamingContent={streamingContent}
          currentIntent={currentIntent}
          isCartPending={isCartPending}
        />
        <InputBar
          onSend={handleSend}
          isLoading={isLoading}
          orderType={orderType}
          onOrderTypeChange={setOrderType}
        />
      </div>
    </div>
  );
}
