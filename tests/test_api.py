import time

from fastapi.testclient import TestClient

import app
from veritas import store
from veritas.engine import initial
from veritas.schema import Request, plan


def test_lifecycle(monkeypatch, tmp_path):
    monkeypatch.setenv("VERITAS_DB", str(tmp_path / "test.sqlite"))
    with TestClient(app.app) as c:
        assert c.get("/health").is_success
        assert c.post("/sessions", json={"question": "x"}).status_code == 422
        rec = c.post(
            "/sessions",
            json={"question": "What magnitude was recorded for us6000jllz?"},
        ).json()
        base = "/sessions/" + rec["id"]
        assert c.post(base + "/execute").status_code == 409
        assert c.get(base + "/export/json").status_code == 409
        assert c.put(base + "/plan", json=rec["state"]["plan"]).is_success
        assert c.post(base + "/execute").is_success
        for _ in range(100):
            result = c.get(base).json()
            if result["status"] != "running":
                break
            time.sleep(0.01)
        assert result["status"] == "complete"
        for field in ["sources", "claims", "evidence", "report", "plan"]:
            assert c.get(base + "/" + field).json()
        for ext in ["html", "md", "json"]:
            assert "us6000jllz" in c.get(base + "/export/" + ext).text
        assert c.delete(base).json()["deleted"]
        assert c.get(base).status_code == 404


def test_recovery_cancel(monkeypatch, tmp_path):
    import asyncio

    monkeypatch.setenv("VERITAS_DB", str(tmp_path / "test.sqlite"))
    s = initial(plan(Request(question="Unknown subject")))
    i = store.create(s)
    store.save(i, "running", s)

    async def slow(*args, **kwargs):
        await asyncio.sleep(10)

    monkeypatch.setattr(app, "run", slow)
    with TestClient(app.app) as c:
        base = "/sessions/" + i
        assert c.get(base).json()["status"] == "interrupted"
        assert c.post(base + "/execute").is_success
        assert c.delete(base).status_code == 409
        assert c.post(base + "/cancel").json()["status"] == "cancelled"


def test_cross_origin_write(monkeypatch, tmp_path):
    monkeypatch.setenv("VERITAS_DB", str(tmp_path / "test.sqlite"))
    with TestClient(app.app) as c:
        assert (
            c.post(
                "/sessions",
                json={"question": "Some subject"},
                headers={"Origin": "https://outside.invalid"},
            ).status_code
            == 403
        )
