![Veritas AI · Evidence-grounded research workspace](assets/banner.svg)

[![Local test suite · 32 passed](https://img.shields.io/badge/local_tests-32_passed-34796f)](tests/) ![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13-465793) ![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-604f9c) ![FastAPI](https://img.shields.io/badge/API-FastAPI-34796f) ![SQLite](https://img.shields.io/badge/storage-SQLite-38445f)

**Veritas AI turns a research question into an approved plan, a captured evidence ledger and an inspectable report.** Click any finding to see its passage, source and character offsets. The default demonstration uses recorded public catalog data and clearly labelled synthetic notes.

On the original final set the audited workflow recovered **26/26 required items**. On a fresh, harder challenge it recovered **8/21 required passages** and completed **7/16 answers**. All 12 challenge findings had valid citations; only eight addressed the reference answer. The source ledger lets you inspect that difference. [Independent audit](docs/INDEPENDENT_AUDIT.md) · [Case-level evidence](docs/audit-data/repaired.json)

![Research workspace running locally](assets/workspace.png)

### Run the demo
Install uv and use Python 3.11–3.13. Inside this checkout:

```bash
uv sync --frozen
uv run --frozen python main.py
```

Open [the local dashboard](http://127.0.0.1:8000). Submit the prefilled USGS question, inspect its plan and choose **Approve and run**. Open **Research report** and follow its citation. Try “What is the Aster median latency?” for a synthetic dispute. [Demo guide](docs/DEMO_GUIDE.md)

### How research proceeds
```mermaid
flowchart LR
  Q[Question] --> P[Editable plan]
  P --> G[Bounded LangGraph]
  G --> S[Captured sources]
  S --> E[Evidence spans]
  E --> C[Verified attribution]
  C --> R[Report and references]
```

LangGraph searches, deduplicates, retrieves, assesses and extracts. A sufficiency node can route once to follow-up search before claim verification, conflict grouping, report synthesis and final citation checks. SQLite checkpoints persist the next node and reserved search budget. The default disables follow-up because the measured experiment found no extra coverage. [Detailed state graph](docs/ARCHITECTURE.md)

```mermaid
flowchart LR
  E[Extract passages] --> D{Missing evidence and budget left?}
  D -->|Yes, once| S[Follow-up search]
  S --> E
  D -->|No| V[Verify citations and synthesize]
```

A claim links to an evidence ID, a source key, a character interval and a content hash. Source assessment exposes observed relevance, origin, access type, date and methodological limits. Duplicate origins and identical captures are grouped. Snippets remain labelled when retrieval is unavailable. [Research methodology](docs/RESEARCH_METHODOLOGY.md)

![Evidence ledger from a recorded session](assets/evidence.png)

### Reproduce the comparison
```bash
uv run --frozen python -m scripts.evaluate
uv run --frozen pytest -q --cov=veritas --cov=app
uv run --frozen ruff check .
uv run --frozen mypy veritas app.py main.py
```

| Final set | Required items recovered | Gold-supported findings | Validly cited findings | Search requests |
|---|---:|---:|---:|---:|
| A · sequential extractive proxy | 16/26 | 16/74 | 0/74 | 26 |
| B · approved plan and ledger | 26/26 | 26/27 | 27/27 | 30 |
| C · one optional follow-up | 26/26 | 26/27 | 27/27 | 34 |

Most original cases are catalog lookups (38/54). The four unanswerable and two conflict cases in the original final split provide limited evidence for generalization. All three configurations used deterministic offline workflows. A reproduces the sequential structure with an offline proxy. Historical Gemini performance is unknown. Each configuration ran 28 development and 26 final cases with zero model calls. [Per-case results](fixtures/results.json) · [Evaluation dashboard screenshot](assets/evaluation.png) · [Mobile report](assets/mobile.png)

### Optional providers
Select Tavily only after revoking previously exposed credentials. Export a newly issued `TAVILY_API_KEY` and `VERITAS_HOSTED=1` in the process environment. Search queries then leave the machine. The adapter sends basic search requests and accepts a start date through the API. For Gemini query planning, set a newly issued `GOOGLE_API_KEY` and an available `GEMINI_MODEL` plus the hosted opt-in. For local Ollama, serve a model on loopback port 11434 and set `OLLAMA_MODEL`. The configuration template is [.env.example](.env.example). To load your own file explicitly, run `uv run --env-file .env python main.py`.

Live extraction requires an exact hostname in `VERITAS_FETCH_HOSTS` and operator review of access permissions. Requests use checked public IPv4 addresses, TLS, robots checks and bounded reads. Redirects and compressed responses are rejected. A local Qwen2.5 0.5B Ollama pilot produced usable query plans on 6/7 attempts. It used recorded sources and extractive reporting. Live-web retrieval with a hosted search or model provider remains unverified. [Pilot results](docs/audit-data/live.json)

### API and container
Interactive API schemas are available at [local API docs](http://127.0.0.1:8000/docs). Create with `POST /sessions`, inspect with `GET /sessions/{id}/plan`, approve with `PUT /sessions/{id}/plan` and start or resume with `POST /sessions/{id}/execute`. Poll the session for progress. Inspect `sources`, `evidence`, `claims`, `disputes` or `report` beneath the session URL. Use `POST .../cancel`, `GET .../export/{md|json|html}` or `DELETE /sessions/{id}`.

```bash
docker build -t veritas-local .
docker run --rm -p 127.0.0.1:8000:8000 -v veritas-data:/data veritas-local
```

Use one worker on a trusted machine. This is a supervised local application with plaintext SQLite storage. Local tests and the Docker smoke test passed. The Actions workflow is configured and has no verified hosted run on this unpublished branch. [Workflow](.github/workflows/ci.yml) · [Security review](docs/SECURITY_REVIEW.md)

### Repository map
| Path | Contents |
|---|---|
| app.py, main.py | FastAPI lifecycle, HTTP routes and loopback launcher |
| veritas/ | Planning, providers, graph, retrieval, ledger, persistence and export |
| assets/ | Browser workspace, original SVG graphics and genuine screenshots |
| fixtures/, scripts/ | Captured catalog, synthetic records, frozen labels, evaluation code and measured output |
| tests/ | Offline workflow, retrieval, provider and API regressions |
| docs/ | Engineering evidence, learning materials and release decision |

### Documentation
- [Initial audit](docs/INITIAL_AUDIT.md) · [Upgrade plan](docs/UPGRADE_PLAN.md) · [Final audit](docs/FINAL_AUDIT.md) · [Case study and résumé bullets](docs/PROJECT_CASE_STUDY.md)
- [Architecture](docs/ARCHITECTURE.md) · [Methodology](docs/RESEARCH_METHODOLOGY.md) · [Evaluation](docs/EVALUATION_REPORT.md) · [Fixture provenance](fixtures/PROVENANCE.md)
- [Demo](docs/DEMO_GUIDE.md) · [Learning guide](docs/LEARNING_GUIDE.md) · [Interview questions](docs/INTERVIEW_PREPARATION.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md) · [Credential remediation](docs/CREDENTIAL_REMEDIATION.md) · [Release readiness](docs/RELEASE_READINESS.md) · [Contributing](CONTRIBUTING.md)

Codex substantially assisted the implementation, tests, labels, measurements and documentation. The repository owner retains responsibility for review and presentation. The original assignment PDF and repository publication rights require confirmation. Remote publication requires owner confirmation of both key revocations, deployment secret review, historical material rights and approval of the exact commit. [AI assistance disclosure](docs/AI_ASSISTANCE.md)
