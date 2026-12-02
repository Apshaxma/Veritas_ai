"""Opt-in retrieval from operator-approved publishers. Redirects fail closed."""

import asyncio
import ipaddress
import os
import socket
import ssl
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import h11
from bs4 import BeautifulSoup

from .search import normalize

AGENT = "VeritasResearch"
LIMIT = 512_000


async def public_address(host):
    rows = await asyncio.get_running_loop().getaddrinfo(
        host, 443, family=socket.AF_INET, type=socket.SOCK_STREAM
    )
    addresses = [ipaddress.ip_address(row[4][0]) for row in rows]
    if not addresses or any(
        not a.is_global or a.is_multicast or (a.version != 4) for a in addresses
    ):
        raise ValueError("Prohibited address")
    return str(addresses[0])


async def resource(host, path):
    addr = await public_address(host)
    reader, writer = await asyncio.open_connection(
        addr, 443, ssl=ssl.create_default_context(), server_hostname=host
    )
    try:
        wire = h11.Connection(h11.CLIENT, max_incomplete_event_size=16_384)
        headers = [
            ("Host", host),
            ("User-Agent", AGENT),
            ("Accept-Encoding", "identity"),
            ("Connection", "close"),
        ]
        writer.write(
            wire.send(h11.Request(method="GET", target=path, headers=headers))
            + wire.send(h11.EndOfMessage())
        )
        await writer.drain()
        body = bytearray()
        media = ""
        while True:
            event = wire.next_event()
            if event is h11.NEED_DATA:
                wire.receive_data(await reader.read(8192))
            elif isinstance(event, h11.Response):
                h = dict(event.headers)
                if (
                    event.status_code != 200
                    or h.get(b"content-encoding", b"identity") != b"identity"
                ):
                    raise ValueError("Access, redirect or encoding restriction")
                media = (
                    h.get(b"content-type", b"")
                    .decode("ascii", errors="ignore")
                    .split(";")[0]
                )
            elif isinstance(event, h11.Data):
                body.extend(event.data)
                if len(body) > LIMIT:
                    raise ValueError("Response exceeds limit")
            elif isinstance(event, h11.EndOfMessage):
                return media, bytes(body)
            elif isinstance(event, h11.ConnectionClosed):
                raise ValueError("Incomplete response")
    finally:
        writer.close()


async def retrieve(row):
    p = urlsplit(normalize(row["url"]))
    host = p.hostname
    if host not in os.getenv("VERITAS_FETCH_HOSTS", "").lower().split(","):
        return row
    async with asyncio.timeout(6):
        media, rules = await resource(host, "/robots.txt")
        if media != "text/plain":
            raise ValueError("Unknown crawler policy")
        robots = RobotFileParser()
        robots.parse(rules.decode(errors="replace").splitlines())
        if (
            not robots.can_fetch(AGENT, row["url"])
            or robots.crawl_delay(AGENT)
            or robots.request_rate(AGENT)
        ):
            raise ValueError("Restricted by crawler policy")
        media, raw = await resource(
            host, p.path + ("?" + p.query if p.query else "") if p.path else "/"
        )
        if media != "text/html":
            raise ValueError("Unsupported content type")
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup.select("script,style,nav,footer,form,noscript,aside,[hidden]"):
            tag.decompose()
        article = soup.select_one("article,main") or soup
        content = "\n".join(p.get_text(" ", strip=True) for p in article.select("p"))[
            :12000
        ]
        if not content:
            raise ValueError("Empty page")

        def meta(key):
            tag = soup.find("meta", attrs={"name": key}) or soup.find(
                "meta", attrs={"property": key}
            )
            return tag.get("content") if tag else None

        return dict(
            row,
            content=content,
            kind="page",
            title=soup.title.get_text(strip=True)[:300] if soup.title else row["title"],
            publisher=meta("og:site_name"),
            author=meta("author"),
            published=meta("article:published_time"),
        )
