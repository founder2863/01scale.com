# LLM Extraction V1 — eval plan

Every LLM feature is measured against a fixed dataset with thresholds that block release. Eval IDs are referenced in the epics.

## How evals run
- **Command:** `npm run eval -- --set dev|holdout [--feature extract|judge|enrich|chat] [--record|--replay]`
- **Reports:** written to `evals/reports/<date>-<feature>-<prompt-version>.md`, with a summary table, the 10 worst cases, a count of failures by type, and the cases that newly fail or newly pass against the baseline (`EXTRACTION-V1-E0-61`).
- **When:** on demand; on PRs labelled `evals`; required on any PR that changes a prompt, model ID, schema or the confidence formula.
- **Gate:** a PR fails if any metric misses its threshold, drops more than 2 points from the baseline saved in `evals/baseline.json`, or (on `holdout`) a field that passed in the baseline now fails and went straight through (`EXTRACTION-V1-E0-61`).
- **Release rule:** tune on `dev`; the release decision uses `holdout`, which is never used for prompt tuning.
- **Versioning:** each report records the model ID, prompt version, schema version and dataset version.

## Datasets
| Set | Contents | Size |
|---|---|---|
| `invoices/dev` | Labelled invoices for tuning | 20 (grow to 60, `EXTRACTION-V1-E0-61`) |
| `invoices/holdout` | Labelled invoices for release decisions | 10 (grow to 40, `EXTRACTION-V1-E0-61`) |
| `invoices/batches` | Batches of 3–10 invoices (MVP2) | 5 batches |
| `enrichment` | Real public vendors with hand-verified metadata (MVP2) | 30 |
| `chat` | Scripted correction instructions with expected diffs (MVP2) | 40 |

**Sourcing:** synthetic invoices generated from templates (varied layouts, fonts, currencies) and public sample invoices with clear licences. Nothing in `evals/` comes from a user: the repository is public, and a user's data never leaves their account (Nikhil's decision on #41). Real users' corrections stay in Human Review's database (REVIEW-V1-E4-04); anything reported from them is an aggregate, never a value.

**Coverage required in each invoice set:** clean digital PDF; scanned or photographed (skewed, low light); multi-page line items; no tax; multiple taxes; non-USD currency; handwritten notes; credit note (negative totals); missing invoice number; dense line items (>25 rows); from `EXTRACTION-V1-E0-61`: text that tries to instruct the model (it must not change the output), a blank or image-only page, a password-protected PDF (fails with a reason), a language other than English, and more than 5 pages.

**Ground truth:** `<case>.json` in the invoice v1 schema, labelled by hand and checked by a second pass.

## Matching rules
- **Strings:** trimmed, case-insensitive, collapsed whitespace. Addresses use token overlap ≥ 0.9.
- **Numbers:** equal after parsing (±0.01).
- **Dates:** the same calendar date after ISO normalization.
- **Missing values:** "Not present" in ground truth matches only `null`. A made-up value counts as a hallucination.

---

## MVP1 metrics (extraction — E3, E4)
| ID | Metric | Definition | Threshold |
|---|---|---|---|
| EXT-1 | Schema validity | % of outputs that pass the zod/JSON Schema check without repair | 100% after one repair; ≥98% before repair |
| EXT-2 | Header field accuracy | % of header fields matching ground truth | ≥95% clean · ≥85% scanned |
| EXT-3 | Line item F1 | Matching rows by description + amount; F1 across rows | ≥0.90 |
| EXT-4 | Hallucination rate | % of non-null values whose `source_quote` isn't in the document text, or whose ground truth is "not present" | ≤1% |
| EXT-5 | Routing recall | % of wrong fields (vs ground truth) that were flagged for review | 100% (was ≥90%; follows from EXT-13, Nikhil, 1 Dec 2026) |
| EXT-6 | Flag rate | % of all fields flagged (review burden); the other side of the straight-through rate (at most 20% flagged = at least 80% straight through) | ≤20% (was ≤25%; Nikhil, 1 Dec 2026) |
| EXT-7 | Latency | Extraction time per document, p95 (≤5 pages) | ≤60 s |
| EXT-8 | Cost | Mean LLM cost per document | ≤$0.10 |
| EXT-9 | Calibration (tracked, not gating) | Expected calibration error of final confidence | ≤0.10 target |
| EXT-10 | Document type precision, recall and F1 (`EXTRACTION-V1-E3-18`) | Invoice or not, across the invoice sets and `not-invoices` | ≥0.98 each |
| EXT-11 | Field precision, recall and F1 (`EXTRACTION-V1-E3-19`) | Of non-empty values returned, % correct; of values present, % returned correctly; overall and per field | F1 ≥0.96 |
| EXT-12 | Document-level accuracy (`EXTRACTION-V1-E3-19`) | % of documents with every field correct | ≥80% |
| EXT-13 | Straight-through accuracy (`EXTRACTION-V1-E3-19`) | Of fields not flagged, % correct; the report also shows how many were wrong | 100%: no wrong field goes straight through |
| EXT-14 | Flag precision (tracked, not gating) (`EXTRACTION-V1-E3-19`) | Of fields flagged, % that were wrong | Tracked |

**Why EXT-5 and EXT-6 come as a pair:** flagging everything gives perfect recall and a useless product. Tune the threshold so both hold, and plot the trade-off curve in the report.

**The release rule for review routing (Nikhil, 1 Dec 2026):** only fields extracted with very high confidence go straight through; every other field goes to a person. At the start a person reviews at most 20% of the fields, so at least 80% must be extracted with high confidence (EXT-6), and every one of those must be correct (EXT-13, 100%): a mistake cannot go straight through, so any field the model is not sure of goes to a person. 100% straight-through accuracy is the same as flagging every wrong field, so routing recall (EXT-5) is 100% too. Tune the prompt and the confidence threshold on `dev` until both hold together; if no threshold meets both on `holdout`, the release is blocked. The report plots straight-through rate against straight-through accuracy at every threshold from 0.50 to 0.95, so the threshold is read from the curve. EXT-10 to EXT-13 gate like the others from the release that builds them.

**What a 100% gate can prove:** on the holdout (30 invoices, about 400 fields straight through) zero mistakes shows the true error rate is most likely below about 0.75% (the rule of three: 3 ÷ 400), not that it is zero. So the holdout grows beyond 30 cases, and production is watched too: any field a reviewer changes that was not flagged (Human Review's missed flags, metric R4) triggers a review of the threshold.

### Questions over my documents (RAG) — EXTRACTION-V1-E3-06
Dataset `rag`: questions written over the synthetic invoices, each with the passages that answer it and the expected answer; a third are unanswerable from the documents.

| ID | Metric | Definition | Threshold |
|---|---|---|---|
| RAG-1 | Retrieval recall | % of questions where an answering passage is in the top 5 retrieved | ≥90% |
| RAG-2 | Faithfulness | % of answer statements supported by a cited quote found in the retrieved text | ≥98% |
| RAG-3 | Refusal on unanswerable | % of unanswerable questions answered "not found" instead of a guess | ≥95% |
| RAG-4 | Latency and cost | p95 time and mean cost per question | ≤8 s · ≤$0.02 |

---

## Production monitoring (after launch)
- **Human correction rate:** per field, weekly. A rise of more than 5 points from the previous week triggers a review.
- **Judge–human agreement:** from `/admin/quality`, weekly.
- **Cost and latency:** per job, with alerts at 2× the threshold.
- **Data flywheel (patterns, never values; `EXTRACTION-V1-E0-61`):** each month the admin reads Human Review's aggregate missed flags (R4) and the correction rate per field, writes a one-line pattern for each recurring mistake (for example "due date wrong on two-column layouts") and adds a synthetic invoice with that pattern to `dev`. No value, document or correction from a user enters `evals/` (decision on #41). `holdout` gets only new synthetic cases that were never used for tuning.
