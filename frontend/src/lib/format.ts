/** 금액 표기: 21000 → "21,000" (원 단위 글자는 붙이지 않는다) */
export const won = (value: number) => new Intl.NumberFormat("ko-KR").format(value);
