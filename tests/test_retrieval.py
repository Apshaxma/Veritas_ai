import asyncio

import pytest

from veritas import retrieval as r
from veritas.search import normalize


@pytest.mark.parametrize(
    "url",
    [
        "http://example.org",
        "file:///file",
        "https://name@example.org",
        "https://host:22",
        "https://a b.org",
        "https://x.org/\\host",
    ],
)
def test_url(url):
    with pytest.raises(ValueError):
        normalize(url)


@pytest.mark.parametrize(
    "ip",
    [
        "127.0.0.1",
        "10.2.3.4",
        "169.254.169.254",
        "::1",
        "224.0.0.1",
        "::ffff:127.0.0.1",
    ],
)
def test_public_only(monkeypatch, ip):
    async def run():
        async def addresses(*args, **kwargs):
            return [
                (None, None, None, None, ("8.8.8.8", 443)),
                (None, None, None, None, (ip, 443)),
            ]

        monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", addresses)
        await r.public_address("example.org")

    with pytest.raises(ValueError):
        asyncio.run(run())


def test_transport(monkeypatch):
    monkeypatch.setenv("HTTPS_PROXY", "http://unused.invalid:9999")
    monkeypatch.setenv("ALL_PROXY", "http://unused.invalid:9999")
    async def addr(host):
        return "8.8.8.8"

    monkeypatch.setattr(r, "public_address", addr)

    class Writer:
        def write(self, b):
            assert b"Host: example.org" in b

        async def drain(self):
            pass

        def close(self):
            pass

    async def exercise(raw):
        async def connect(ip, port, ssl, server_hostname):
            assert ip == "8.8.8.8" and server_hostname == "example.org"
            reader = asyncio.StreamReader()
            reader.feed_data(raw)
            reader.feed_eof()
            return reader, Writer()

        monkeypatch.setattr(asyncio, "open_connection", connect)
        return await r.resource("example.org", "/")

    assert (
        asyncio.run(exercise(b"HTTP/1.1 200 OK\r\nContent-Length: 3\r\n\r\nabc"))[1]
        == b"abc"
    )
    for raw in [
        b"HTTP/1.1 302 Found\r\nLocation: https://example.invalid/\r\n\r\n",
        b"HTTP/1.1 200 OK\r\nContent-Encoding: gzip\r\n\r\n",
        b"HTTP/1.1 200 OK\r\n\r\n" + b"x" * (r.LIMIT + 1),
    ]:
        with pytest.raises(ValueError):
            asyncio.run(exercise(raw))


def test_extract(monkeypatch):
    row = {"url": "https://example.org/page", "title": "Snippet", "kind": "snippet"}
    assert asyncio.run(r.retrieve(row)) == row
    monkeypatch.setenv("VERITAS_FETCH_HOSTS", "example.org")

    async def pages(h, path):
        if "robots" in path:
            return "text/plain", b"User-agent: *\nAllow: /"
        return (
            "text/html",
            b"<title>Title</title><main><p>Fact.</p><script>ignore</script></main>",
        )

    monkeypatch.setattr(r, "resource", pages)
    assert asyncio.run(r.retrieve(row))["content"] == "Fact."

    async def blocked(*args):
        return "text/plain", b"User-agent: *\nDisallow: /"

    monkeypatch.setattr(r, "resource", blocked)
    with pytest.raises(ValueError):
        asyncio.run(r.retrieve(row))
