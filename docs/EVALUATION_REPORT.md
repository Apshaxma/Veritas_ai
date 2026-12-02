# Recorded research evaluation
**Decision:** retain B. C recovered the same required evidence and produced the same four unsupported final findings while requiring four additional searches. No model-based verifier was introduced.

Frozen commit `c6689b6` contains 28 development and 26 final questions, a captured USGS catalog, simulated technical notes, expected source keys and required answer fragments. The configurations share the retrieval implementation, per-split corpus and zero model calls. Development and final contain different event IDs and synthetic subjects. Thirty-eight of 54 cases are paired magnitude and depth lookups. Cases within a subject are correlated. There is no basis for generalizing these percentages to arbitrary web research.

A runs one lexical search, takes the first sentence from each of up to three results and drafts uncited findings. It approximates the original search–summarise–draft shape using deterministic operations. It measures a reproducible sequential proxy. Historical Gemini generation was never invoked. B uses the approved plan, exact spans and citation validation. C adds one conditional follow-up. The predetermined selection rule is in UPGRADE_PLAN.md.

| Final set · 26 cases each | A · sequential proxy | B · structured | C · follow-up |
|---|---:|---:|---:|
| Relevant source recall | 26/26 | 26/26 | 26/26 |
| Source precision | 26/121 | 26/122 | 26/122 |
| Duplicate source appearances | 4/121 | 4/122 | 4/122 |
| Required evidence covered | 16/26 | 26/26 | 26/26 |
| Claims matching source and answer key | 16/74 | 28/32 | 28/32 |
| Claims carrying a valid citation | 0/74 | 32/32 | 32/32 |
| Gold-supported citations / citations emitted | N/A (0 emitted) | 28/32 | 28/32 |
| Unsupported findings | 58/74 | 4/32 | 4/32 |
| Cases with complete required coverage or correct abstention | 13/26 | 26/26 | 26/26 |
| Correct abstentions | 1/4 | 4/4 | 4/4 |
| Conflict cases flagged | 0/2 | 2/2 | 2/2 |
| False conflict flags | 0/24 | 0/24 | 0/24 |
| Search calls / model calls | 26 / 0 | 30 / 0 | 34 / 0 |
| Median / p95 latency, ms | 0.24 / 0.53 | 30.16 / 41.15 | 19.88 / 31.86 |
| Runs returning / runs with provider failure | 26/26 · 0 | 26/26 · 0 | 26/26 · 0 |

| Development · 28 cases each | A | B | C |
|---|---:|---:|---:|
| Gold-matching claims | 17/80 | 30/34 | 30/34 |
| Required evidence covered | 17/28 | 28/28 | 28/28 |
| Validly cited findings | 0/80 | 34/34 | 34/34 |
| Correct abstentions / conflict detections | 1/4 · 0/2 | 4/4 · 2/2 | 4/4 · 2/2 |
| Search calls | 28 | 32 | 36 |

### Reading the metrics
A required item is a source key paired with answer fragments. Correctness requires a matching key and the required fragments in the finding. Exact capture is checked separately. Repeated findings can each count as correct while covering one required source only once. Recall and precision are micro-aggregated over case/source appearances. Completeness does not penalize additional irrelevant findings. The program treats new contradictions as a detection per case, without measuring pairwise accuracy. The recorded benchmark consumes zero provider tokens and incurs no hosted API charges. Local compute cost was not estimated.

**Failure trace.** For the final two-event magnitude comparison, B emitted both required magnitudes and a third passage giving depth 210 km. The depth passage had a valid source hash, ID and character offsets. It failed the required field for that event. The other three excess findings concern the wrong subject or archived batch latency. The result supports retaining attribution checks and investing future review in entity, metric and time alignment.

### Reproduce and inspect
Run `uv run --frozen python -m scripts.evaluate` from the root. The script writes every question, expected source, finding, count and duration to `fixtures/results.json`. Compare the counts and inspect sources in `fixtures/corpus.json`. Open the raw GeoJSON to check the original USGS values. Latency uses one serial pass per configuration with a monotonic clock and nearest-rank p95. It includes graph construction, excludes browser rendering, SQLite checkpoint writes, deployment and live network time, and is sensitive to cache and host load. The lower observed C latency does not demonstrate that extra searches improve speed.
