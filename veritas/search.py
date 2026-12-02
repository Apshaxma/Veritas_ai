import asyncio
import hashlib
import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Protocol
from urllib.parse import urlsplit, urlunsplit

import httpx

from .schema import Request

ROOT = Path(__file__).resolve().parents[1]
STOP = set(
    [
        "the",
        "was",
        "what",
        "which",
        "were",
        "is",
        "for",
        "how",
        "of",
        "a",
        "an",
        "in",
        "at",
        "under",
        "and",
        "or",
        "to",
        "compare",
        "versus",
        "recorded",
        "as",
        "from",
        "does",
        "with",
        "are",
        "it",
        "on",
        "ms",
        "km",
    ]
)


def terms(s):
    return set(re.findall(r"[a-z0-9]+", s.lower())) - STOP


def normalize(url):
    p = urlsplit(url)
    if (
        p.scheme != "https"
        or not p.hostname
        or p.username is not None
        or p.password is not None
        or p.port not in (None, 443)
        or any(c.isspace() or c in '\\<>"' for c in url)
    ):
        raise ValueError("Expected a public HTTPS URL")
    return urlunsplit(
        ("https", p.netloc.lower().removesuffix(":443"), p.path or "/", p.query, "")
    )


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


@lru_cache(maxsize=1)
def corpus():
    return json.loads((ROOT / "fixtures/corpus.json").read_text())


class SearchProvider(Protocol):
    async def search(self, q: str, r: Request) -> list[dict]: ...


class Recorded:
    def __init__(self, split=None):
        self.rows = [x for x in corpus() if split is None or x["split"] == split]

    async def search(self, q, r):
        scores = [
            (len(terms(q) & terms(x["title"] + " " + x["content"])), x)
            for x in self.rows
        ]
        return [dict(x, query=q) for n, x in sorted(scores, key=lambda t: -t[0]) if n][
            :5
        ]


def configured(r: Request):
    required = []
    if r.search == "tavily":
        required += ["TAVILY_API_KEY"]
    if r.model == "gemini":
        required += ["GOOGLE_API_KEY", "GEMINI_MODEL"]
    if r.model == "ollama":
        required += ["OLLAMA_MODEL"]
    if any(not os.getenv(k, "").strip() for k in required):
        raise ValueError("Missing configuration: " + ", ".join(required))
    if (r.search == "tavily" or r.model == "gemini") and os.getenv(
        "VERITAS_HOSTED"
    ) != "1":
        raise ValueError("Hosted transmission requires VERITAS_HOSTED=1")


class Tavily:
    def __init__(self):
        self.lock = asyncio.Lock()

    async def search(self, q, r):
        payload = dict(query=q, max_results=5, search_depth="basic")
        if r.start_date:
            payload["start_date"] = r.start_date.isoformat()
        async with self.lock:
            async with httpx.AsyncClient(timeout=6, trust_env=False) as client:
                resp = await client.post(
                    "https://api.tavily.com/search",
                    json=payload,
                    headers={"Authorization": "Bearer " + os.environ["TAVILY_API_KEY"]},
                )
                resp.raise_for_status()
            await asyncio.sleep(0.25)
        rows = []
        for item in resp.json()["results"][:5]:
            try:
                url = normalize(item["url"])
            except (KeyError, ValueError):
                continue
            rows.append(
                dict(
                    key=digest(url)[:16],
                    url=url,
                    title=str(item["title"])[:300],
                    content=str(item["content"])[:1200],
                    kind="snippet",
                    publisher=None,
                    origin=url,
                    query=q,
                )
            )
        return rows
