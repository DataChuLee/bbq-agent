# retrieval TODO

## 완료
- [x] `tools/`에 섞여 있던 검색 구현을 `retrieval/`로 분리 (동작 변경 없음). 이전 작업 기록은 `tools/TODO.md`
- [x] `menu_search.py`의 타입 오류를 고치고 mypy 예외 목록에서 제외
- [x] Redis 캐시 값을 pickle 대신 JSON으로 저장해, 조작된 값이 코드로 실행되지 않게 함

## 미완료
- [ ] 캐시 값을 JSON으로 바꾸지 못할 때 경고 로그를 남기고, 그 동작을 테스트로 고정
