"use client";

import Image from "next/image";
import { useState } from "react";
import {
  MenuCard as MenuCardType,
  OrderType,
  SelectedOrder,
} from "@/types/chat";
import {
  getSelectionDetails,
  OptionSelectorModal,
  parseMenuOptionGroups,
  SelectedOptions,
} from "./OptionSelectorModal";

interface MenuCardProps {
  card: MenuCardType;
  isLoading: boolean;
  onOrderSelected: (selectedOrder: SelectedOrder) => void;
}

type DetailItem = {
  label: string;
  value: string;
};

const DETAIL_LABELS: Record<string, string> = {
  알레르기: "알레르기",
  맵기: "맵기",
  식감: "식감",
  옵션: "옵션",
  구성: "구성",
  영양: "영양",
  영양정보: "영양",
  칼로리: "칼로리",
};

function normalizeText(value?: string): string {
  return value?.replace(/\s+/g, " ").trim() ?? "";
}

function formatReadable(value: string): string {
  return normalizeText(value).replace(/\s*\/\s*/g, " · ");
}

function getOptionSummary(value: string): string {
  const optionGroups = parseMenuOptionGroups(value);
  if (optionGroups.length === 0) {
    return value.trim().startsWith("[") ? "선택 옵션 있음" : formatReadable(value);
  }

  return `옵션 그룹 ${optionGroups.length}개`;
}

function getDescriptionSegments(description: string): string[] {
  return normalizeText(description)
    .split("|")
    .map((segment) => segment.trim())
    .filter(Boolean);
}

function getOptionValueFromDescription(description: string): string {
  for (const segment of getDescriptionSegments(description)) {
    const optionSegment = segment.match(/^옵션\s*[:：]?\s*(.+)$/);
    if (optionSegment) {
      return optionSegment[1].trim();
    }
  }

  return "";
}

function getCardOptionValue(card: MenuCardType): string {
  return card.options || getOptionValueFromDescription(card.description);
}

function getFactEntries(value: string): Array<{ label: string; value: string }> {
  return value
    .split(/,\s*(?=[^,]+:\s*)/)
    .map((entry) => entry.trim())
    .filter(Boolean)
    .map((entry) => {
      const matched = entry.match(/^([^:：]+)\s*[:：]\s*(.+)$/);
      if (!matched) {
        return { label: "", value: entry };
      }

      return {
        label: normalizeText(matched[1]),
        value: normalizeText(matched[2]),
      };
    });
}

function getCardDetails(card: MenuCardType): {
  summary: string;
  notes: string[];
  facts: DetailItem[];
  allergy: string;
} {
  const factsMap = new Map<string, string>();
  const descriptionSegments = getDescriptionSegments(card.description);
  const contentSegments: string[] = [];
  let allergy = formatReadable(card.allergy ?? "");

  for (const segment of descriptionSegments) {
    if (segment === card.name || segment === card.category) {
      continue;
    }

    const optionSegment = segment.match(/^옵션\s*[:：]?\s*(.+)$/);
    if (optionSegment) {
      factsMap.set("옵션", getOptionSummary(optionSegment[1]));
      continue;
    }

    const matchedDetail = segment.match(/^([^:：]+)\s*[:：]\s*(.+)$/);
    if (matchedDetail) {
      const rawLabel = normalizeText(matchedDetail[1]);
      const label = DETAIL_LABELS[rawLabel] ?? rawLabel;
      const value =
        label === "옵션"
          ? getOptionSummary(matchedDetail[2])
          : formatReadable(matchedDetail[2]);

      if (label === "알레르기") {
        if (!allergy) {
          allergy = value;
        }
        continue;
      }

      if (!factsMap.has(label)) {
        factsMap.set(label, value);
      }
      continue;
    }

    contentSegments.push(formatReadable(segment));
  }

  const optionValue = getCardOptionValue(card);
  if (optionValue && !factsMap.has("옵션")) {
    factsMap.set("옵션", getOptionSummary(optionValue));
  }

  if (card.nutrition && !factsMap.has("영양")) {
    factsMap.set("영양", formatReadable(card.nutrition));
  }

  const [summary = "", ...notes] = contentSegments;
  const facts: DetailItem[] = [
    { label: "카테고리", value: formatReadable(card.category) },
    ...Array.from(factsMap.entries(), ([label, value]) => ({ label, value })),
  ].filter((item) => item.value);

  return { summary, notes, facts, allergy };
}

export function MenuCard({ card, isLoading, onOrderSelected }: MenuCardProps) {
  const [imageHidden, setImageHidden] = useState(false);
  const [detailsExpanded, setDetailsExpanded] = useState(false);
  const [optionsOpen, setOptionsOpen] = useState(false);
  const [orderType, setOrderType] = useState<OrderType>("delivery");
  const [selectedOptions, setSelectedOptions] = useState<SelectedOptions>({
    required: {},
    optional: {},
  });
  const hasImage = Boolean(card.imageURL);
  const showImage = hasImage && !imageHidden;
  const optionGroups = parseMenuOptionGroups(getCardOptionValue(card));
  const selectionDetails = getSelectionDetails(optionGroups, selectedOptions);
  const totalPrice = card.price + selectionDetails.addPrice;
  const formattedPrice = new Intl.NumberFormat("ko-KR").format(totalPrice);
  const { summary, notes, facts, allergy } = getCardDetails(card);
  const hasExpandableDetails =
    summary.length > 70 || notes.some((note) => note.length > 45);

  function handleOrderSelected() {
    onOrderSelected({
      menuName: card.name,
      menuCategory: card.category,
      options: selectionDetails.names,
      optionDetails: selectionDetails.details,
      orderType,
    });
  }

  const won = (value: number) => new Intl.NumberFormat("ko-KR").format(value);
  const listFacts = facts.filter((fact) => fact.label !== "카테고리");
  const clamp = (lines: number) =>
    detailsExpanded
      ? undefined
      : ({
          display: "-webkit-box",
          WebkitBoxOrient: "vertical",
          WebkitLineClamp: lines,
          overflow: "hidden",
        } as const);

  return (
    <>
    <article className="flex flex-col overflow-hidden rounded-2xl border border-line bg-white">
      {hasImage ? (
        <div className="relative aspect-[4/3] overflow-hidden bg-surface">
          {showImage ? (
            <Image
              src={card.imageURL!}
              alt={card.name}
              fill
              sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
              className="object-cover"
              onError={() => setImageHidden(true)}
            />
          ) : (
            <div className="absolute inset-0 flex items-center justify-center">
              <Image
                src="/bbq-mascot.png"
                alt=""
                width={88}
                height={88}
                className="rounded-2xl bg-accent opacity-90"
              />
            </div>
          )}
        </div>
      ) : null}

      <div className="flex flex-1 flex-col p-4">
        {card.category ? (
          <p className="text-[13px] text-muted">{formatReadable(card.category)}</p>
        ) : null}
        <div className="mt-0.5 flex items-start justify-between gap-3">
          <h3 className="text-[17px] font-bold leading-snug text-foreground">{card.name}</h3>
          <p className="shrink-0 whitespace-nowrap pt-0.5 text-lg font-bold tabular-nums text-foreground">
            {formattedPrice}원
          </p>
        </div>

        {card.recommendationReason ? (
          <p className="mt-3 text-sm leading-6 text-foreground">
            <span className="mr-1.5 rounded bg-accent-yellow px-1.5 py-0.5 text-[13px] font-bold">
              추천
            </span>
            {card.recommendationReason}
          </p>
        ) : null}

        {summary ? (
          <div className="mt-3 space-y-1.5 text-sm leading-6 text-muted">
            <p style={clamp(3)}>{summary}</p>
            {notes.map((note, index) => (
              <p key={`${card.name}-note-${index}`} style={clamp(2)}>
                {note}
              </p>
            ))}
            {hasExpandableDetails ? (
              <button
                type="button"
                className="text-[13px] font-bold text-foreground underline underline-offset-4"
                onClick={() => setDetailsExpanded((current) => !current)}
                aria-expanded={detailsExpanded}
              >
                {detailsExpanded ? "접기" : "더보기"}
              </button>
            ) : null}
          </div>
        ) : null}

        {listFacts.length > 0 || allergy ? (
          <dl className="mt-3 border-t border-dashed border-line text-sm">
            {listFacts.map((fact) => {
              const isOptions = fact.label === "옵션" && optionGroups.length > 0;
              const value =
                fact.label === "영양"
                  ? getFactEntries(fact.value)
                      .map((entry) => (entry.label ? `${entry.label} ${entry.value}` : entry.value))
                      .join(" · ")
                  : fact.value;

              return (
                <div
                  key={`${card.name}-${fact.label}`}
                  className="flex items-center justify-between gap-4 border-b border-dashed border-line py-2"
                >
                  <dt className="shrink-0 text-muted">{fact.label}</dt>
                  <dd className="text-right font-medium text-foreground">
                    {isOptions ? (
                      <button
                        type="button"
                        className="h-8 rounded-md border border-foreground px-2.5 text-[13px] font-bold transition-colors hover:bg-foreground hover:text-white"
                        onClick={() => setOptionsOpen(true)}
                      >
                        {selectionDetails.count > 0
                          ? selectionDetails.addPrice > 0
                            ? `${selectionDetails.count}개 선택 · +${won(selectionDetails.addPrice)}원`
                            : `${selectionDetails.count}개 선택`
                          : "옵션 고르기"}
                      </button>
                    ) : (
                      value
                    )}
                  </dd>
                </div>
              );
            })}
            {allergy ? (
              <div className="flex justify-between gap-4 border-b border-dashed border-line py-2">
                <dt className="shrink-0 text-muted">알레르기</dt>
                <dd className="text-right font-medium text-foreground">{allergy}</dd>
              </div>
            ) : null}
          </dl>
        ) : null}

        <div className="mt-4 space-y-2">
          <div className="grid grid-cols-2 rounded-lg bg-surface p-1" role="group" aria-label="주문 방식">
            {[
              ["delivery", "배달"],
              ["pickup", "포장"],
            ].map(([value, label]) => (
              <button
                key={value}
                type="button"
                aria-pressed={orderType === value}
                className={[
                  "h-9 rounded-md text-sm font-bold transition-colors",
                  orderType === value ? "bg-white text-foreground shadow-sm" : "text-muted",
                ].join(" ")}
                onClick={() => setOrderType(value as OrderType)}
              >
                {label}
              </button>
            ))}
          </div>
          <button
            type="button"
            className="h-11 w-full rounded-lg bg-accent text-[15px] font-bold text-white transition-colors hover:bg-accent-deep disabled:cursor-not-allowed disabled:opacity-50"
            disabled={isLoading}
            onClick={handleOrderSelected}
          >
            {formattedPrice}원 주문 준비
          </button>
        </div>
      </div>
    </article>
    {optionsOpen ? (
      <OptionSelectorModal
        basePrice={card.price}
        groups={optionGroups}
        menuName={card.name}
        onClose={() => setOptionsOpen(false)}
        onSelectionChange={setSelectedOptions}
        selection={selectedOptions}
      />
    ) : null}
    </>
  );
}
