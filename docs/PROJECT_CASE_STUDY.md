# Case study
The original application could draft an answer from search results, but a reader could not trace a sentence to a stored passage. This cycle focused on making that path inspectable and measuring whether it answers the question.

The design trades fluent open-ended generation for exact, reproducible evidence. A model can propose bounded queries before approval. It cannot assign evidence IDs, manufacture reference URLs or issue tools in response to retrieved text. SQLite stores the approved plan alongside captured evidence, operational counters and report.

The final experiment recovered 26/26 required items with structured research, up from 16/26 for the sequential proxy. The important failure was a correct quotation about the wrong field. Four of 32 structured claims failed the answer-key check despite perfect span fidelity. One additional round consumed extra searches without improving recovery. The retained configuration keeps the loop available but disabled by default.

### Portfolio bullets
- Implemented a local-first LangGraph and FastAPI research workflow with SQLite checkpoints, editable plans, bounded search and claim-to-source citation validation.
- Evaluated three offline configurations across 54 frozen research cases, recovering 26/26 required evidence items on the final set versus 16/26 for a sequential extractive proxy.
- Verified citation integrity for 32/32 final-set claims, separately measured 28/32 gold-supported findings, and validated the backend with 28 passing tests and 94% line coverage.

See AI_ASSISTANCE.md for authorship and review context.
