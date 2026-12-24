from dotenv import load_dotenv

# 노드 모듈이 import 시점에 LLM 클라이언트를 만들므로 그보다 먼저 .env를 읽는다
load_dotenv()
