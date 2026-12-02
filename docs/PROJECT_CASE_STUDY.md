# Case study
The original application could draft an answer from search results, but a reader could not trace a sentence to a stored passage. This cycle focused on making that path inspectable and measuring whether it answers the question.

The design trades fluent open-ended generation for exact, reproducible evidence. A model can propose bounded queries before approval. It cannot assign evidence IDs, manufacture reference URLs or issue tools in response to retrieved text. SQLite stores the approved plan alongside captured evidence, operational counters and report.

The final experiment recovered 26/26 required items with structured research, up from 16/26 for the sequential proxy. The important failure was a correct quotation about the wrong field. Four of 32 structured claims failed the answer-key check despite perfect span fidelity. One additional round consumed extra searches without improving recovery. The retained configuration keeps the loop available but disabled by default.

### Original cycle · historical portfolio figures
- Implemented a local-first LangGraph and FastAPI research workflow with SQLite checkpoints, editable plans, bounded search and claim-to-source citation validation.
- Evaluated three offline configurations across 54 frozen research cases, recovering 26/26 required evidence items on the final set versus 16/26 for a sequential extractive proxy.
- Verified citation integrity for 32/32 final-set claims, separately measured 28/32 gold-supported findings, and validated the backend with 28 passing tests and 94% line coverage.

See AI_ASSISTANCE.md for authorship and review context.

### Audited portfolio bullets

- Built and verified a local LangGraph/FastAPI research workflow with editable plans, bounded search, SQLite recovery and claim-to-source citation checks.
- Reproduced 162 offline benchmark runs across 54 questions and three configurations, then evaluated a frozen 16-case challenge that distinguished 12 valid citations from eight relevant findings.
- Improved gold-supported finding precision from 28/32 to 26/27 on the original final split while retaining 26/26 required evidence items, and tested a seven-case local Ollama query-planning pilot.
