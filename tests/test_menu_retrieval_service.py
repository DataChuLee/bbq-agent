from __future__ import annotations

from dataclasses import dataclass

from retrieval.menu_search import MenuSearchService


@dataclass
class FakeDoc:
    page_content: str
    metadata: dict


class FakeVectorStore:
    def __init__(self, responses: list[list[FakeDoc]]) -> None:
        self.responses = list(responses)
        self.calls: list[dict] = []

    def similarity_search(self, query: str, k: int, filter: dict | None = None):
        self.calls.append({"query": query, "k": k, "filter": filter})
        return self.responses.pop(0) if self.responses else []


class FakeRetriever:
    search_kwargs = {"k": 5}

    def __init__(self, vectorstore: FakeVectorStore) -> None:
        self.vectorstore = vectorstore
        self.calls: list[str] = []

    def invoke(self, query: str):
        self.calls.append(query)
        return []


class FakeRedisCache:
    def __init__(self, docs=None) -> None:
        self.docs = docs
        self.get_calls = []
        self.set_calls = []

    def get_documents(self, key):
        self.get_calls.append(key)
        return self.docs

    def set_documents(self, key, docs):
        self.set_calls.append((key, docs))


def make_doc(name: str = "황금올리브치킨™핫크리스피") -> FakeDoc:
    return FakeDoc(
        page_content=f"{name} 설명",
        metadata={
            "name": name,
            "category": "후라이드",
            "price": 24000,
            "spiciness": "매움",
            "primary_texture": "바삭함",
            "product_family": "chicken",
            "product_type": "main_menu",
        },
    )


def test_menu_search_service_uses_rule_filter_before_unfiltered_search() -> None:
    vectorstore = FakeVectorStore([[], [make_doc()]])
    retriever = FakeRetriever(vectorstore)
    service = MenuSearchService(retriever_loader=lambda: retriever)

    results = service.search("매운 바삭한 치킨 추천해줘")

    assert [item["name"] for item in results] == ["황금올리브치킨™핫크리스피"]
    assert vectorstore.calls == [
        {
            "query": "매운 바삭한 치킨 추천해줘",
            "k": 5,
            "filter": {
                "$and": [
                    {"spiciness": {"$eq": "매움"}},
                    {"primary_texture": {"$eq": "바삭함"}},
                    {"product_family": {"$eq": "chicken"}},
                ]
            },
        },
        # 치킨을 직접 말했으므로 제품군이 빠진 완화 후보는 건너뛰고 필터 없는 검색으로 간다.
        {"query": "매운 바삭한 치킨 추천해줘", "k": 5, "filter": None},
    ]
    assert retriever.calls == []


def test_menu_search_service_uses_session_cache_when_available() -> None:
    vectorstore = FakeVectorStore([[make_doc()]])
    retriever = FakeRetriever(vectorstore)
    service = MenuSearchService(retriever_loader=lambda: retriever)
    cached_items = [{"name": "캐시 메뉴"}]

    results = service.search(
        "치킨 추천해줘",
        cache={"치킨 추천해줘": cached_items},
    )

    assert results == cached_items
    assert vectorstore.calls == []


def test_menu_search_service_uses_redis_cache_before_retrieval() -> None:
    vectorstore = FakeVectorStore([[make_doc("검색 메뉴")]])
    retriever = FakeRetriever(vectorstore)
    redis_cache = FakeRedisCache(docs=[make_doc("Redis 메뉴")])
    service = MenuSearchService(
        retriever_loader=lambda: retriever,
        redis_cache=redis_cache,
    )

    results = service.search("치킨 추천해줘")

    assert [item["name"] for item in results] == ["Redis 메뉴"]
    assert redis_cache.get_calls == [{"query": "치킨 추천해줘", "k": 5}]
    assert redis_cache.set_calls == []
    assert vectorstore.calls == []


def test_menu_search_service_stores_retrieved_docs_in_redis_cache() -> None:
    vectorstore = FakeVectorStore([[make_doc("검색 메뉴")]])
    retriever = FakeRetriever(vectorstore)
    redis_cache = FakeRedisCache()
    service = MenuSearchService(
        retriever_loader=lambda: retriever,
        redis_cache=redis_cache,
    )

    results = service.search("치킨 추천해줘")

    assert [item["name"] for item in results] == ["검색 메뉴"]
    assert redis_cache.set_calls


def test_menu_search_service_falls_back_when_criteria_self_query_is_empty() -> None:
    vectorstore = FakeVectorStore([[make_doc("황금올리브치킨™반마리")]])
    retriever = FakeRetriever(vectorstore)
    service = MenuSearchService(retriever_loader=lambda: retriever)

    results = service.search("혼자 먹기 좋은 메뉴", use_cache=False)

    # Self-Query가 빈 결과를 내도 빈 화면 대신 필터 없는 벡터 검색 결과를 보여준다.
    assert retriever.calls
    assert [item["name"] for item in results] == ["황금올리브치킨™반마리"]
    assert vectorstore.calls[0]["filter"] is None
