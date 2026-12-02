"""Run from the checkout under test; input files and output destination are explicit."""

import argparse
import asyncio
import itertools
import json
import math
import statistics
import time
from collections import Counter
from pathlib import Path

import httpx

from scripts.evaluate import measure
from veritas.engine import initial, run
from veritas.ledger import valid
from veritas.models import suggestions
from veritas.schema import Request, plan
from veritas.search import Recorded


def dump(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


async def challenge(root, live=False):
    provider = Recorded()
    provider.rows = json.loads((root / "sources.json").read_text())
    cases = json.loads((root / "cases.json").read_text())
    rows = []
    for i, c in enumerate(cases):
        if live and i not in (0, 1, 2, 3, 12, 14, 15):
            continue
        p = plan(Request(question=c["question"], model="ollama" if live else "offline"))
        start = time.perf_counter()
        usage = {}
        if live:
            # Observe metadata on the production adapter's response without changing its request.
            from unittest.mock import patch

            original = httpx.AsyncClient.post

            async def counted(client, *args, original=original, usage=usage, **kwargs):
                resp = await original(client, *args, **kwargs)
                data = resp.json()
                usage.update(
                    input=data.get("prompt_eval_count"), output=data.get("eval_count")
                )
                return resp

            try:
                with patch.object(httpx.AsyncClient, "post", counted):
                    p.queries, tokens = await suggestions("ollama", p.objective)
            except Exception as exc:
                rows.append(
                    dict(
                        question=c["question"],
                        failure=type(exc).__name__,
                        latency_ms=(time.perf_counter() - start) * 1000,
                        usage=usage,
                    )
                )
                continue
        else:
            tokens = None
        state = await run(initial(p, int(live), tokens), provider)
        gold = {(e["source"], e["text"]) for e in c["required"]}
        evidence = {e["id"]: e for e in state["evidence"]}
        findings = []
        matched = set()
        gold_claims = set()
        for claim in state["claims"]:
            e = evidence[claim["evidence"]]
            ok = (e["source"], claim["text"]) in gold
            if ok:
                matched.add((e["source"], claim["text"]))
                gold_claims.add(claim["id"])
            findings.append(
                dict(
                    source=e["source"],
                    text=claim["text"],
                    relevant=ok,
                    valid=valid(e, state["sources"]) and e["excerpt"] == claim["text"],
                )
            )
        correct = sum(f["relevant"] for f in findings)
        flagged = (
            any(gold_claims.issubset(set(group)) for group in state["disputes"])
            and len(matched) == len(gold)
            and bool(gold)
        )
        complete = (
            matched == gold
            and len(findings) == correct
            and not c["derived"]
            and (not c["dispute"] or flagged)
        )
        counts = dict(
            cases=1,
            required=len(gold),
            covered=len(matched),
            claims=len(findings),
            supported=correct,
            valid=sum(f["valid"] for f in findings),
            complete=int(complete),
            unanswerable=int(not gold),
            abstained=int(not gold and not findings),
            conflicts=int(c["dispute"]),
            detected=int(c["dispute"] and flagged),
            false_conflicts=int(not c["dispute"] and bool(state["disputes"])),
            searches=len(state["searched"]),
            model_calls=state["model_calls"],
        )
        rows.append(
            dict(
                question=c["question"],
                expected=c["answer"],
                queries=p.queries,
                findings=findings,
                conclusion=state["report"]["conclusion"],
                counts=counts,
                usage=usage,
                latency_ms=(time.perf_counter() - start) * 1000,
            )
        )
    totals = Counter()
    for row in rows:
        totals.update(row.get("counts", {}))
    return dict(
        summary=dict(totals),
        attempts=len(rows),
        failures=sum("failure" in r for r in rows),
        cases=rows,
    )


async def balanced(cases):
    subset = [cases[i] for i in (0, 1, 18, 20, 21, 22)]
    for config in "ABC":
        await measure(subset[0], "final", config)
    rows = []
    for order in itertools.permutations("ABC"):
        for case in subset:
            for config in order:
                row = await measure(case, "final", config)
                rows.append(
                    dict(
                        order="".join(order),
                        question=case["question"],
                        config=config,
                        ms=row["latency_ms"],
                        searches=row["counts"]["searches"],
                    )
                )
    stats = {}
    for config in "ABC":
        values = sorted(r["ms"] for r in rows if r["config"] == config)
        stats[config] = dict(
            n=len(values),
            median=statistics.median(values),
            p95=values[math.ceil(0.95 * len(values)) - 1],
        )
    return dict(summary=stats, runs=rows)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=["challenge", "performance", "live"])
    a.add_argument("fixtures", type=Path)
    a.add_argument("output", type=Path)
    args = a.parse_args()
    if args.mode == "performance":
        result = asyncio.run(
            balanced(json.loads((args.fixtures.parent / "final.json").read_text()))
        )
    else:
        result = asyncio.run(challenge(args.fixtures, args.mode == "live"))
    dump(args.output, result)
    print(json.dumps(result["summary"]))
