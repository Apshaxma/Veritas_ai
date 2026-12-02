# Research methodology
Start with an objective, scope, subquestions, queries, desired evidence and limits. The offline planner uses a small conjunction heuristic. The operator should edit ambiguous splits, population, timeframe, units and source requirements before approval. Source requirements and scope guide review. The engine does not prove compliance with free-text constraints.

Search records retain query provenance. The recorded provider ranks token overlap with captured title and content and returns up to five records per query. A Tavily response starts as a snippet. A permitted successful fetch upgrades it to extracted page text. A failed retrieval retains the snippet and records the failure class. A normalized URL identifies a resource. Shared origin metadata and identical text hashes identify repeated reporting. Paraphrased syndication from unknown origins remains difficult.

The source explorer shows overlapping terms, known publisher, access type, date when known, numeric specificity, available methodological context and limits on independence. A primary measurement is evidence of what was recorded. Publication prestige, numeric detail and repeated claims alone cannot establish truth. Conflicts of interest default to undisclosed.

Each evidence row points to a source key, retrieval timestamp, matched terms, an exact character interval in the captured text and its subquestion. A USGS capture renders fields into a sentence. Its exact span belongs to that deterministic rendering. Synthetic notes use reserved example URLs. A live HTML passage refers to visible extracted text and its hash. Whitespace normalization prevents treating offsets as raw HTML byte offsets.

The engine emits extractive claims. A verifier checks the span against the capture and resolves the evidence ID before rendering. One status reflects attribution and snippet limitations. The scored support measure additionally asks whether the cited source and required answer fragments match the independent reference key. One can pass the first check while failing the second. Numeric conflicts group passages with identical text after masking numbers. Changes in methodology, paraphrased negation, definitions and temporal drift still require human judgment.

A missing subquestion can trigger one extra search. Reports retain disagreements, limits and unanswered questions. Review each claim's unit, scope and date before interpreting it. No calibrated confidence score or autonomous semantic adjudication is used.

## Audit revision
On a split comparison using “compare X for A and B”, carry X into the second subquestion. Prefer passages matching every significant term if any exist for that subquestion. Otherwise use the previous partial-overlap rule. This removes some wrong-attribute and wrong-subject passages, but cannot guarantee agreement about meaning, units or dates. More complete lexical matches may crowd out a meaningful paraphrase. The online model can author query suggestions; downstream verification and findings remain extractive.

Evaluate span fidelity, relevance to the requested measurement, completeness of the answer and correct handling of uncertainty separately. For a derived value, recovering the premises earns evidence credit. A complete answer also requires the requested calculation or relationship. [Frozen rubric](../fixtures/audit/PROTOCOL.md)
