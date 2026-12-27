"use client";

import { useEffect, useRef, useState } from "react";
import { MenuCardsMessage, PriceSummary, SelectedOrder } from "@/types/chat";
import { AssistantAvatar } from "./AssistantAvatar";
import { MenuCard, MenuRow } from "./MenuCard";

interface MenuCardListProps {
  isLoading: boolean;
  message: MenuCardsMessage;
  onAddToCart: (
    order: Omit<SelectedOrder, "orderType">,
    priceSummary: PriceSummary,
  ) => void;
}

/**
 * 추천 결과 = 전단지 메뉴판.
 * 받은 순서의 첫 메뉴를 크게, 나머지는 한 줄씩 보여주고 한 줄을 누르면 자리를 바꾼다.
 * 순서는 백엔드 검색 결과를 그대로 쓴다 (다시 정렬하지 않음).
 */
export function MenuCardList({
  isLoading,
  message,
  onAddToCart,
}: MenuCardListProps) {
  const [featuredIndex, setFeaturedIndex] = useState(0);
  const headingRef = useRef<HTMLHeadingElement>(null);
  // 사용자가 한 줄 메뉴를 고른 뒤에만 포커스를 옮긴다 (첫 렌더에서는 옮기지 않음).
  // 고른 줄은 목록에서 빠지며 사라지므로, 옮기지 않으면 포커스가 body로 떨어진다.
  const userSelectedRef = useRef(false);
  useEffect(() => {
    if (!userSelectedRef.current) return;
    userSelectedRef.current = false;
    headingRef.current?.focus();
  }, [featuredIndex]);
  const { cards } = message;
  if (cards.length === 0) return null;

  const featured = cards[featuredIndex] ?? cards[0];
  const others = cards
    .map((card, index) => ({ card, index }))
    .filter(({ index }) => index !== featuredIndex);

  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <div data-testid="menu-board" className="min-w-0 max-w-2xl flex-1">
        <p className="mb-3 mt-1.5 text-[15px] text-foreground">
          {cards.length > 1
            ? `${cards.length}가지 골라봤어요.`
            : "이 메뉴는 어떠세요?"}
        </p>
        <MenuCard
          key={`${featured.name}-${featuredIndex}`}
          card={featured}
          isLoading={isLoading}
          onAddToCart={onAddToCart}
          headingRef={headingRef}
        />
        {others.length > 0 ? (
          <ul data-testid="menu-others" className="mt-2 px-1">
            {others.map(({ card, index }) => (
              <li key={`${card.name}-${index}`}>
                <MenuRow
                  card={card}
                  onSelect={() => {
                    userSelectedRef.current = true;
                    setFeaturedIndex(index);
                  }}
                />
              </li>
            ))}
          </ul>
        ) : null}
      </div>
    </div>
  );
}
