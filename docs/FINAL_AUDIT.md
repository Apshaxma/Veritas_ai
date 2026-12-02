# Engineering audit · 73/100
Local engineering judgment using the requested weights. Scores summarize the evidence and remaining scope. They are not benchmark results.

| Dimension | Initial | Upgraded | Basis for award and remaining gap |
|---|---:|---:|---|
| Core functionality /15 | 5 | 11 | Approval, search, extraction, citations, reports and recovery work offline. Domain-general synthesis and live generation remain unverified. |
| Architecture and code quality /15 | 4 | 11 | Single-service modular graph, validated plans, provider protocol, SQLite and typed top-level state. Nested record dictionaries and snapshot coupling constrain evolution. |
| Depth and originality /15 | 3 | 10 | Exact attribution, source grouping, resource bounds and separate support evaluation. Lexical selection and numeric contradictions are narrow. |
| Testing and reliability /15 | 0 | 12 | 28 passing tests in a clean environment, 94% line coverage across app.py and veritas. Coverage excludes JS. Browser smoke test and non-root container execution were exercised. Live outage behavior has limited external validation. |
| Evaluation and reproducibility /10 | 0 | 7 | 54 frozen cases, disjoint source keys, raw data, per-case comparison and explicit failure analysis. Label preparation shares an author with the system, most cases are templated and A is a proxy. |
| Security and privacy /10 | 0 | 6 | Redacted history inventory, environment configuration, pinned public connections, host/origin checks and local scans. Historical leakage, unknown deployment copies and plaintext storage persist. |
| Documentation /10 | 4 | 8 | Reproducible demo, workflow, audit, security review, learning materials and benchmarks. Historical assignment rights and independent human review remain open. |
| Deployment and CI/CD /5 | 1 | 4 | Locked clean install, non-root container smoke test, offline CI workflow. Hosted CI unverified. |
| User experience /5 | 2 | 4 | Real browser screenshots, plan editor, ledger, report exports and responsive navigation. Independent accessibility and usability testing remains open. |
| **Total /100** | **19** | **73** | Local demonstration and review recommended. Remote release is blocked. |

Inspect `tests/`, rerun commands in CONTRIBUTING.md, inspect `fixtures/results.json` and use the demo guide to verify each awarded capability. See INITIAL_AUDIT.md for the pinned intake revision.
