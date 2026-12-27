import asyncio
from typing import Any
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import HumanMessage

from api.dependencies import _knowledge_svc
from main import app


class FakeKnowledgeService:
    def get_status(self) -> dict:
        return {"vector_index_status": "ready"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("ADMIN_API_TOKEN", raising=False)
    app.dependency_overrides[_knowledge_svc] = lambda: FakeKnowledgeService()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_order_node_without_flag_does_not_run_browser(monkeypatch) -> None:
    from graph.nodes.order import order_browser_agent_node

    monkeypatch.delenv("BBQ_ORDER_ENABLED", raising=False)
    state: Any = {
        "messages": [HumanMessage(content="황금올리브 담아줘")],
        "selected_order": {
            "menu_name": "황금올리브",
            "options": [],
            "order_type": "delivery",
        },
        "menu_results": {},
        "cs_results": {},
    }

    with patch("graph.nodes.order.prepare_bbq_order.func") as mock_prepare:
        result = asyncio.run(order_browser_agent_node(state))

    mock_prepare.assert_not_called()
    assert result["response"]["type"] == "text"
    assert result["response"]["message"]
    assert result["selected_order"] is None


def test_knowledge_without_configured_token_is_forbidden(client) -> None:
    response = client.get("/knowledge/status", headers={"X-Admin-Token": ""})

    assert response.status_code == 403


@pytest.mark.parametrize("headers", [{}, {"X-Admin-Token": "wrong"}])
def test_knowledge_with_missing_or_wrong_token_is_forbidden(
    client, monkeypatch, headers
) -> None:
    monkeypatch.setenv("ADMIN_API_TOKEN", "admin-secret")

    response = client.get("/knowledge/status", headers=headers)

    assert response.status_code == 403


def test_rebuild_without_token_is_forbidden(client, monkeypatch) -> None:
    monkeypatch.setenv("ADMIN_API_TOKEN", "admin-secret")

    response = client.post("/knowledge/indexes/rebuild")

    assert response.status_code == 403


def test_knowledge_with_whitespace_only_configured_token_is_forbidden(
    client, monkeypatch
) -> None:
    monkeypatch.setenv("ADMIN_API_TOKEN", "  ")

    response = client.get("/knowledge/status", headers={"X-Admin-Token": "  "})

    assert response.status_code == 403


def test_knowledge_with_matching_token_is_allowed(client, monkeypatch) -> None:
    monkeypatch.setenv("ADMIN_API_TOKEN", "admin-secret")

    response = client.get(
        "/knowledge/status", headers={"X-Admin-Token": "admin-secret"}
    )

    assert response.status_code == 200
    assert response.json() == {"data": {"vector_index_status": "ready"}}


def test_public_routes_need_no_admin_token(client) -> None:
    assert client.get("/health").status_code == 200
    assert client.post("/sessions").status_code == 201


def test_responses_do_not_send_cors_allow_origin(client) -> None:
    response = client.get("/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in response.headers
