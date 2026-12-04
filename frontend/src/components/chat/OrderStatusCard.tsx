"use client";

import { OrderStatusMessage } from "@/types/chat";
import { AssistantAvatar } from "./AssistantAvatar";

interface OrderStatusCardProps {
  message: OrderStatusMessage;
}

function formatOrderType(orderType: string): string {
  if (orderType === "pickup") return "포장";
  if (orderType === "delivery") return "배달";
  return "미정";
}

function getStatus(status: string): { label: string; className: string } {
  if (status === "option_review") {
    return { label: "옵션 확인 필요", className: "bg-accent-yellow text-foreground" };
  }
  if (status === "failed") {
    return { label: "주문 준비 실패", className: "bg-accent text-white" };
  }
  return { label: "장바구니에 담았어요", className: "bg-foreground text-white" };
}

export function OrderStatusCard({ message }: OrderStatusCardProps) {
  const { order } = message;
  const status = getStatus(order.status);
  const options =
    (order.selectedOptions?.length ?? 0) > 0
      ? order.selectedOptions!.join(", ")
      : order.expectedOptions.length > 0
        ? order.expectedOptions.join(", ")
        : "추가 옵션 없음";

  const rows: Array<[string, string, boolean]> = [
    ["주문 방식", formatOrderType(order.orderType), false],
    ["옵션", options, false],
  ];
  if ((order.missingOptions?.length ?? 0) > 0) {
    rows.push(["확인할 옵션", order.missingOptions!.join(", "), true]);
  }

  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <article className="w-full max-w-md overflow-hidden rounded-2xl rounded-tl-md border border-line bg-white">
        <p className={`px-4 py-2 text-[13px] font-bold ${status.className}`}>{status.label}</p>
        <div className="px-4 pb-4 pt-3">
          <h3 className="text-lg font-bold leading-snug text-foreground">
            {order.menuName || "선택한 메뉴"}
          </h3>
          <p className="mt-1 text-sm leading-6 text-muted">{order.message}</p>

          <dl className="mt-3 border-t border-dashed border-line text-sm">
            {rows.map(([label, value, warn]) => (
              <div
                key={label}
                className="flex justify-between gap-4 border-b border-dashed border-line py-2.5"
              >
                <dt className="shrink-0 text-muted">{label}</dt>
                <dd className={`text-right font-bold ${warn ? "text-accent" : "text-foreground"}`}>
                  {value}
                </dd>
              </div>
            ))}
          </dl>

          <p className="mt-3 text-sm leading-6 text-foreground">
            {order.nextAction || "BBQ 공식 사이트에서 장바구니와 결제를 확인해 주세요."}
          </p>
          {order.currentUrl ? (
            <a
              className="mt-2 inline-block text-sm font-bold text-accent underline underline-offset-4"
              href={order.currentUrl}
              target="_blank"
              rel="noreferrer"
            >
              BBQ 페이지 열기
            </a>
          ) : null}
        </div>
      </article>
    </div>
  );
}
