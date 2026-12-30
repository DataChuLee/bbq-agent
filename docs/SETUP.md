# 설정

README의 실행 방법에 더해 필요한 데이터, 환경 변수, 주문 준비 기능, 테스트 방법을 정리합니다.

## 데이터와 인덱스

원본 데이터와 인덱스는 저장소에 없습니다. 아래 파일을 준비한 뒤 빌드합니다. 데이터와 메타데이터 규칙은 [`vectorstore/CLAUDE.md`](../vectorstore/CLAUDE.md)에 있습니다.

| 파일 | 용도 |
| --- | --- |
| `Data/bbq_menu.json` | 메뉴 |
| `Data/BBQ_CS.xlsx` | 상담원용 고객센터 원문 (검색용) |
| `Data/BBQ_CS_customer.csv` | 검수한 고객 안내 문구 (답변용) |

```bash
python -m vectorstore.build_menu_index
python -m vectorstore.build_cs_index
```

## 환경 변수

| 이름 | 기본값 | 설명 |
| --- | --- | --- |
| `OPENAI_API_KEY` | 없음 (필수) | 답변 생성과 임베딩 |
| `BACKEND_URL` | `http://localhost:8000` | 프론트엔드 서버가 부르는 백엔드 주소 |
| `REDIS_CACHE_ENABLED` | `true` | 검색 캐시. Redis를 쓰지 않으면 `false`로 설정. 켜 둔 채 Redis가 없으면 검색은 되지만 약 1초 늦어질 수 있음 |
| `REDIS_HOST`, `REDIS_PORT`, `REDIS_DB` | `localhost`, `6379`, `0` | Redis 연결 |
| `ADMIN_API_TOKEN` | 없음 | 관리 API(`/knowledge/*`)의 `X-Admin-Token` 값. 없으면 항상 403 |
| `BBQ_ORDER_ENABLED` | 꺼짐 | `true`면 서버에서 브라우저를 띄워 주문을 준비. 로컬에서만 사용 |

## 주문 준비 기능

서버와 같은 파이썬 환경에 브라우저를 설치하고 `BBQ_ORDER_ENABLED=true`로 켭니다.

```bash
pip install -r requirements-order.txt
python -m playwright install chromium
```

실제 브라우저로 주문 흐름을 확인하는 테스트는 따로 실행합니다.

```bash
pip install pytest
pytest -m browser tests/test_playwright_order.py
```

## 테스트

저장소 루트에서 실행합니다. 실제 브라우저와 LLM이 필요한 테스트는 기본으로 제외됩니다.

```bash
pip install pytest
pytest tests
```
