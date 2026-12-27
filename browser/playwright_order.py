"""BBQ 사이트에서 정해진 순서대로 메뉴를 장바구니에 담는다. AI는 쓰지 않는다."""

from __future__ import annotations

import contextlib
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from playwright.sync_api import Dialog, Locator, Page

BBQ_URL = "https://bbq.co.kr/"
ORDER_TYPE_LABELS = {"delivery": "배달", "pickup": "포장"}
# 사이트가 주소에 남기는 주문 방식. 로그인하는 동안 바뀌었는지 확인하는 데 쓴다
MEAL_TYPES = {"delivery": "delivery", "pickup": "takeout"}
POPUP_CLOSE_LABEL = "닫기"
# 사이트는 메뉴를 주문서에 먼저 담고, 그 주문서를 장바구니에 담는다. 옆에 "결제하기"가 있어 글자가 정확히 같을 때만 누른다
TO_ORDER_SHEET_LABEL = "주문서에 담기"
TO_CART_LABEL = "장바구니 담기"
OPEN_CART_LABEL = "장바구니로 이동하기"
# 주소 화면은 돌아갈 주소를 ?redirect_to=...%3FmealType%3D... 로 담는다. 아직 고른 것이 아니라 맞지 않아야 한다
MEAL_TYPE = re.compile(r"[?&]mealType=(\w+)")
OPTION_ROW = ".option-item-wrapper"
ORDER_SHEET = "[data-global-ref='sidebar-order-form-card']"
# 빈칸을 뺀 주문서의 줄. "수량1개•옵션2개", "콜라1.25l+2,500원"
QUANTITY = re.compile(r"수량(\d+)개")
SHEET_OPTION = re.compile(r"(.+)[+-][\d,]+원$")
OLD_SHEET_ERROR = (
    "BBQ 주문서에 다른 메뉴가 남아 있어요. "
    "열려 있는 브라우저에서 비운 뒤 다시 주문해 주세요."
)
# "주문서에 담기"를 누른 뒤에 멈추면 이번 메뉴가 주문서에 남아 다음 주문을 막는다
EMPTY_SHEET_GUIDE = "열려 있는 브라우저에서 주문서를 비운 뒤 다시 주문해 주세요."
UNKNOWN_GROUP = "unknown group"
# 선택된 옵션은 체크 표시 배경이 빨간색이다. 입력 요소가 없어 색으로만 알 수 있다
IS_SELECTED_JS = """(row) => {
  const mark = row.querySelector("label");
  const color = mark && getComputedStyle(mark).backgroundColor.match(/\\d+/g);
  return Boolean(color) && color[0] - color[1] > 60;
}"""
# 옵션 줄에서 바깥으로 올라가다 처음 만나는 줄 밖의 글자들. 그 옵션이 속한 묶음의 제목이 들어 있다
# 제목에서 줄을 찾으면, 줄이 없는 묶음일 때 다른 묶음의 줄까지 넘어간다
GROUP_TEXTS_JS = """(row) => {
  for (let box = row.parentElement; box; box = box.parentElement) {
    const walker = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    const texts = [];
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const inRow = node.parentElement.closest(".option-item-wrapper");
      if (!inRow && node.data.trim()) texts.push(node.data);
    }
    if (texts.length) return texts;
  }
  return [];
}"""
CART_WAIT_STEP_MS = 500
OPTION_SETTLE_MS = 300


class OrderStepError(Exception):
    """주문을 이어갈 수 없는 상황. 메시지는 채팅 화면에 그대로 보인다."""


def _compact(value: str) -> str:
    """앱 데이터와 사이트는 띄어쓰기와 상표 기호(™)가 다르므로 빼고 비교한다."""
    return re.sub(r"[\s™®]", "", value).lower()


def _exact_text(value: str) -> re.Pattern[str]:
    """전체가 같은 글자만 찾는다. "황금올리브치킨"이 "황금올리브치킨 콤보"를 고르면 안 된다."""
    letters = r"[\s™®]*".join(re.escape(letter) for letter in _compact(value))
    return re.compile(rf"^\s*{letters}[\s™®]*$", re.IGNORECASE)


@dataclass(frozen=True)
class OrderRequest:
    menu_name: str
    menu_category: str
    order_type: str
    # (묶음 이름, 옵션 이름). 묶음을 모르면 빈 문자열이다
    options: list[tuple[str, str]] = field(default_factory=list)

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> OrderRequest:
        details = [
            (str(d.get("group_name") or "").strip(), str(d.get("option_name") or ""))
            for d in payload.get("option_details") or []
        ]
        options = []
        for option in filter(
            None, (str(o).strip() for o in payload.get("options") or [])
        ):
            same = [d for d in details if _compact(d[1]) == _compact(option)]
            if same:
                details.remove(same[0])
            group = same[0][0] if same else ""
            options.append(("" if group == UNKNOWN_GROUP else group, option))
        return cls(
            menu_name=str(payload.get("menu_name") or "").strip(),
            menu_category=str(payload.get("menu_category") or "").strip(),
            order_type=str(payload.get("order_type") or "").strip(),
            options=options,
        )


class PlaywrightOrder:
    """로그인 전(`open_site`)과 로그인 후(`add_to_cart`) 두 단계로 나눠 실행한다."""

    def __init__(
        self,
        request: OrderRequest,
        *,
        url: str = BBQ_URL,
        timeout_ms: int = 10_000,
        short_wait_ms: int = 2_000,
    ) -> None:
        self._request = request
        self._url = url
        self._timeout_ms = timeout_ms
        self._short_wait_ms = short_wait_ms
        self._alerts: list[str] = []

    def open_site(self, page: Page) -> None:
        page.goto(self._url, wait_until="domcontentloaded")
        self._close_popup(page)
        self._choose_order_type(page)

    def add_to_cart(self, page: Page) -> dict[str, Any]:
        page.on("dialog", self._answer_dialog)
        self._resume_order_type(page)
        self._open_menu(page)
        to_sheet = self._find(page, TO_ORDER_SHEET_LABEL)
        self._check_order_type(page)
        missing = self._select_options(page)
        if missing:
            return self._result(page, cart_verified=False, missing_options=missing)

        selected = self._selected_options(page)
        # 사이트는 담지 않은 주문서를 다음 방문까지 남겨 둔다
        if page.get_by_text(_exact_text(TO_CART_LABEL)).filter(visible=True).count():
            raise OrderStepError(OLD_SHEET_ERROR)
        self._alerts.clear()
        self._press(to_sheet, "필수 옵션을 모두 골랐는지 확인해 주세요.")
        to_cart = self._find(page, TO_CART_LABEL, stop_on_alert=True)
        self._check_order_sheet(page, selected)
        open_cart = page.get_by_text(_exact_text(OPEN_CART_LABEL)).filter(visible=True)
        # 담기 전부터 있던 글자는 담겼다는 근거가 되지 못한다
        already_shown = open_cart.count() > 0
        self._alerts.clear()
        self._press(to_cart, "장바구니 담기 버튼을 누르지 못했어요.")
        added = not already_shown and self._was_added(page, open_cart.first)
        result = self._result(page, cart_verified=added, missing_options=[])
        return {**result, "extra_options": self._extra_options(selected)}

    def _choose_order_type(self, page: Page) -> None:
        label = ORDER_TYPE_LABELS.get(self._request.order_type)
        if label is None:
            raise OrderStepError("배달과 포장 중 하나를 선택해 주세요.")
        self._click(page, label)

    def _resume_order_type(self, page: Page) -> None:
        """주소 등록이나 로그인 뒤 주문 방식이 빠진 화면에 머무를 때가 있다. 그때만 다시 고른다."""
        if MEAL_TYPE.search(page.url):
            # 사용자가 다른 방식으로 바꿨을 수 있으므로 덮어쓰지 않고 나중에 확인한다
            self._close_popup(page)
            return
        self.open_site(page)
        with contextlib.suppress(_timeout_error()):
            page.wait_for_url(MEAL_TYPE, timeout=self._timeout_ms)
        self._check_order_type(page)

    def _check_order_type(self, page: Page) -> None:
        chosen = MEAL_TYPE.search(page.url)
        if not chosen or chosen[1] != MEAL_TYPES[self._request.order_type]:
            label = ORDER_TYPE_LABELS[self._request.order_type]
            raise OrderStepError(
                f"BBQ 사이트에서 {label} 주문이 시작되지 않았어요. "
                "주소나 매장을 선택했는지 확인하고 다시 주문해 주세요."
            )

    def _check_order_sheet(self, page: Page, selected: list[str]) -> None:
        """장바구니 담기는 주문서 전체를 담는다. 이번 메뉴 하나와 화면에서 켜진 옵션만 있을 때 진행한다."""
        lines = [_compact(line) for line in self._settled_sheet(page).splitlines()]
        quantities = [found[1] for x in lines if (found := QUANTITY.match(x))]
        if not quantities:
            raise OrderStepError(
                f"주문서 내용을 확인하지 못해 담지 않았어요. {EMPTY_SHEET_GUIDE}"
            )
        if quantities != ["1"]:
            raise OrderStepError(OLD_SHEET_ERROR)
        if _compact(self._request.menu_name) not in lines:
            raise OrderStepError(
                f"주문서에 요청한 메뉴가 보이지 않아 담지 않았어요. {EMPTY_SHEET_GUIDE}"
            )
        options = [found[1] for x in lines if (found := SHEET_OPTION.match(x))]
        if Counter(options) != Counter(map(_compact, selected)):
            raise OrderStepError(
                f"주문서의 옵션이 고른 것과 달라 담지 않았어요. {EMPTY_SHEET_GUIDE}"
            )

    def _settled_sheet(self, page: Page) -> str:
        """늦게 채워지는 항목을 놓치지 않도록, 글자가 더 바뀌지 않을 때의 주문서를 읽는다."""
        sheet = page.locator(ORDER_SHEET).filter(visible=True)
        text = "\n".join(sheet.all_inner_texts())
        unchanged = 0
        for _ in range(max(2, self._timeout_ms // OPTION_SETTLE_MS)):
            page.wait_for_timeout(OPTION_SETTLE_MS)
            latest = "\n".join(sheet.all_inner_texts())
            unchanged = unchanged + 1 if latest == text else 0
            text = latest
            if unchanged == 2:
                return text
        raise OrderStepError(
            f"주문서 내용이 계속 바뀌어 담지 않았어요. {EMPTY_SHEET_GUIDE}"
        )

    def _open_menu(self, page: Page) -> None:
        """앱의 분류(예: 후라이드)와 사이트의 분류(예: 치킨)가 달라, 메뉴가 나올 때까지 분류를 차례로 연다."""
        self._click(page, "메뉴")
        # 상단의 "메뉴" 링크도 분류 주소를 쓴다. 빼지 않으면 분류 탭이 뜨기 전에 다 떴다고 착각한다
        tabs = (
            page.locator("a[href*='/categories/']")
            .filter(visible=True)
            .filter(has_not_text=_exact_text("메뉴"))
        )
        if not self._appears(tabs.first):
            raise OrderStepError(self._reason("BBQ 메뉴 화면을 열지 못했어요."))
        names = list(dict.fromkeys(tab.inner_text().strip() for tab in tabs.all()))
        names.sort(key=lambda name: name != self._request.menu_category)

        name_pattern = _exact_text(self._request.menu_name)
        product = (
            page.locator("a[href*='/products/']")
            .filter(has=page.get_by_text(name_pattern))
            .filter(visible=True)
            .first
        )
        for name in names:
            if not name:
                continue
            tab = tabs.filter(has_text=_exact_text(name)).first
            self._press(tab, f"BBQ 메뉴 분류 '{name}'을 열지 못했어요.")
            if self._appears(product, self._short_wait_ms):
                self._press(product, "메뉴 화면을 열지 못했어요.")
                return
        raise OrderStepError(
            f"BBQ 사이트에서 '{self._request.menu_name}' 메뉴를 찾지 못했어요."
        )

    def _select_options(self, page: Page) -> list[str]:
        rows = []
        for group, option in self._request.options:
            row = self._option_row(page, group, option)
            # 이미 선택된 옵션을 누르면 해제된다
            if row and not row.evaluate(IS_SELECTED_JS):
                self._press(row, f"'{option}' 옵션을 선택하지 못했어요.")
                page.wait_for_timeout(OPTION_SETTLE_MS)
            rows.append((option, row))
        # 뒤에 고른 옵션 때문에 앞의 선택이 풀릴 수 있어 마지막에 한꺼번에 확인한다
        return [
            option
            for option, row in rows
            if row is None or not row.evaluate(IS_SELECTED_JS)
        ]

    def _option_row(self, page: Page, group: str, option: str) -> Locator | None:
        rows = (
            page.locator(OPTION_ROW)
            .filter(has=page.get_by_text(_exact_text(option)))
            .filter(visible=True)
            .all()
        )
        if group:
            rows = [
                row
                for row in rows
                if _compact(group) in map(_compact, row.evaluate(GROUP_TEXTS_JS))
            ]
        # 같은 이름이 여러 개면 무엇을 원하는지 알 수 없으므로 고르지 않는다
        return rows[0] if len(rows) == 1 else None

    def _selected_options(self, page: Page) -> list[str]:
        """화면에서 켜진 옵션 이름. 사이트가 미리 켜 둔 필수 옵션의 기본값도 들어 있다."""
        return [
            # 이름을 읽지 못해도 기다리지 않는다. 주문서와 달라져 담기 전에 멈춘다
            next(iter(row.locator("span").all_inner_texts()), "").strip()
            for row in page.locator(OPTION_ROW).filter(visible=True).all()
            if row.evaluate(IS_SELECTED_JS)
        ]

    def _extra_options(self, selected: list[str]) -> list[str]:
        """요청하지 않았는데 켜진 옵션. 필수 옵션의 기본값일 수 있어 끄지 않고 알리기만 한다."""
        requested = [_compact(option) for _, option in self._request.options]
        extra = []
        for name in selected:
            if _compact(name) in requested:
                requested.remove(_compact(name))
            else:
                extra.append(name)
        return extra

    def _was_added(self, page: Page, open_cart: Locator) -> bool:
        """이동 버튼은 서버가 담기를 받아들였을 때만 뜨는 창에 있다. 이 창만 성공의 근거로 삼는다."""
        for _ in range(max(1, self._timeout_ms // CART_WAIT_STEP_MS)):
            if self._appears(open_cart, CART_WAIT_STEP_MS):
                # 이미 담긴 뒤라 화면 이동만 실패한 것을 오류로 알리면 두 번 주문하게 된다
                with contextlib.suppress(OrderStepError):
                    self._press(open_cart, "장바구니 화면을 열지 못했어요.")
                    page.wait_for_timeout(OPTION_SETTLE_MS)
                return True
            if self._alerts:
                break
        return False

    def _close_popup(self, page: Page) -> None:
        button = page.get_by_text(_exact_text(POPUP_CLOSE_LABEL)).filter(visible=True)
        if self._appears(button.first, self._short_wait_ms):
            self._press(button.first, "BBQ 사이트의 안내 창을 닫지 못했어요.")

    def _find(self, page: Page, text: str, *, stop_on_alert: bool = False) -> Locator:
        target = page.get_by_text(_exact_text(text)).filter(visible=True).first
        found = self._appears(target)
        if not found or (stop_on_alert and self._alerts):
            error = f"BBQ 사이트에서 '{text}' 버튼을 찾지 못했어요."
            raise OrderStepError(self._reason(error))
        return target

    def _click(self, page: Page, text: str) -> None:
        self._press(self._find(page, text), f"'{text}' 버튼을 누르지 못했어요.")

    def _press(self, target: Locator, error: str) -> None:
        try:
            target.click(timeout=self._timeout_ms)
        except _timeout_error() as exc:
            raise OrderStepError(self._reason(error)) from exc

    def _appears(self, target: Locator, timeout_ms: int | None = None) -> bool:
        try:
            target.wait_for(state="visible", timeout=timeout_ms or self._timeout_ms)
        except _timeout_error():
            return False
        return True

    def _answer_dialog(self, dialog: Dialog) -> None:
        self._alerts.append(dialog.message)
        # 확인·취소를 묻는 창은 장바구니 비우기 같은 질문일 수 있어 대신 동의하지 않는다
        if dialog.type == "alert":
            dialog.accept()
        else:
            dialog.dismiss()

    def _reason(self, error: str) -> str:
        if not self._alerts:
            return error
        return f"{error} BBQ 사이트 안내: {self._alerts[-1]}".strip()

    def _result(
        self, page: Page, *, cart_verified: bool, missing_options: list[str]
    ) -> dict[str, Any]:
        return {
            "ok": True,
            "cart_verified": cart_verified,
            "missing_options": missing_options,
            "site_notice": self._alerts[-1] if self._alerts else "",
            "current_url": page.url,
        }


def _timeout_error() -> type[Exception]:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    return PlaywrightTimeoutError
