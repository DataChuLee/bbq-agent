# ordering TODO

## 완료
- [x] `api/services/manual_checkpoint.py`를 옮겨 `tools → api` 역방향 의존 제거
- [x] 브라우저 프로세스 실행을 `tools/prepare_bbq_order.py`에서 `runner.py`로 분리
- [x] 브라우저 지시문 생성과 주문 결과 해석을 `instructions.py`, `order_status.py`로 분리

## 미완료
- [ ] 브라우저 실행 파일 경로가 Windows 전용인 문제
