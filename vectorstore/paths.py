"""검색 인덱스 저장 위치. 빌드(vectorstore)와 조회(retrieval, api)가 같은 값을 쓴다."""

from pathlib import Path

INDEX_DIR = Path(__file__).resolve().parent
CHROMA_PATH = INDEX_DIR / "chroma_db"
FAISS_PATH = INDEX_DIR / "faiss_index"
BM25_PATH = INDEX_DIR / "bm25_index.pkl"
MENU_COLLECTION_NAME = "bbq_menu"
