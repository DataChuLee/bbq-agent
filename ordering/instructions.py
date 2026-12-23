"""browser/ 실행기에 넘기는 주문 지시문을 만든다."""

from __future__ import annotations

from typing import Any

BBQ_URL = "https://www.bbq.co.kr"
MENU_VARIANT_TERMS = ("핫크리스피",)
POPUP_CLOSE_INSTRUCTION = (
    "Close any popup, promotion modal, coupon modal, image banner, or overlay before "
    "continuing. Prefer visible controls labeled '오늘 그만보기', '닫기', 'Close', 'X', or "
    "the top-right close button. If both '오늘 그만보기' and '닫기' are visible, click "
    "'오늘 그만보기' first, then '닫기'."
)


def _normalize_option_text(value: str) -> str:
    return "".join(value.split()).lower()


def _build_option_instruction_details(
    options: list[str],
    option_details: list[dict[str, Any]] | None,
) -> str:
    if option_details:
        lines = []
        for detail in option_details:
            option_name = str(detail.get("option_name") or "").strip()
            if not option_name:
                continue
            group_name = str(detail.get("group_name") or "unknown group")
            required = "required" if detail.get("required") else "optional"
            add_price = detail.get("add_price", 0)
            compact = "".join(option_name.split())
            lines.append(
                "- "
                f"{group_name} -> {option_name} "
                f"({required}, add_price={add_price}, compact={compact}, "
                f"normalized={_normalize_option_text(option_name)})"
            )
        if lines:
            return "\n".join(lines)

    if options:
        return "\n".join(
            f"- unknown group -> {option} "
            f"(compact={''.join(option.split())}, normalized={_normalize_option_text(option)})"
            for option in options
        )

    return "- no extra options"


def _build_exact_menu_warning(menu_name: str) -> str:
    for term in MENU_VARIANT_TERMS:
        if term not in menu_name:
            continue

        shorter_name = menu_name.replace(term, "").strip()
        if shorter_name and shorter_name != menu_name:
            return (
                f"Do not select {shorter_name} when the selected menu is {menu_name}."
            )

    return (
        "Do not select a shorter prefix match, broader family item, or visually similar "
        f"menu when the selected menu is {menu_name}."
    )


def build_order_task(
    menu_name: str, options: list[str], order_type: str, menu_category: str
) -> str:
    option_text = ", ".join(options) if options else "no extra options"
    category_text = menu_category or "unknown"
    return f"""
Open {BBQ_URL} in a visible browser and prepare the login/address step for a BBQ order.

Menu to select after the manual checkpoint: {menu_name}
Menu category tab after the manual checkpoint: {category_text}
Options to select after the manual checkpoint: {option_text}
Order type to use after the manual checkpoint: {order_type}

Process:
1. Go to the BBQ website.
2. {POPUP_CLOSE_INSTRUCTION}
3. Navigate only until login, address search, address selection, or store/location
   selection requires user input.
4. Do not type credentials, do not guess the address, and do not select a random address.
5. Do not search for, select, configure, or add any menu item before the manual checkpoint.
6. Stop once the user needs to manually log in, enter/select address, or confirm location.
7. Return a short Korean message telling the user to complete that step in the open browser.
""".strip()


def build_resume_task(
    menu_name: str,
    options: list[str],
    order_type: str,
    menu_category: str,
    option_details: list[dict[str, Any]] | None = None,
) -> str:
    option_text = ", ".join(options) if options else "no extra options"
    option_detail_text = _build_option_instruction_details(options, option_details)
    category_text = menu_category or "unknown"
    return f"""
Continue the BBQ order from the current browser page after the user manually completed
login/address/location selection.

Selected menu: {menu_name}
Menu category tab: {category_text}
Selected options: {option_text}
Selected option details:
{option_detail_text}
Order type: {order_type}
Exact selected menu name: {menu_name}
Exact menu selection rule: Choose the exact full menu name. {_build_exact_menu_warning(menu_name)}

Critical click policy:
- Use the custom tool named "Click the exact BBQ menu item by full visible name" for selecting the menu item.
- Use the custom tool named "Click an exact BBQ option within its option group" for every requested option.
- Use the custom tool named "Click the exact BBQ order type" for the requested order type.
- Use the custom tool named "Click BBQ add-to-cart only after selected options are visible" with button_label='주문서에 담기' for '주문서에 담기'.
- Use the custom tool named "Click BBQ add-to-cart only after selected options are visible" with button_label='장바구니 담기' for '장바구니 담기'.
- Never call the same add-to-cart button_label more than once for the same order.
- Use the custom tool named "Click BBQ move-to-cart only after add-to-cart" for '장바구니로 이동하기'.
- Do not use the default click action for the menu item, requested options, order type, add-to-cart, move-to-cart, payment, checkout, or final order confirmation.

Process:
1. Continue from the current browser state.
2. {POPUP_CLOSE_INSTRUCTION}
3. Click the top navigation item labeled '메뉴' before looking for category tabs.
   The menu categories are shown after entering the menu section.
4. Click the menu category tab labeled '{category_text}' before looking for the menu.
   BBQ does not provide a menu-name search box, so use the horizontal category tabs
   such as 신메뉴, 세트메뉴, 후라이드, 양념, 반반, 시즈닝, 구이, or 1인분 메뉴.
   If the tab is not visible, scroll the category bar horizontally or use the arrow/dropdown.
5. Find and click the exact selected menu within that category: {menu_name}.
   Use the custom tool named "Click the exact BBQ menu item by full visible name".
   If the exact full menu name is unavailable, stop and report that instead of choosing a similar item.
6. Click exactly these requested options: {option_text}.
   Use the custom tool named "Click an exact BBQ option within its option group" for each option.
   Use these option details to match the correct option group and label:
   {option_detail_text}
   For every selected option, find the option group first, then click the exact option in that group.
   Treat whitespace-only differences as equal, so "Coke 1.25L" and "Coke1.25L" match.
   Use each option's normalized value above to compare labels when the site omits spaces.
   Do not click any option that is not listed above.
7. Before adding to cart, verify every selected option is visibly selected in the option screen
   or appears in the order summary. If any selected option is not selected, do not add to cart.
8. If an option is unavailable or ambiguous, stop on the option selection page and report the issue.
   Do not choose a visually similar, cheaper, more expensive, default, or nearby option.
9. Click the requested order type exactly: {order_type}.
   Use the custom tool named "Click the exact BBQ order type".
10. Click the button labeled '주문서에 담기' if it appears after option selection.
    Use the custom tool named "Click BBQ add-to-cart only after selected options are visible" with button_label='주문서에 담기'.
11. Then click the button labeled '장바구니 담기' if it appears.
    Use the custom tool named "Click BBQ add-to-cart only after selected options are visible" with button_label='장바구니 담기'.
12. Then click the button labeled '장바구니로 이동하기' and wait until the cart page is loaded.
    Use the custom tool named "Click BBQ move-to-cart only after add-to-cart".
13. Stop only after the current page is the cart page.
14. Do not submit payment. Do not click the final payment/checkout confirmation button.
15. Return a short Korean summary and include the current cart page URL exactly. If options are missing,
include the missing option names exactly.
""".strip()
