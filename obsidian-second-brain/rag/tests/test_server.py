import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch

MOCK_EMBED = [0.1] * 768


@pytest.mark.asyncio
async def test_status():
    from server import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/status")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_docs" in data
    assert "last_indexed" in data
    assert "vault_path" in data


@pytest.mark.asyncio
async def test_query_returns_results():
    from server import app
    with patch("server.ollama_embed", return_value=MOCK_EMBED):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/query", params={"q": "ASR", "top_k": 3})
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert isinstance(data["results"], list)
    assert data["query"] == "ASR"


@pytest.mark.asyncio
async def test_query_missing_param():
    from server import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/query")
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_query_top_k_out_of_range():
    from server import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/query", params={"q": "test", "top_k": 100})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_index_invalid_path():
    from server import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/index", params={"path": "/nonexistent/file.md"})
    assert resp.status_code == 400
