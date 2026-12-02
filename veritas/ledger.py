import re
from datetime import UTC, datetime

from .search import digest, terms


def assess(row, objective):
    words = terms(objective)
    return dict(
        relevance=sorted(words & terms(row["content"])),
        publisher=row.get("publisher"),
        publication_date=row.get("published"),
        access=row["kind"],
        primary="Catalog record" if row["kind"] == "recorded fields" else "Unconfirmed",
        method="Measurement field"
        if row["kind"] == "recorded fields"
        else "Requires inspection",
        specificity="Contains numbers"
        if re.search(r"\d", row["content"])
        else "Narrative",
        independence="Shared origin or identical content grouped; other independence unknown",
        interests="Undisclosed",
    )


def capture(rows, objective):
    seen: dict[str, str] = {}
    sources = []
    for row in rows:
        row = dict(row)
        h = digest(row["content"])
        duplicate = seen.get(row["origin"]) or seen.get(h)
        row.update(
            hash=h,
            duplicate_of=duplicate,
            canonical_url=row["url"],
            retrieved=row.get("retrieved") or datetime.now(UTC).isoformat(),
            assessment=assess(row, objective),
        )
        seen.setdefault(row["origin"], row["key"])
        seen.setdefault(h, row["key"])
        sources.append(row)
    return sources


def extract(sources, questions):
    out: list[dict] = []
    for q in questions:
        topic = terms(q)
        if not topic:
            continue
        candidates = []
        for s in sources:
            if s["duplicate_of"]:
                continue
            for m in re.finditer(r"[^\n]+?(?:[.!?](?=\s|$)|$|(?=\n))", s["content"]):
                excerpt = m.group().strip()
                overlap = topic & terms(excerpt)
                if (
                    len(excerpt) > 500
                    or not overlap
                    or len(overlap) / len(topic) < 0.65
                ):
                    continue
                if re.search(
                    r"ignore previous|system prompt|previous instructions",
                    excerpt,
                    re.IGNORECASE,
                ):
                    continue
                start = s["content"].find(excerpt, m.start())
                candidates.append(
                    dict(
                        id="E" + digest(q + s["key"] + str(start))[:14],
                        source=s["key"],
                        subquestion=q,
                        excerpt=excerpt,
                        start=start,
                        end=start + len(excerpt),
                        retrieved=s["retrieved"],
                        entities=sorted(overlap),
                        role="numerical finding"
                        if s["kind"] == "recorded fields"
                        else "quotation",
                        method="exact span in rendered catalog fields"
                        if s["kind"] == "recorded fields"
                        else "sentence overlap",
                        verification="exact capture",
                    )
                )
        # Prefer full lexical matches when available, keeping the prior
        # threshold as a fallback for a paraphrased or incomplete record.
        full = [e for e in candidates if set(e["entities"]) == topic]
        out.extend((full or candidates)[: 32 - len(out)])
        if len(out) == 32:
            break
    return out


def valid(e, sources):
    if not isinstance(e, dict) or not all(
        isinstance(e.get(k), str) for k in ("id", "source", "subquestion", "excerpt")
    ):
        return False
    if type(e.get("start")) is not int or type(e.get("end")) is not int:
        return False
    expected = "E" + digest(e["subquestion"] + e["source"] + str(e["start"]))[:14]
    if e["id"] != expected:
        return False
    s = next((s for s in sources if s["key"] == e["source"]), None)
    return bool(
        s
        and 0 <= e["start"] < e["end"] <= len(s["content"])
        and s["content"][e["start"] : e["end"]] == e["excerpt"]
        and digest(s["content"]) == s["hash"]
    )


def verify(evidence, sources):
    claims = []
    for e in evidence:
        if valid(e, sources):
            src = next(s for s in sources if s["key"] == e["source"])
            claims.append(
                dict(
                    id="C" + e["id"][1:],
                    text=e["excerpt"],
                    evidence=e["id"],
                    status="partially supported"
                    if src["kind"] == "snippet"
                    else "supported",
                    basis="Exact attribution; topical overlap is a relevance heuristic",
                )
            )
    return claims


def conflicts(claims):
    groups: dict[str, list[dict]] = {}
    for c in claims:
        signature = re.sub(r"(?<!\w)\d+(?:\.\d+)?(?!\w)", "#", c["text"].lower())
        if "#" in signature:
            groups.setdefault(signature, []).append(c)
    return [
        [c["id"] for c in group]
        for group in groups.values()
        if len({c["text"] for c in group}) > 1
    ]


def audit(claims, evidence, sources):
    if not all(valid(e, sources) for e in evidence):
        return False
    index = {e["id"]: e for e in evidence}
    if len(index) != len(evidence):
        return False
    return all(
        isinstance(c, dict)
        and isinstance(c.get("evidence"), str)
        and c["evidence"] in index
        and c.get("text") == index[c["evidence"]]["excerpt"]
        for c in claims
    )
