"use client";

import { MenuCardList } from "@/components/chat/MenuCardList";
import { MessageBubble } from "@/components/chat/MessageBubble";
import { OrderStatusCard } from "@/components/chat/OrderStatusCard";
import {
  exampleCartRequest,
  exampleMenus,
  exampleQuestion,
  exampleReceipt,
  exampleTranscript,
} from "./exampleConversation";

function noop() {}

/**
 * 채팅과 같은 컴포넌트로 그린 대화 예시.
 * 화면은 inert(클릭·Tab·보조기기 모두 막힘)이고, 같은 내용을 sr-only 글로 함께 둔다.
 */
export function LandingExample() {
  return (
    <>
      <div
        inert
        data-testid="landing-example"
        className="flex flex-col gap-5 rounded-2xl border border-line bg-white p-4 sm:p-6"
      >
        <MessageBubble message={exampleQuestion} />
        <MenuCardList
          message={exampleMenus}
          isLoading={false}
          onAddToCart={noop}
        />
        <MessageBubble message={exampleCartRequest} />
        <OrderStatusCard message={exampleReceipt} />
      </div>
      <div data-testid="landing-example-text" className="sr-only">
        {exampleTranscript.map((line) => (
          <p key={line}>{line}</p>
        ))}
      </div>
    </>
  );
}
