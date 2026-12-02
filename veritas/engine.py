import asyncio
import time
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from . import ledger
from .retrieval import retrieve
from .schema import Plan
from .search import Recorded, SearchProvider, Tavily, configured, normalize, terms


class State(TypedDict):
    plan: dict
    queries: list[str]
    searched: list[str]
    cache: dict
    rows: list[dict]
    sources: list[dict]
    evidence: list[dict]
    claims: list[dict]
    disputes: list
    missing: list[str]
    errors: list[str]
    rounds: int
    model_calls: int
    tokens: int | None
    elapsed: float
    report: dict
    next_node: str


def initial(p: Plan, calls=0, tokens=None) -> State:
    return State(
        plan=p.model_dump(mode="json"),
        queries=p.queries,
        searched=[],
        cache={},
        rows=[],
        sources=[],
        evidence=[],
        claims=[],
        disputes=[],
        missing=[],
        errors=[],
        rounds=0,
        model_calls=calls,
        tokens=tokens,
        elapsed=0,
        report={},
        next_node="validate",
    )


async def run(
    state: State,
    provider: SearchProvider | None = None,
    checkpoint=lambda s: None,
    cancelled=lambda: False,
):
    if cancelled():
        raise asyncio.CancelledError
    if state["next_node"] == END:
        return state
    p = Plan.model_validate(state["plan"])
    budget = p.budget
    configured(budget)
    provider = provider or (Recorded() if budget.search == "recorded" else Tavily())
    start = time.monotonic()
    prior = state["elapsed"]

    def save(s):
        s["elapsed"] = prior + time.monotonic() - start
        checkpoint(s.copy())

    async def search(s):
        batch = list(dict.fromkeys(q for q in s["queries"] if q not in s["searched"]))[
            : budget.searches - len(s["searched"])
        ]
        s["searched"] = [*s["searched"], *batch]
        save(s)  # Reserve calls before dispatch, including interrupted batches.
        results = await asyncio.gather(
            *(provider.search(q, budget) for q in batch), return_exceptions=True
        )
        for q, rows in zip(batch, results, strict=True):
            if isinstance(rows, BaseException):
                s["errors"] = [*s["errors"], "search: " + type(rows).__name__]
            else:
                s["cache"] = {**s["cache"], q: rows}
        s["rows"] = [row for rows in s["cache"].values() for row in rows]

    def dedup(s):
        by_url = {}
        for row in s["rows"]:
            try:
                url = normalize(row["url"])
            except ValueError:
                continue
            if url not in by_url:
                by_url[url] = dict(row, url=url, queries=[])
            by_url[url]["queries"].append(row["query"])
        s["rows"] = list(by_url.values())[: budget.sources]

    async def fetch(s):
        previous = {r["url"]: r for r in s["sources"]}
        rows = []
        for row in s["rows"]:
            if row["url"] in previous:
                row = {**previous[row["url"]], "queries": row["queries"]}
            elif row["kind"] == "snippet":
                try:
                    row = await retrieve(row)
                except Exception as exc:
                    s["errors"].append("retrieval: " + type(exc).__name__)
            rows.append(row)
        s["rows"] = rows

    def coverage(s):
        answered = {e["subquestion"] for e in s["evidence"]}
        s["missing"] = [q for q in p.subquestions if q not in answered]

    def follow(s):
        s["rounds"] += 1
        s["queries"] = [
            " ".join(sorted(terms(q))) + " primary evidence" for q in s["missing"]
        ]

    def report(s):
        s["report"] = dict(
            question=p.objective,
            summary=f"{len(s['claims'])} attributable passages; {len(s['missing'])} subquestions unanswered.",
            methodology=p.scope + " / " + budget.search + " / sentence matching",
            findings=s["claims"],
            analysis="Each finding reproduces a selected passage. Inspect the source and scope before drawing conclusions.",
            conflicts=s["disputes"],
            limitations=[
                "Lexical relevance and numeric template disagreement only.",
                *s["errors"],
            ],
            unanswered=s["missing"],
            conclusion="Abstain: insufficient evidence."
            if not s["claims"]
            else "Disputed measurements require review."
            if s["disputes"]
            else "Partial coverage."
            if s["missing"]
            else "Review the cited findings within the stated scope.",
            references=[
                {
                    k: r.get(k)
                    for k in ["key", "url", "title", "published", "retrieved", "kind"]
                }
                for r in s["sources"]
                if any(e["source"] == r["key"] for e in s["evidence"])
            ],
        )

    def validate_final(s):
        if not ledger.audit(s["claims"], s["evidence"], s["sources"]):
            raise ValueError("Citation invariant failed")

    actions = {
        "validate": lambda s: Plan.model_validate(s["plan"]),
        "approved_plan": lambda s: None,
        "search": search,
        "deduplicate": dedup,
        "retrieve": fetch,
        "assess": lambda s: s.update(sources=ledger.capture(s["rows"], p.objective)),
        "extract": lambda s: s.update(
            evidence=ledger.extract(s["sources"], p.subquestions)
        ),
        "sufficiency": coverage,
        "follow_up": follow,
        "verify": lambda s: s.update(claims=ledger.verify(s["evidence"], s["sources"])),
        "contradictions": lambda s: s.update(disputes=ledger.conflicts(s["claims"])),
        "synthesize": report,
        "validate_citations": validate_final,
    }
    names = list(actions)

    def successor(name, s):
        if name == "sufficiency":
            return (
                "follow_up"
                if s["missing"]
                and s["rounds"] < budget.rounds
                and len(s["searched"]) < budget.searches
                else "verify"
            )
        if name == "follow_up":
            return "search"
        return names[names.index(name) + 1] if name != names[-1] else END

    graph = StateGraph(State)

    def wrap(name):
        async def node(s):
            value = actions[name](s)
            if asyncio.iscoroutine(value):
                await value
            s["next_node"] = successor(name, s)
            save(s)
            return s

        return node

    for name in names:
        graph.add_node(name, wrap(name))
    graph.add_edge(START, state["next_node"])
    for name in names:
        if name == "sufficiency":
            graph.add_conditional_edges(
                name,
                lambda s: s["next_node"],
                {"follow_up": "follow_up", "verify": "verify"},
            )
        else:
            graph.add_edge(name, successor(name, state))
    async with asyncio.timeout(max(0, 45 - prior)):
        return await graph.compile().ainvoke(state, {"recursion_limit": 32})
