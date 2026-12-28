import json
import pickle
import socket
import time

import pytest
from langchain_core.documents import Document

from retrieval.cache import RedisRetrieverCache, build_redis_cache


class FakeRedis:
    def __init__(self) -> None:
        self.values = {}
        self.set_calls = []
        self.deleted = []

    def get(self, key: str):
        return self.values.get(key)

    def set(self, key: str, value: bytes, ex: int):
        self.set_calls.append((key, value, ex))
        self.values[key] = value

    def scan_iter(self, pattern: str):
        prefix = pattern.removesuffix("*")
        return [key for key in self.values if key.startswith(prefix)]

    def delete(self, *keys: str):
        self.deleted.extend(keys)
        for key in keys:
            self.values.pop(key, None)


class FailingRedis(FakeRedis):
    def get(self, key: str):
        raise RuntimeError("redis down")

    def set(self, key: str, value: bytes, ex: int):
        raise RuntimeError("redis down")


def test_redis_retriever_cache_round_trips_documents() -> None:
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    docs = [Document(page_content="content", metadata={"name": "menu"})]

    assert cache.get_documents({"query": "치킨"}) is None

    cache.set_documents({"query": "치킨"}, docs)
    cached_docs = cache.get_documents({"query": "치킨"})

    assert [(doc.page_content, doc.metadata) for doc in cached_docs] == [
        ("content", {"name": "menu"})
    ]
    assert redis_client.set_calls[0][2] == 86400
    assert cache.hit_rate == 0.5


def test_redis_retriever_cache_falls_back_on_redis_errors() -> None:
    cache = RedisRetrieverCache(FailingRedis(), namespace="cs_lcel", ttl=3600)

    assert cache.get_documents("배달") is None
    cache.set_documents("배달", [Document(page_content="content", metadata={})])
    assert cache.hit_rate == 0.0


def test_redis_retriever_cache_flush_uses_scan_iter_namespace() -> None:
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    cache.set_documents("a", [Document(page_content="a", metadata={})])
    cache.set_documents("b", [Document(page_content="b", metadata={})])

    assert cache.flush() == 2
    assert len(redis_client.deleted) == 2


executed: list[str] = []


def _record_execution(message: str) -> None:
    executed.append(message)


class PickleBomb:
    """pickle로 읽는 순간 `_record_execution`이 실행되는 값."""

    def __reduce__(self):
        return (_record_execution, ("실행됨",))


def test_redis_retriever_cache_does_not_execute_pickled_value() -> None:
    executed.clear()
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    redis_client.values[cache._key("치킨")] = pickle.dumps(PickleBomb())

    assert cache.get_documents("치킨") is None
    assert executed == []


def test_redis_retriever_cache_replaces_old_pickle_value() -> None:
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    old_rows = [{"content": "예전", "metadata": {}}]
    redis_client.values[cache._key("치킨")] = pickle.dumps(old_rows)

    assert cache.get_documents("치킨") is None
    assert cache.hit_rate == 0.0

    cache.set_documents("치킨", [Document(page_content="새 값", metadata={})])
    cached_docs = cache.get_documents("치킨")

    assert cached_docs is not None
    assert cached_docs[0].page_content == "새 값"


def test_redis_retriever_cache_stores_json_and_keeps_metadata_types() -> None:
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    metadata = {"name": "황금올리브치킨™", "price": 23000, "options": '[{"a": 1}]'}

    cache.set_documents("치킨", [Document(page_content="설명", metadata=metadata)])
    cached_docs = cache.get_documents("치킨")

    assert json.loads(redis_client.set_calls[0][1]) == [
        {"content": "설명", "metadata": metadata}
    ]
    assert cached_docs is not None
    assert cached_docs[0].metadata == metadata


@pytest.mark.parametrize(
    "value",
    [
        b"not json",
        b"\xff\xfe",
        b"123",
        b'{"content": "a"}',
        b'["a"]',
        b'[{"metadata": 1}]',
    ],
)
def test_redis_retriever_cache_ignores_malformed_value(value: bytes) -> None:
    redis_client = FakeRedis()
    cache = RedisRetrieverCache(redis_client, namespace="menu_lcel", ttl=86400)
    redis_client.values[cache._key("치킨")] = value

    assert cache.get_documents("치킨") is None
    assert cache.hit_rate == 0.0


def test_build_redis_cache_gives_up_quickly_when_redis_is_absent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    timeouts: list[float | None] = []

    def refuse(sock: socket.socket, address: object) -> None:
        timeouts.append(sock.gettimeout())
        raise ConnectionRefusedError

    monkeypatch.setenv("REDIS_CACHE_ENABLED", "true")
    monkeypatch.setenv("REDIS_HOST", "127.0.0.1")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    # 캐시된 클라이언트를 다른 테스트와 나눠 쓰지 않게 lru_cache를 거치지 않는다
    cache = build_redis_cache.__wrapped__("menu_lcel", 60)

    assert cache is not None
    assert cache.get_documents("치킨") is None
    cache.set_documents("치킨", [Document(page_content="설명", metadata={})])

    # 조회와 저장이 재시도 없이 한 번씩만 연결을 시도한다
    assert timeouts == [0.2, 0.2]


def test_build_redis_cache_gives_up_when_redis_does_not_respond(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 연결은 받지만 아무 응답도 하지 않는 서버
    with socket.create_server(("127.0.0.1", 0)) as server:
        monkeypatch.setenv("REDIS_CACHE_ENABLED", "true")
        monkeypatch.setenv("REDIS_HOST", "127.0.0.1")
        monkeypatch.setenv("REDIS_PORT", str(server.getsockname()[1]))
        cache = build_redis_cache.__wrapped__("menu_lcel", 60)
        assert cache is not None

        started = time.monotonic()
        assert cache.get_documents("치킨") is None

    assert time.monotonic() - started < 3
