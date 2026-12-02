"""Offline experiment. Execute as python -m scripts.evaluate."""

import asyncio
import json
import re
import statistics
import time
from collections import Counter

from veritas.engine import initial, run
from veritas.ledger import valid
from veritas.schema import Request, plan
from veritas.search import ROOT, Recorded


async def measure(case, split, config):
    provider = Recorded(split)
    q = case["question"]
    r = Request(question=q, rounds=int(config == "C"))
    start = time.perf_counter()
    if config == "A":
        # Sequential search -> extractive summary -> deterministic draft proxy.
        rows = await provider.search(q, r)
        findings = [
            (row["key"], row["content"].splitlines()[0], False) for row in rows[:3]
        ]
        sources = [row["key"] for row in rows]
        duplicates = len(rows) - len({row["origin"] for row in rows})
        calls = 1
        conflict = False
        errors = []
    else:
        s = await run(initial(plan(r)), provider)
        index = {e["id"]: e for e in s["evidence"]}
        findings = [
            (
                index[c["evidence"]]["source"],
                c["text"],
                valid(index[c["evidence"]], s["sources"]),
            )
            for c in s["claims"]
        ]
        sources = [row["key"] for row in s["sources"]]
        duplicates = sum(bool(row["duplicate_of"]) for row in s["sources"])
        calls = len(s["searched"])
        conflict = bool(s["disputes"])
        errors = s["errors"]
    ms = (time.perf_counter() - start) * 1000
    gold = case["gold"]
    matched = set()
    supported = 0
    cited_support = 0
    for key, line, cited in findings:
        if key in gold and all(
            re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", line, re.IGNORECASE)
            for t in gold[key]
        ):
            supported += 1
            matched.add(key)
            cited_support += int(cited)
    counts = dict(
        claims=len(findings),
        correct=supported,
        valid=sum(v for _, _, v in findings),
        cited_support=cited_support,
        required=len(gold),
        covered=len(matched),
        sources=len(sources),
        relevant=len(set(sources) & gold.keys()),
        duplicates=duplicates,
        unanswerable=int(not gold),
        abstained=int(not gold and not findings),
        conflicts=int(case.get("conflict", False)),
        detected=int(conflict and case.get("conflict", False)),
        false_conflicts=int(conflict and not case.get("conflict", False)),
        searches=calls,
        model_calls=0,
        failures=int(bool(errors)),
        complete=int(set(gold) == matched and (bool(gold) or not findings)),
    )
    return dict(
        **case,
        split=split,
        config=config,
        findings=findings,
        source_keys=sources,
        counts=counts,
        latency_ms=ms,
    )


async def main():
    records = []
    summary = []
    for split in ["dev", "final"]:
        cases = json.loads((ROOT / f"fixtures/{split}.json").read_text())
        for config in "ABC":
            rows = [await measure(c, split, config) for c in cases]
            totals = Counter()
            for row in rows:
                totals.update(row["counts"])
            times = sorted(row["latency_ms"] for row in rows)
            summary.append(
                dict(
                    split=split,
                    config=config,
                    cases=len(rows),
                    **totals,
                    median_ms=round(statistics.median(times), 2),
                    p95_ms=round(
                        times[__import__("math").ceil(0.95 * len(times)) - 1], 2
                    ),
                )
            )
            records.extend(rows)
    (ROOT / "fixtures/results.json").write_text(
        json.dumps(dict(summary=summary, cases=records), indent=2) + "\n"
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
