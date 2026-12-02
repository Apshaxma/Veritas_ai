# Intake audit · 19/100
Reviewed commit `09c66f941872ac10cb9a9d220fd0c9ee8eab0264`. Inspect the five tracked paths with `git ls-tree -r --name-only 09c66f9`. Viewing the original Python blob can expose credentials. The assessment uses static evidence. Historical hosted service performance was not measured.

| Dimension | Points | Observation |
|---|---:|---|
| Core functionality | 5/15 | Three real graph nodes connect search, summary and drafting. No planning, branching or evidence schema. |
| Architecture | 4/15 | Dataclass state and a separate UI. Providers initialise at import. The Gemini model is fixed. |
| Technical depth | 3/15 | Search results are stringified wholesale. No retrieval, source comparison, citation validation or contradiction checks. |
| Testing | 0/15 | No tests or fixtures in the tree. |
| Evaluation | 0/10 | No benchmark, gold labels, latency measurements or comparison. |
| Security | 0/10 | Two hardcoded provider secrets override the environment. No secret-management boundaries or audit. |
| Documentation | 4/10 | README and three-page explanation describe the design. The README promises cited reports and per-source summaries. Neither the prompts nor the graph enforce them. |
| Deployment | 1/5 | Streamlit deployment referenced. Dependencies are unpinned, Streamlit is omitted and no CI manifest is tracked. |
| Experience | 2/5 | A question box, spinner and answer. No plan approval, source inspection, cancellation or session history. |

`main.py` uses the older `google.generativeai`, `LLMChain` and chain `run` interfaces. Its search result count is limited, but the graph lacks request timeouts, token limits and explicit cost controls. `app.py` loads dotenv without a corresponding safe example. The README points to a Streamlit app. Remote deployment secrets and ownership were unavailable for inspection.

The PDF identifies an April 2025 qualifying assignment and its author. Its presence establishes provenance, not redistribution permission. The README asserted MIT licensing. The tracked tree contains no LICENSE. Retain the historical material locally pending owner review.
