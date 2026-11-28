import os

# 일부 모듈이 import 시점에 OpenAI 클라이언트를 만든다. 키가 지워진 환경(에이전트 샌드박스)에서도 테스트가 돌게 하고,
# 로컬에서도 load_dotenv가 이 값을 덮지 않아 실제 API를 부르지 않는다 (docs/specs/test-openai-key-default.md)
os.environ.setdefault("OPENAI_API_KEY", "test-placeholder")
