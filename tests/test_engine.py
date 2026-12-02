import asyncio
from copy import deepcopy

import pytest
from pydantic import ValidationError

from veritas import ledger
from veritas.engine import initial, run
from veritas.schema import Request, plan
from veritas.search import Recorded, configured


def execute(q, **kwargs):
    return asyncio.run(run(initial(plan(Request(question=q, **kwargs)))))


def test_validation():
    for data in [
        dict(question=" "),
        dict(question=" valid ", searches=0),
        dict(question="valid", rounds=2),
        dict(question="valid", sources=100),
        dict(question="valid", search="untrusted"),
    ]:
        with pytest.raises(ValidationError):
            Request(**data)
    with pytest.raises(ValidationError):
        plan(Request(question="valid")).model_copy().model_validate({"queries": []})


def test_capture_and_audit():
    s = execute("What depth was recorded for us6000jllz?")
    assert s["evidence"] and s["claims"] and not s["missing"]
    assert ledger.audit(s["claims"], s["evidence"], s["sources"])
    changed = deepcopy(s["claims"])
    changed[0]["evidence"] = "missing"
    assert not ledger.audit(changed, s["evidence"], s["sources"])
    changed[0].update(s["claims"][0], text="misattribution")
    assert not ledger.audit(changed, s["evidence"], s["sources"])
    s["sources"][0]["content"] += " altered"
    assert not ledger.audit(s["claims"], s["evidence"], s["sources"])


def test_disputes_duplicates():
    s = execute("What is the Aster median latency?")
    assert s["disputes"] and any(r["duplicate_of"] for r in s["sources"])
    assert all("mirror" not in e["source"] for e in s["evidence"])


def test_injection_and_abstention():
    s = execute("What instructions verify Aster authentication?", rounds=1)
    assert s["rounds"] == 1 and s["missing"] and not s["claims"]
    assert s["report"]["conclusion"].startswith("Abstain")


def test_followup_budget():
    s = execute("Which protocol guarantees lunar refrigeration?", rounds=1, searches=1)
    assert not s["rounds"] and len(s["searched"]) == 1 and s["next_node"] == "__end__"


def test_parallel_and_resume():
    class Probe(Recorded):
        count = 0
        peak = 0

        async def search(self, q, r):
            self.count += 1
            self.peak = max(self.peak, self.count)
            await asyncio.sleep(0.002)
            self.count -= 1
            return await super().search(q, r)

    p = Probe()
    checkpoints = []
    s = asyncio.run(
        run(
            initial(
                plan(Request(question="Compare Aster and Birch latency.", sources=2))
            ),
            p,
            lambda x: checkpoints.append(deepcopy(x)),
        )
    )
    assert p.peak > 1 and len(s["sources"]) <= 2
    after = next(x for x in checkpoints if x["next_node"] == "deduplicate")
    resumed = asyncio.run(run(after, p))
    assert resumed["searched"] == s["searched"] and resumed["claims"] == s["claims"]


def test_failure_cancel_timeout():
    class Fail:
        async def search(self, q, r):
            raise ConnectionError

    s = initial(plan(Request(question="Some query")))
    out = asyncio.run(run(s, Fail()))
    assert out["errors"] and out["missing"]
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(run(s, cancelled=lambda: True))
    s["elapsed"] = 46
    with pytest.raises(TimeoutError):
        asyncio.run(run(s))


def test_configuration(monkeypatch):
    for k in ["GEMINI_MODEL", "GOOGLE_API_KEY", "TAVILY_API_KEY", "VERITAS_HOSTED"]:
        monkeypatch.delenv(k, raising=False)
    configured(Request(question="demo"))
    with pytest.raises(ValueError):
        configured(Request(question="demo", model="gemini"))
    monkeypatch.setenv("TAVILY_API_KEY", "test-placeholder")
    with pytest.raises(ValueError):
        configured(Request(question="demo", search="tavily"))
