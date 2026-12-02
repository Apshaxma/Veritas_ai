# Architecture
One FastAPI process serves a static browser workspace and one active research job. The operator can have several saved sessions. The planning request validates a Pydantic budget, optionally asks one model for query suggestions, then persists the editable draft. Approval is a separate write. The workflow uses LangGraph for execution and conditional routing. SQLite holds one atomic JSON checkpoint per session.

```mermaid
flowchart TD
    Q[Question and budget] --> P[Draft plan]
    P --> A[Edit and approve]
    A --> V[Validate input and load approved plan]
    V --> S[Search bounded query batch]
    S --> D[Deduplicate URLs]
    D --> R[Retrieve eligible content]
    R --> T[Assess sources]
    T --> E[Extract exact evidence spans]
    E --> G{Missing evidence and budget left?}
    G -->|Yes, at most once| F[Form follow-up queries]
    F --> S
    G -->|No| C[Verify claims]
    C --> X[Group numerical conflicts]
    X --> Y[Synthesize report]
    Y --> I[Validate citations]
    I --> Z[Complete or partial]
```

| Component | Responsibility |
|---|---|
| `schema.py`, `models.py` | Plan validation, operator budget, offline planner, schema-constrained Gemini or Ollama query suggestions |
| `engine.py` | Typed state, graph construction, conditional edge, monotonic timers, query reservations |
| `search.py`, `retrieval.py` | Provider protocol, recorded ranking, optional Tavily adapter, pinned-address HTTPS and HTML extraction |
| `ledger.py`, `export.py` | Source assessment, content grouping, span validation, disputed measurements and report rendering |
| `store.py`, `app.py` | SQLite snapshots, lifecycle, polling, API and application entry point |
| `scripts/evaluate.py` | Runs the three predefined configurations on separate partitions |

### Recovery semantics
A checkpoint contains the plan, consumed queries, cached results, records, metrics and next node. Each completed node replaces the session snapshot in one SQLite transaction. Search attempts are reserved before parallel dispatch. A crash inside a search can consume budget without preserving its response. Recovery continues from the last durable boundary and avoids a second charge for those queries. A page fetch can repeat after an interrupted retrieval node. Startup marks running sessions interrupted. Resume requires an operator action. Deletion and a second execution are rejected during active work.

### Execution limits
One active graph, 1–8 searches, 1–12 sources, 0–1 follow-up rounds, 45 seconds of graph execution, 32 LangGraph steps, 32 passages, 500 characters per excerpt, 12,000 characters per captured page and 512,000 bytes per HTTP response. Each permitted page fetch includes a robots check. The model sees only the question during planning, with one call, a 400-character objective and a 200-token output cap. Token totals depend on provider metadata. Planning and graph time are separate. Failed or interrupted work between checkpoints can undercount elapsed time. Retries for provider search/model calls are disabled. The logged latency in the evaluation includes graph construction.

### Interfaces checked
The implementation uses StateGraph, explicit edges, conditional routing and asynchronous invocation. Tavily receives a basic search payload. Gemini and Ollama return validated query arrays. Compatibility of the hosted service with a particular operator key/model is unverified. [LangGraph](https://docs.langchain.com/oss/python/langgraph/graph-api) · [Tavily](https://docs.tavily.com/documentation/api-reference/endpoint/search) · [Google Gen AI](https://googleapis.github.io/python-genai/) · [Ollama](https://docs.ollama.com/capabilities/structured-outputs)
