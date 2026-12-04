import { MenuCardsMessage, SelectedOrder } from "@/types/chat";
import { AssistantAvatar } from "./AssistantAvatar";
import { MenuCard } from "./MenuCard";

interface MenuCardListProps {
  isLoading: boolean;
  message: MenuCardsMessage;
  onOrderSelected: (selectedOrder: SelectedOrder) => void;
}

export function MenuCardList({
  isLoading,
  message,
  onOrderSelected,
}: MenuCardListProps) {
  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <div className="min-w-0 flex-1">
        <p className="mb-3 mt-1.5 text-[15px] text-foreground">
          이런 메뉴는 어떠세요? {message.cards.length}가지 골라봤어요.
        </p>
        <div className="grid grid-cols-1 items-start gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {message.cards.map((card, index) => (
            <MenuCard
              key={`${card.name}-${index}`}
              card={card}
              isLoading={isLoading}
              onOrderSelected={onOrderSelected}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
