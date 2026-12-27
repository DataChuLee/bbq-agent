"use client";

import Image from "next/image";
import { Ref, useState } from "react";
import { won } from "@/lib/format";
import {
  MenuCard as MenuCardType,
  PriceSummary,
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
  onAddToCart: (
    order: Omit<SelectedOrder, "orderType">,
    priceSummary: PriceSummary,
  ) => void;
  /** 한 줄 메뉴와 자리를 바꾼 뒤 포커스를 받을 제목 */
  headingRef?: Ref<HTMLHeadingElement>;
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
  return normalizeText(value).replace(/\s*\/\s*/g, ", ");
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

/** 전단지 메뉴판의 큰 자리. 받은 메뉴 중 하나만 이렇게 보인다 */
export function MenuCard({ card, isLoading, onAddToCart, headingRef }: MenuCardProps) {
  const [imageHidden, setImageHidden] = useState(false);
  const [detailsExpanded, setDetailsExpanded] = useState(false);
  const [optionsOpen, setOptionsOpen] = useState(false);
  const [selectedOptions, setSelectedOptions] = useState<SelectedOptions>({
    required: {},
    optional: {},
  });
  const showImage = Boolean(card.imageURL) && !imageHidden;
  const optionGroups = parseMenuOptionGroups(getCardOptionValue(card));
  const selectionDetails = getSelectionDetails(optionGroups, selectedOptions);
  const totalPrice = card.price + selectionDetails.addPrice;
  const { summary, notes, facts, allergy } = getCardDetails(card);
  const hasExpandableDetails =
    summary.length > 70 || notes.some((note) => note.length > 45);

  function handleAddToCart() {
    onAddToCart(
      {
        menuName: card.name,
        menuCategory: card.category,
        options: selectionDetails.names,
        optionDetails: selectionDetails.details,
      },
      {
        basePrice: card.price,
        addPrice: selectionDetails.addPrice,
        total: totalPrice,
      },
    );
  }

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
      <article
        data-testid="menu-featured"
        className={`overflow-hidden rounded-2xl border-2 border-foreground bg-white ${
          showImage ? "sm:grid sm:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]" : ""
        }`}
      >
        {showImage ? (
          <div className="relative aspect-[4/3] bg-surface sm:aspect-auto sm:min-h-full">
            <Image
              src={card.imageURL!}
              alt={card.name}
              fill
              sizes="(max-width: 640px) 100vw, 360px"
              className="object-cover"
              onError={() => setImageHidden(true)}
            />
          </div>
        ) : null}

        <div className="flex min-w-0 flex-col p-5">
          <h3
            ref={headingRef}
            tabIndex={-1}
            className={`font-display leading-tight text-foreground ${
              showImage ? "text-[28px]" : "text-4xl sm:text-5xl"
            }`}
          >
            {card.name}
          </h3>
          <p
            data-testid="menu-price"
            className={`mt-1 font-display tabular-nums text-accent ${
              showImage ? "text-2xl" : "text-3xl sm:text-4xl"
            }`}
          >
            {won(totalPrice)}원
          </p>

          {card.recommendationReason ? (
            <p className="mt-3 text-[15px] font-medium leading-6 text-foreground">
              {card.recommendationReason}
            </p>
          ) : null}

          {summary ? (
            <div className="mt-2 space-y-1.5 text-sm leading-6 text-muted">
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
            <dl className="mt-4 border-t border-dashed border-line text-sm">
              {listFacts.map((fact) => {
                const isOptions = fact.label === "옵션" && optionGroups.length > 0;
                const value =
                  fact.label === "영양"
                    ? getFactEntries(fact.value)
                        .map((entry) =>
                          entry.label ? `${entry.label} ${entry.value}` : entry.value,
                        )
                        .join(", ")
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
                          className="h-8 rounded-lg border border-foreground px-2.5 text-[13px] font-bold transition-colors hover:bg-foreground hover:text-white"
                          onClick={() => setOptionsOpen(true)}
                        >
                          {selectionDetails.count > 0
                            ? selectionDetails.addPrice > 0
                              ? `${selectionDetails.count}개 선택, +${won(selectionDetails.addPrice)}원`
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

          <button
            type="button"
            className="mt-5 h-12 w-full rounded-lg bg-accent text-base font-bold text-white transition-colors hover:bg-accent-deep disabled:cursor-not-allowed disabled:opacity-50"
            disabled={isLoading}
            onClick={handleAddToCart}
          >
            {won(totalPrice)}원 장바구니에 담기
          </button>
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

interface MenuRowProps {
  card: MenuCardType;
  onSelect: () => void;
}

/** 전단지 메뉴판의 한 줄. 누르면 큰 자리로 올라간다 */
export function MenuRow({ card, onSelect }: MenuRowProps) {
  return (
    <button
      type="button"
      data-testid="menu-other"
      onClick={onSelect}
      className="group flex w-full items-baseline justify-between gap-4 border-b border-dashed border-line py-3 text-left"
    >
      <span className="min-w-0">
        <span className="block font-display text-lg leading-snug text-foreground group-hover:underline group-hover:underline-offset-4">
          {card.name}
        </span>
        {card.recommendationReason ? (
          <span className="mt-0.5 block truncate text-sm text-muted">
            {card.recommendationReason}
          </span>
        ) : null}
      </span>
      <span
        data-testid="menu-price"
        className="shrink-0 font-display text-lg tabular-nums text-foreground"
      >
        {won(card.price)}원
      </span>
    </button>
  );
}
