# Independent evaluation

The original developer experiment was replayed against a clean export of the submitted commit. All 162 per-case records matched for counts, findings and source selections after excluding timing. Each configuration used zero LLM calls. The sequential proxy uses one query, retains up to three first sentences and never generates a citation. B and C can issue multiple queries, extract multiple sentences and assign IDs. This compares entire workflows with unequal capabilities. It cannot isolate a LangGraph effect or establish an improvement over historical Gemini. [Reproduced totals](audit-data/reproduction.json)

| Final set · 26 cases each | A proxy | Submitted B | Submitted C | Repaired B | Repaired C |
|---|---:|---:|---:|---:|---:|
| Required evidence | 16/26 | 26/26 | 26/26 | 26/26 | 26/26 |
| Validly cited findings | 0/74 | 32/32 | 32/32 | 27/27 | 27/27 |
| Gold-supported findings | 16/74 | 28/32 | 28/32 | 26/27 | 26/27 |
| Unsupported rate | 78.4% | 12.5% | 12.5% | 3.7% | 3.7% |
| Correct abstentions | 1/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| Positive conflict cases flagged | 0/2 | 2/2 | 2/2 | 2/2 | 2/2 |
| Search requests | 26 | 30 | 34 | 30 | 34 |

**Dataset independence.** Source keys, URLs and origin IDs are disjoint between development and final. One injection passage and one unanswerable question are identical across the splits. Replacing the event IDs and four simulated subject names with a placeholder maps all 26 final questions to templates present in development. Both splits use the same parent catalog snapshot. Direct comparison to raw GeoJSON verified every magnitude and depth label in the 38 lookup cases. A question often supplies the exact record ID; every rendered sentence repeats it. Selection uses token overlap, not a gold-answer lookup, but the representation makes retrieval unusually easy. Synthetic expected answers reflect authored scenarios. The two conflict cases and four abstentions provide little statistical resolution.

**Metric audit.** Precision/recall use source appearances across cases. Required coverage counts distinct expected source keys per case. Gold support requires the designated source and answer fragments with word boundaries; it does not test general entailment. Identical correct passages from two subquestions may count twice. A's zero means no findings carried citations; accuracy conditional on actually emitting a citation is undefined for A. B/C validity checks capture offsets and hash. A correct conflict case requires any flagged group in the original scorer, even if it flags the wrong pair. Complete coverage permits extra wrong findings. Failures count provider error presence and do not represent an external availability estimate.

## Frozen challenge

Commit `159476c` froze 16 questions, 12 new records, expected passages, required conclusions and the retention rule. Three records derive from independent SQLite/gzip measurements and nine are synthetic field notes. Opaque numeric source keys do not appear in the questions. No gold file enters retrieval. This is a small challenge with a common AI author for fixtures and scoring. It does not measure uncontrolled live-web research.

| Independent deterministic measurement | Submitted B | Repaired B |
|---|---:|---:|
| Required passages recovered | 8/21 | 8/21 |
| Gold-relevant findings | 8/16 | 8/12 |
| Findings with valid citations | 16/16 | 12/12 |
| Unsupported findings | 8/16 | 4/12 |
| Complete answers including appropriate abstentions | 4/16 | 7/16 |
| Correct abstentions | 2/3 | 2/3 |
| Correct conflict pair | 1/1 | 1/1 |
| False conflict flags on other cases | 2/15 | 1/15 |
| Searches / model calls | 18 / 0 | 18 / 0 |

The repaired run returned the requested page size and pressure. It still cited idle power for a peak-power question. It did not compute the byte savings or unit conversion, connect the pump register to its gauge, or recover the two-year change. Inspection of the five cases marked derived confirmed that neither system supplied their requested conclusions. A right quote is insufficient for a complete answer. [Questions and protocol](../fixtures/audit/PROTOCOL.md) · [Submitted case outputs](audit-data/submitted.json) · [Repaired case outputs](audit-data/repaired.json)

## Live local planner pilot

Ollama 0.40.10 ran locally with Qwen2.5 0.5B (model ID a8b0c5157701). Seven preselected challenge cases each triggered one real generation request, with no paid calls. Six validated query lists returned; one read timeout produced neither a report nor usage metadata. Across returned plans the provider reported 333 input and 217 output tokens. The median wall time across all seven attempts was 9.29 seconds (range 5.55–10.81). This includes planning and in-process report generation, not browser rendering, database writes or service/model download.

Among six completed runs, 5/7 findings matched required passages, 7/7 citations resolved and 2/7 findings were unsupported. Required evidence recovery was 5/7 among completed runs, or 5/8 including the timed-out case. Four of seven attempted questions received a complete answer. Both unanswerable questions were correctly declined and the single expected conflict was detected. Six completed runs made 15 recorded searches. On these same seven questions, the offline planner made nine searches, recovered the same 5/8 required passages, and also produced four complete answers. This pilot provides no measured quality gain from model planning. Actual model output consisted of query suggestions only. No live-web search, Gemini generation, model-written reports or semantic claim scoring was exercised. Token totals exclude the timed-out request. [Actual queries, per-attempt timing and token counts](audit-data/live.json)

## Timings
The submitted serial pass originally reported A/B/C median times of 0.24/30.16/19.88 ms and p95 times of 0.53/41.15/31.86 ms. Our serial reproduction gave 0.33/58.86/62.42 ms and 0.42/109.46/96.82 ms. A separate warmed test repeated the same six final cases under all six A/B/C order permutations, giving 36 observations per configuration. Medians were 0.44/56.26/66.70 ms; nearest-rank p95 values were 2.19/80.68/121.09 ms. Input loading and provider construction precede the timer. B and C construct and compile a graph on every call. The corpus loader caches parsed JSON, and OS scheduling and shared-host load can vary. Checkpoint writes, browser rendering, paid-model latency and network I/O are excluded. The fixed-order speed advantage did not repeat; these measurements cannot attribute the original gap to one cause. [Raw balanced observations](audit-data/timing.json)

---

# Submitted candidate · recorded research evaluation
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
