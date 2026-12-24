# ordering TODO

## 완료
- [x] `api/services/manual_checkpoint.py`를 옮겨 `tools → api` 역방향 의존 제거
- [x] 브라우저 프로세스 실행을 `tools/prepare_bbq_order.py`에서 `runner.py`로 분리
- [x] 브라우저 지시문 생성과 주문 결과 해석을 `instructions.py`, `order_status.py`로 분리
- [x] "문제 없이", "뼈 없는"처럼 무해한 "없" 때문에 정상 주문이 `option_review`로 표시되던 문제 수정
- [x] 서버가 부르는 방식으로는 주문 실행기가 `No module named 'browser'`로 시작하지 못하던 문제 수정
- [x] `BBQ_ORDER_ENGINE=playwright`로 고르는 AI 없는 주문 실행 추가 (시험용, 기본값은 그대로)
- [x] 주문이 끝나면 창을 닫으라는 안내 추가

## 미완료
- [ ] 회원 로그인과 Windows PC에서 Playwright 주문을 확인한 뒤 기본값으로 바꾸고, browser-use 실행기·지시문·문장 해석 제거
- [ ] 브라우저 실행 파일 경로가 Windows 전용인 문제
- [ ] LLM 경로의 요약에 "없"·"모호"가 없는 실패("담지 못했습니다")나 빠진 옵션을 언급하지 않은 요약은 `cart_ready`로 표시됨. 실행기가 성공 여부와 `missing_options`를 구조화해 돌려주도록 개선
- [ ] 정상인데 아직 `option_review`로 나오는 요약 줄이기: "현재 페이지: <URL>", "장바구니에 담겨 있습니다", "1개를 담았습니다", 마크다운 `**`
- [ ] 요청한 `order_type`과 다른 유형으로 담았다는 요약("포장으로 담았습니다")을 걸러내기
