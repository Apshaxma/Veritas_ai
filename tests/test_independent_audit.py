import asyncio
from copy import deepcopy

import pytest
from bs4 import BeautifulSoup
from fastapi.testclient import TestClient

import app
from veritas import ledger, store
from veritas.engine import initial, run
from veritas.export import export
from veritas.schema import Request, plan


def test_attribute_and_citation_identity():
    s = asyncio.run(
        run(
            initial(
                plan(
                    Request(question="Compare magnitude for us6000jllz and us7000lff4.")
                )
            )
        )
    )
    assert len(s["claims"]) == 2 and all("magnitude" in c["text"] for c in s["claims"])
    e = deepcopy(s["evidence"][0])
    c = deepcopy(s["claims"][0])
    e["id"] = c["evidence"] = "invented"
    assert not ledger.audit([c], [e], s["sources"])
    assert not ledger.audit([], [{"source": "unknown"}], s["sources"])
    assert not ledger.audit([], s["evidence"] * 2, s["sources"])


def test_two_sessions_and_cancel(monkeypatch, tmp_path):
    monkeypatch.setenv("VERITAS_DB", str(tmp_path / "runs.sqlite"))

    async def wait(*args, **kwargs):
        await asyncio.sleep(60)

    monkeypatch.setattr(app, "run", wait)
    with TestClient(app.app) as c:
        ids = []
        for q in ["First trial", "Second trial"]:
            data = c.post("/sessions", json={"question": q}).json()
            url = "/sessions/" + data["id"]
            assert c.put(url + "/plan", json=data["state"]["plan"]).is_success
            ids.append(url)
        assert c.post(ids[0] + "/execute").is_success
        assert c.post(ids[1] + "/execute").status_code == 409
        assert c.post(ids[0] + "/cancel").json()["status"] == "cancelled"
        assert c.post(ids[1] + "/execute").is_success
        assert c.delete(ids[0]).is_success
        assert c.post(ids[1] + "/cancel").json()["status"] == "cancelled"
    with store.db() as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)


def test_export_displays_untrusted_text():
    s = asyncio.run(
        run(
            initial(
                plan(Request(question="What magnitude was recorded for us6000jllz?"))
            )
        )
    )
    s["report"]["question"] = "<em>field note</em> [draft](ignored)"
    html = BeautifulSoup(export(s, "html"), "html.parser")
    assert not html.find("em") and "<em>field note</em>" in html.get_text()
    assert r"\[draft\]" in export(s, "md")
    for link in html.select('a[href^="#"]'):
        assert html.find(id=link["href"][1:])


def test_reserved_request_survives_interruption(tmp_path, monkeypatch):
    monkeypatch.setenv("VERITAS_DB", str(tmp_path / "resume.sqlite"))
    s = initial(plan(Request(question="Unmeasured observation", searches=1)))
    ident = store.create(s)

    class Interrupted:
        async def search(self, *args):
            raise asyncio.TimeoutError

    result = asyncio.run(
        run(s, Interrupted(), checkpoint=lambda st: store.save(ident, "running", st))
    )
    assert result["errors"] == ["search: TimeoutError"] and result["missing"]
    # Replay a durable reservation whose upstream response never arrived.
    s.update(next_node="search", searched=["Unmeasured observation"])
    store.save(ident, "interrupted", s)

    class NoMoreBudget:
        async def search(self, *args):
            pytest.fail("Retried a reserved request")

    resumed = asyncio.run(run(store.read(ident)["state"], NoMoreBudget()))
    assert resumed["next_node"] == "__end__" and len(resumed["searched"]) == 1
