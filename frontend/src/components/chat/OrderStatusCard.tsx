"use client";

import { OrderStatusMessage } from "@/types/chat";
import { won } from "@/lib/format";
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
    return { label: "장바구니에 담지 못했어요", className: "bg-accent text-white" };
  }
  return { label: "장바구니에 담았어요", className: "bg-foreground text-white" };
}

type Row = { key: string; label: string; value: string; warn?: boolean };

/** 주문 상태 = 영수증. 위아래 톱니 가장자리는 globals.css `.receipt` */
export function OrderStatusCard({ message }: OrderStatusCardProps) {
  const { order, priceSummary } = message;
  const status = getStatus(order.status);
  const options =
    (order.selectedOptions?.length ?? 0) > 0
      ? order.selectedOptions!.join(", ")
      : order.expectedOptions.length > 0
        ? order.expectedOptions.join(", ")
        : "추가 옵션 없음";

  const rows: Row[] = [
    { key: "type", label: "주문 방식", value: formatOrderType(order.orderType) },
    { key: "options", label: "옵션", value: options },
  ];
  if ((order.missingOptions?.length ?? 0) > 0) {
    rows.push({
      key: "missing",
      label: "확인할 옵션",
      value: order.missingOptions!.join(", "),
      warn: true,
    });
  }

  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <article data-testid="receipt" className="receipt w-full max-w-sm bg-surface">
        <p className={`px-5 py-2 text-[13px] font-bold ${status.className}`}>
          {status.label}
        </p>
        <div className="px-5 pb-2 pt-4">
          <h3 className="font-display text-2xl leading-tight text-foreground">
            {order.menuName || "선택한 메뉴"}
          </h3>
          {order.message ? (
            <p className="mt-1 text-sm leading-6 text-muted">{order.message}</p>
          ) : null}

          <dl className="mt-4 border-t border-dashed border-foreground/30 text-sm">
            {rows.map((row) => (
              <div
                key={row.key}
                data-testid={row.warn ? "receipt-missing" : undefined}
                className="flex justify-between gap-4 border-b border-dashed border-foreground/30 py-2.5"
              >
                <dt className="shrink-0 text-muted">{row.label}</dt>
                <dd
                  className={`text-right font-bold ${row.warn ? "text-accent" : "text-foreground"}`}
                >
                  {row.value}
                </dd>
              </div>
            ))}
          </dl>

          {/* 담지 못했으면 금액을 보이지 않는다: 합계가 있으면 담긴 것처럼 읽힌다 */}
          {priceSummary && order.status !== "failed" ? (
            <dl className="mt-3 text-sm">
              <div className="flex justify-between gap-4 py-1">
                <dt className="text-muted">메뉴</dt>
                <dd className="tabular-nums text-foreground">{won(priceSummary.basePrice)}원</dd>
              </div>
              {priceSummary.addPrice > 0 ? (
                <div className="flex justify-between gap-4 py-1">
                  <dt className="text-muted">옵션</dt>
                  <dd className="tabular-nums text-foreground">
                    +{won(priceSummary.addPrice)}원
                  </dd>
                </div>
              ) : null}
              <div
                data-testid="receipt-total"
                className="mt-2 flex items-baseline justify-between gap-4 border-t-2 border-foreground pt-2"
              >
                <dt className="font-bold text-foreground">합계</dt>
                <dd className="font-display text-2xl tabular-nums text-foreground">
                  {won(priceSummary.total)}원
                </dd>
              </div>
            </dl>
          ) : null}

          <p className="mt-4 text-sm leading-6 text-foreground">
            {order.nextAction || "BBQ 공식 사이트에서 장바구니를 확인하고 결제해 주세요."}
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
