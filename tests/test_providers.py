import asyncio

import httpx
import pytest
from pydantic import ValidationError

from veritas.models import suggestions
from veritas.schema import Request
from veritas.search import Tavily


def transport(monkeypatch, handler):
    client = httpx.AsyncClient
    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        lambda **kw: client(transport=httpx.MockTransport(handler), **kw),
    )


def test_tavily_contract(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "test-only")

    def handler(req):
        assert req.url.host == "api.tavily.com" and b"start_date" in req.content
        return httpx.Response(
            200,
            json={
                "results": [
                    {"url": "file:///tmp/x"},
                    {
                        "url": "https://example.org",
                        "title": "Title",
                        "content": "Partial result",
                    },
                ]
            },
        )

    transport(monkeypatch, handler)
    rows = asyncio.run(
        Tavily().search(
            "some query", Request(question="some query", start_date="2023-01-01")
        )
    )
    assert (
        len(rows) == 1
        and rows[0]["kind"] == "snippet"
        and rows[0]["query"] == "some query"
    )


@pytest.mark.parametrize(
    "result,ok",
    [('{"queries":["specific query"]}', True), ('{"urls":["fabricated"]}', False)],
)
def test_ollama_contract(monkeypatch, result, ok):
    monkeypatch.setenv("OLLAMA_MODEL", "test")

    def handler(req):
        assert req.url.host == "127.0.0.1"
        return httpx.Response(
            200, json={"response": result, "eval_count": 4, "prompt_eval_count": 11}
        )

    transport(monkeypatch, handler)
    if ok:
        assert asyncio.run(suggestions("ollama", "some question")) == (
            ["specific query"],
            15,
        )
    else:
        with pytest.raises(ValidationError):
            asyncio.run(suggestions("ollama", "some question"))
