# LLM Extraction V1 — Metrics

> **Approved.** Drafted by Claude and approved by Nikhil on 1 Dec 2026 (01SCALE-V1-E0-27 AC4).
>
> Every number is an aggregate count or rate across all users; no user's documents, values or personal data are shown (Nikhil's rule). Generated from `scripts/site/metrics.py` by `npm run site:data`; do not edit by hand.

What LLM Extraction is measured by, whichever app uses it. Health (H1 to H3) applies to every service.

### Document level

Based on: [Document-processing accuracy](https://docs.uipath.com/ixp/automation-cloud/latest/user-guide/evaluating-model-performance).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| E1 | Document type precision, recall and F1 | Does it tell invoices from other documents? Precision: of documents it calls invoices, the share that really are. Recall: of real invoices, the share it catches. F1: one score that combines the two. | 0.98 or more each; blocks the release | EVALS.md EXT-10 | `EXTRACTION-V1-E3-18` |
| E2 | Document-level accuracy | Of documents, % with every field correct. | 80% or more; blocks the release | EVALS.md EXT-12 | `EXTRACTION-V1-E3-19` |

### Field level

Based on: [Document-processing accuracy](https://docs.uipath.com/ixp/automation-cloud/latest/user-guide/evaluating-model-performance).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| E3 | Field precision, recall and F1 | Of non-empty values returned, % correct (precision); of values in the document, % returned correctly (recall); overall and per field. | F1 0.96 or more; blocks the release | EVALS.md EXT-11 | `EXTRACTION-V1-E3-19` |
| E4 | Hallucination rate | Values whose quote is not in the document, or that are not in the document at all. | 1% or less | EVALS.md EXT-4 | `EXTRACTION-V1-E0-04` |

### Confidence and review routing

Based on: [Straight-through processing](https://arxiv.org/pdf/2609.20110); [Expected calibration error](https://arxiv.org/pdf/2311.08298).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| E5 | Straight-through rate | Of fields, % above the confidence threshold, so not flagged for review. | 80% or more (at most 20% of fields to a person); blocks the release | EVALS.md EXT-6 | `EXTRACTION-V1-E3-19` |
| E6 | Straight-through accuracy | Of fields not flagged, % correct, with the number of wrong ones shown. | 100%: no wrong field goes straight through; blocks the release | EVALS.md EXT-13 | `EXTRACTION-V1-E3-19` |
| E7 | Flag recall | Of wrong fields, % that were flagged. | 100%; blocks the release | EVALS.md EXT-5 | `EXTRACTION-V1-E0-04` |
| E8 | Calibration error | Expected calibration error of the final confidence. | 0.10 or less, tracked | EVALS.md EXT-9 | `EXTRACTION-V1-E0-04` |

### Speed, reliability and cost

Based on: [SRE golden signals and SLOs](https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| E9 | Extraction failure rate | Of jobs, % that end failed. | Under 2% | DocFlow PRD §13 | `EXTRACTION-V1-E3-05` |
| E10 | Extraction time | Time per document of 5 pages or fewer, 95th percentile. | 60 s or less | DocFlow PRD §12, EXT-7 | `EXTRACTION-V1-E3-05` |
| E11 | LLM cost per document | Mean model cost per document. | $0.10 or less | DocFlow PRD §12, EXT-8 | `EXTRACTION-V1-E3-05` |

### Service health

Based on: [SRE golden signals and SLOs](https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| H1 | Availability | Share of minutes in which `/api/health` answers and requests succeed. | 99.5% per month | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H2 | Error rate | Share of requests answered with a server error (5xx). | Under 1% of requests | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H3 | Response time | API response time, 95th percentile. | p95 under 500 ms | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |

