import html
import json
import re


def export(s, fmt):
    r = s["report"]
    if fmt == "json":
        return json.dumps(
            {"report": r, "evidence": s["evidence"], "claims": s["claims"]}, indent=2
        )

    def safe(value):
        value = " ".join(str(value).split())
        return (
            html.escape(value)
            if fmt == "html"
            else re.sub(r"([^\w\s])", r"\\\1", value)
        )

    evid = {e["id"]: e for e in s["evidence"]}
    sections = [
        ("Research question", [r["question"]]),
        ("Executive summary", [r["summary"]]),
        ("Scope and methodology", [r["methodology"]]),
        ("Key findings", []),
        ("Evidence-backed analysis", [r["analysis"]]),
        (
            "Conflicting evidence",
            [" / ".join(ids) for ids in r["conflicts"]]
            or ["No matching numerical disputes detected."],
        ),
        ("Limitations", r["limitations"]),
        (
            "Unanswered questions",
            r["unanswered"] or ["None identified by the coverage check."],
        ),
        ("Conclusion", [r["conclusion"]]),
        ("References", []),
    ]
    text = []
    for title, items in sections:
        text.append(f"<h2>{title}</h2>" if fmt == "html" else "## " + title)
        lines = [safe(x) for x in items]
        if title == "Key findings":
            for c in r["findings"]:
                e = evid[c["evidence"]]
                anchor = "source-" + e["source"].lower()
                citation = (
                    f'<a href="#{safe(anchor)}">{safe(e["id"])}</a>'
                    if fmt == "html"
                    else f"[{e['id']}](#{anchor})"
                )
                lines.append(safe(c["text"]) + " " + citation)
        if title == "References":
            from urllib.parse import quote

            for ref in r["references"]:
                url = quote(ref["url"], safe=":/?&=%#")
                line = (
                    safe(ref["title"])
                    + " · "
                    + safe(ref["kind"])
                    + " · retrieved "
                    + safe(ref["retrieved"])
                    + " · published "
                    + safe(ref["published"] or "unknown")
                )
                lines.append(
                    f'<a id="source-{safe(ref["key"].lower())}" href="{html.escape(url)}">{line}</a>'
                    if fmt == "html"
                    else f"### source-{ref['key']}\n\n{line} [Original]({url})"
                )
        text.extend(f"<p>{line}</p>" if fmt == "html" else line for line in lines)
    return (
        '<!doctype html><meta charset="utf-8"><title>Veritas report</title>'
        if fmt == "html"
        else ""
    ) + "\n\n".join(text)
