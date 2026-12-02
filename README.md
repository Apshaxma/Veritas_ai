![Veritas AI · Evidence-grounded research workspace](assets/banner.svg)

[![Offline research checks](https://github.com/Apshaxma/deep_research_ai/actions/workflows/ci.yml/badge.svg?branch=codex%2Findependent-audit&event=push)](https://github.com/Apshaxma/deep_research_ai/actions/runs/46939125889) [![Local test suite · 32 passed](https://img.shields.io/badge/local_tests-32_passed-34796f)](tests/) ![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13-465793) ![LangGraph](https://img.shields.io/badge/orchestration-LangGraph-604f9c) ![FastAPI](https://img.shields.io/badge/API-FastAPI-34796f) ![SQLite](https://img.shields.io/badge/storage-SQLite-38445f)

**Veritas AI is a supervised, local research workflow engineering prototype.** Review a plan, approve its search budget, then trace each finding to a captured passage and its character offsets. The credential-free demo uses recorded public catalog data and labelled synthetic notes.

On a separately frozen 16-question challenge, the repair improved complete answers from **4/16 to 7/16** and relevant findings from **8/16 to 8/12**. Evidence recovery stayed at **8/21 required passages**. All **12/12** repaired citations resolved to their passages, but only **8/12** findings addressed the question. For example, the engine cited idle-power measurements when asked about peak power. An exact quotation verifies what the source said. Answer correctness also depends on selecting the requested entity, quantity and conditions. Independent human adjudication remains unavailable. [Independent audit](docs/INDEPENDENT_AUDIT.md) · [Case-level evidence](docs/audit-data/repaired.json)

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

The planner records the objective, scope, subquestions, search queries and required evidence before execution. The operator can edit the plan. For comparisons of the form “compare X for A and B”, the planner carries X into both subquestions.

LangGraph searches, deduplicates, retrieves, assesses and extracts. A sufficiency node can route once to follow-up search before claim verification, conflict grouping, report synthesis and final citation checks. SQLite checkpoints persist the next node and reserved search budget. The default disables follow-up because the measured experiment found no extra coverage. [Detailed state graph](docs/ARCHITECTURE.md)

```mermaid
flowchart LR
  E[Extract passages] --> D{Missing evidence and budget left?}
  D -->|Yes, once| S[Follow-up search]
  S --> E
  D -->|No| V[Verify claims and group conflicts]
  V --> R[Synthesize report]
  R --> C[Validate citations]
```

A claim links to an evidence ID, a source key, a character interval and a content hash. Source assessment exposes observed relevance, origin, access type, date and methodological limits. Duplicate origins and identical captures are grouped. Snippets remain labelled when retrieval is unavailable. [Research methodology](docs/RESEARCH_METHODOLOGY.md)

![Evidence ledger from a recorded session](assets/evidence.png)

### Reproduce the comparison
```bash
uv run --frozen python -m scripts.evaluate
uv run --frozen python -m scripts.independent_audit challenge fixtures/audit /tmp/veritas-challenge.json
uv run --frozen pytest -q --cov=veritas --cov=app
uv run --frozen ruff check .
uv run --frozen mypy veritas app.py main.py
```

| Final set | Required items recovered | Gold-supported findings | Validly cited findings | Search requests |
|---|---:|---:|---:|---:|
| A · sequential extractive proxy | 16/26 | 16/74 | 0/74 | 26 |
| B · approved plan and ledger | 26/26 | 26/27 | 27/27 | 30 |
| C · one optional follow-up | 26/26 | 26/27 | 27/27 | 34 |

All **162 original benchmark runs used zero LLM calls** (54 questions × three configurations). Of those questions, 38 were catalog lookups. All 26 original final questions matched development templates after substituting entity names or event IDs. The final split contained four unanswerable questions and two conflict cases. The sequential baseline is an offline extractive proxy. Actual historical Gemini performance is unknown. [Per-case results](fixtures/results.json) · [Evaluation dashboard screenshot](assets/evaluation.png) · [Mobile report](assets/mobile.png)

### Optional providers
Select Tavily only after revoking previously exposed credentials. Export a newly issued `TAVILY_API_KEY` and `VERITAS_HOSTED=1` in the process environment. Search queries then leave the machine. The adapter sends basic search requests and accepts a start date through the API. For Gemini query planning, set a newly issued `GOOGLE_API_KEY` and an available `GEMINI_MODEL` plus the hosted opt-in. For local Ollama, serve a model on loopback port 11434 and set `OLLAMA_MODEL`. The configuration template is [.env.example](.env.example). To load your own file explicitly, run `uv run --env-file .env python main.py`.

Live extraction requires an exact hostname in `VERITAS_FETCH_HOSTS` and operator review of access permissions. Requests use checked public IPv4 addresses, TLS, robots checks and bounded reads. Redirects and compressed responses are rejected. A local Qwen2.5 0.5B Ollama pilot produced usable query plans on 6/7 attempts. Both local Ollama planning and offline planning produced four complete answers on the same seven cases. The pilot used recorded sources and extractive reporting. Live-web retrieval with a hosted search or model provider remains unverified. [Pilot results](docs/audit-data/live.json)

### API and container
Interactive API schemas are available at [local API docs](http://127.0.0.1:8000/docs). Create with `POST /sessions`, inspect with `GET /sessions/{id}/plan`, approve with `PUT /sessions/{id}/plan` and start or resume with `POST /sessions/{id}/execute`. Poll the session for progress. Inspect `sources`, `evidence`, `claims`, `disputes` or `report` beneath the session URL. Use `POST .../cancel`, `GET .../export/{md|json|html}` or `DELETE /sessions/{id}`.

```bash
docker build -t veritas-local .
docker run --rm -p 127.0.0.1:8000:8000 -v veritas-data:/data veritas-local
```

Use one worker on a trusted machine. This is a supervised local application with plaintext SQLite storage. Local tests and the Docker smoke test passed. GitHub Actions passed on the release-preparation branch. [Verified hosted run](https://github.com/Apshaxma/deep_research_ai/actions/runs/46939125889). [Workflow](.github/workflows/ci.yml) · [Security review](docs/SECURITY_REVIEW.md)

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

Codex substantially assisted the implementation, tests, labels, measurements and documentation. The repository owner retains responsibility for review and presentation. The owner confirmed publication rights for the assignment PDF and historical assignment material, including in Git history. The owner confirmed both key revocations, both usage and billing reviews, and deployment/CI checks with replacement of any reused credentials. The branch is open for review in [draft PR #1](https://github.com/Apshaxma/deep_research_ai/pull/1). The historical README asserted MIT licensing, but this tree contains no license file or confirmed MIT grant. [AI assistance disclosure](docs/AI_ASSISTANCE.md)
