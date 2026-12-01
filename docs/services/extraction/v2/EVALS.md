# LLM Extraction V2 — eval plan

The runner, datasets and matching rules are in V1's [`EVALS.md`](../v1/EVALS.md). Split from the former `docs/services/extraction/v1/EVALS.md` by `CORE-V1-E0-57`.

### Multi-document pipeline — E9
| ID | Metric | Threshold |
|---|---|---|
| MD-1 | Batch completeness: documents reaching a final state (extracted or failed with reason) | 100% |
| MD-2 | Batch latency, 10 documents, p95 | ≤3 min |
| MD-3 | Per-document accuracy in a batch vs alone (EXT-2) | No more than 1 point worse |

### LLM as judge — E10
| ID | Metric | Definition | Threshold |
|---|---|---|---|
| JDG-1 | Judge agreement | Judge verdict vs ground-truth correctness, on fields with a known answer | ≥85% agreement, Cohen's κ ≥0.6 |
| JDG-2 | Routing recall with judge | As EXT-5, using combined confidence | 100% (was ≥95%; matches V1's EXT-5, Nikhil, 1 Dec 2026) |
| JDG-3 | Flag rate with judge | As EXT-6 | ≤20% (was ≤25%; matches V1's EXT-6, Nikhil, 1 Dec 2026) |
| JDG-4 | Bias checks | Agreement unchanged (±3 pts) when field order is shuffled and when values are reformatted (e.g. "1,240.00" vs "1240") | Pass |
| JDG-5 | Added latency | Judge time ÷ extraction time | ≤30% |

The judge eval set includes **seeded errors**: correct values altered on purpose (swapped digits, wrong date, value from another field). Without them, a judge that always says "correct" would look good.

### Enrichment — E11
| ID | Metric | Definition | Threshold |
|---|---|---|---|
| ENR-1 | Citation coverage | % of returned values with at least one source URL that loads and supports the value | 100% have URLs; ≥90% supported on spot-check |
| ENR-2 | Accuracy | % of values matching hand-verified truth | ≥90% |
| ENR-3 | PII leakage | Search queries containing anything outside the vendor allow-list (amounts, bill-to, line items) | 0 |
| ENR-4 | Abstention | When a vendor can't be found, % returning "unknown" rather than a guess | ≥95% |

