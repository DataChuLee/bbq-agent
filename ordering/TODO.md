# ordering TODO

## 완료
- [x] `api/services/manual_checkpoint.py`를 옮겨 `tools → api` 역방향 의존 제거
- [x] 브라우저 프로세스 실행을 `tools/prepare_bbq_order.py`에서 `runner.py`로 분리
- [x] 브라우저 지시문 생성과 주문 결과 해석을 `instructions.py`, `order_status.py`로 분리
- [x] "문제 없이", "뼈 없는"처럼 무해한 "없" 때문에 정상 주문이 `option_review`로 표시되던 문제 수정
- [x] 서버가 부르는 방식으로는 주문 실행기가 `No module named 'browser'`로 시작하지 못하던 문제 수정
- [x] `BBQ_ORDER_ENGINE=playwright`로 고르는 AI 없는 주문 실행 추가 (시험용, 기본값은 그대로)
- [x] 주문이 끝나면 창을 닫으라는 안내 추가
- [x] browser-use(AI) 실행 방식을 지우고 Playwright만 사용. 지시문 생성(`instructions.py`)과 AI 요약 문장 해석도 제거

## 미완료
- [ ] 회원으로 로그인한 상태에서 주문 확인 (자세한 내용은 `browser/TODO.md`)
