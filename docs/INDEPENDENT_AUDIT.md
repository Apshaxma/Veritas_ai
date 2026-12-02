# Independent audit of the submitted and repaired research engine

**Decision.** Suitable for a supervised, credential-free portfolio demonstration. Hold publication. The original 54-case experiment reproduces exactly at the finding level, but substantially overstates how much open-ended research the engine can answer. In the separately frozen challenge, the repair produced 12 validly cited findings. Eight addressed the required evidence. It recovered only eight of 21 required passages.

## Independent engineering scores

| Dimension | Weight | Submitted | Repaired | Evidence and deductions |
|---|---:|---:|---:|---|
| Core functionality | 15 | 10 | 10 | Full local plan-to-report path. Both versions miss conversions, multi-hop conclusions and temporal change on the challenge. |
| Architecture and code quality | 15 | 10 | 10 | Real StateGraph, explicit approval, provider interface and durable checkpoints. Nested dictionaries and one-process job state limit validation and concurrency. |
| Technical depth and originality | 15 | 9 | 10 | Offsets, hashes, deduplication and uncertainty handling. The repair preserves a shared attribute and removes lower-quality passages when a complete lexical match exists. No general entailment or reasoning model. |
| Testing and reliability | 15 | 12 | 13 | Independent reproduction of the original suite. New tests cover citation identity, cross-session exclusion, durable reservations, actual exports and the relevance regression. Multi-worker recovery remains unsupported. |
| Evaluation and reproducibility | 10 | 6 | 8 | Original counts reproduce. All final question templates recur in development. Added source-disjoint challenge, explicit answers, separately scored passage/answer quality and balanced timings. Small samples, same AI-assisted authoring environment, no blinded human adjudication. |
| Security and privacy | 10 | 6 | 6 | Conservative pinned transport and hosted opt-in. Historical keys remain compromised. Deployment reuse, unbounded aggregate storage and owner rights remain unresolved. |
| Documentation | 10 | 8 | 8 | Genuine screens, runnable demo and explicit provenance. Audit gives narrower, defensible interpretations of quality and timing. |
| Deployment and CI/CD | 5 | 4 | 4 | Locked install and non-root local container verified. Hosted CI and external deployment unverified. |
| User experience | 5 | 4 | 4 | Dashboard, plan approval, source ledger, exports and 390-pixel viewport exercised. No independent accessibility study. |
| **Total** | **100** | **69** | **73** | Prior implementer self-rating for the submitted candidate was 73. Scores reflect engineering judgment; the grade is separate from the measured research outcomes. |

## Verification scope
Submitted revision `7b8270deab27f485e8bf9f70ce6f2ea816fc1529`. Audited the upgrade diff and locally archived source without printing historical secrets. Installed the frozen lock into a fresh environment. The original 28 tests passed with 94% line coverage across the API and research package. Ruff and configured Mypy passed. Mypy checks untyped function bodies and ignores missing imports. This is not strict typing. The checked-in suite excludes browser JavaScript from its coverage denominator.

The planner runs before execution and accepts edits and approval. The `approved_plan` graph node itself does no work. Search, deduplication, retrieval, extraction, conditional sufficiency routing, verification and final validation execute as graph nodes. Follow-up is bounded to one round, query reservations precede dispatch, and a separate terminal step is represented by LangGraph END. The local SQLite snapshots implement application-managed checkpoints. The original sequential provider chain was inspected statically; running it would have required a different approved configuration.

The service accepts multiple saved sessions and one active execution. A second active session receives a conflict response. Verified cancellation, interrupted-state recovery, persisted query consumption after an unavailable response, budget exhaustion, invalid structured output, provider failure, deadline expiry, deletion and database integrity. A report status of complete means its own coverage heuristic found passages. Independent answer correctness can still fail.

## Repair decision and integrity findings
The original planner split “Compare magnitude for A and B” into a first phrase containing magnitude and a second containing only the event ID. Every depth or magnitude sentence with that ID fully satisfied the second phrase. In other cases matching two of three terms met the 65% threshold even with the wrong entity. The claim layer then copied the passage, the exact-span validator succeeded, and the sufficiency check treated the subquestion as answered. Units and requested measurement roles received no separate check.

The single research experiment carries the attribute into the second phrase of that specific comparison construction and prefers complete lexical matches per subquestion when available. The fallback retains the prior partial-overlap behavior. No benchmark IDs, event names, expected values or gold labels enter the implementation. Retention was decided using development only. Required coverage stayed 28/28, support improved from 30/34 to 28/29 and both positive conflict cases remained detected. Duplicate supported findings can raise a numerator without recovering another fact. The repair was committed before inspecting challenge results.

A separate integrity correction recomputes the programmatic evidence ID and rejects missing fields or duplicate IDs. Previously, relabelling both a claim's pointer and its otherwise valid evidence could pass the invariant. This is a local integrity weakness; the ordinary model planner cannot write ledger IDs. Cancellation cleanup now checks task identity before removing a job after an await, so a replacement execution retains ownership. Neither correction changes the research ranking rule.

## Reproduction
Run the commands from CONTRIBUTING.md. Use `python -m scripts.evaluate` for the 54-case experiment. For the independent challenge, run the following from the audited checkout with its locked environment:

```bash
uv run --frozen python -m scripts.independent_audit challenge fixtures/audit /tmp/veritas-challenge.json
uv run --frozen python -m scripts.independent_audit performance fixtures/audit /tmp/veritas-timing.json
```

To compare the prior revision, export the submitted tree locally with git archive, copy only the audit runner into its scripts directory, and pass the absolute path to the frozen fixtures. The original research engine and search ranking stay revision-specific. For the optional live pilot, run the same command with mode `live`, a local Ollama server on port 11434 and `OLLAMA_MODEL` set. Never load historical credentials.

See [evaluation results](EVALUATION_REPORT.md), [case-level evidence](audit-data/), [security review](SECURITY_REVIEW.md), and [release gates](RELEASE_READINESS.md).

## Local verification record
Both submitted and reviewed images built from the locked dependency graph. Each ran as UID 10001 behind a loopback port mapping. A real Chromium session submitted the offline question, approved its plan, waited for completion, opened the report, ledger and evaluation view, and verified the report fit a 390-pixel viewport. The API lifecycle tests retrieved Markdown, HTML and JSON exports and deleted the session. On the reviewed branch, 32 tests passed at 93% rounded line coverage. The additional validation paths changed the coverage denominator. CI was not run on GitHub.

Real local model generation was limited to the seven-case query-planning pilot. No exposed or paid credentials were used. One local read timeout is included in the end-to-end failure denominator. The recorded research workflow remained usable independently of the model server.
