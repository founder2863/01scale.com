# Human Review V1 — Metrics

> **Approved.** Drafted by Claude and approved by Nikhil on 1 Dec 2026 (01SCALE-V1-E0-27 AC4).
>
> Every number is an aggregate count or rate across all users; no user's documents, values or personal data are shown (Nikhil's rule). Generated from `scripts/site/metrics.py` by `npm run site:data`; do not edit by hand.

What Human Review is measured by, whichever app uses it. Health (H1 to H3) applies to every service.

### Usage

Based on: [Funnel conversion](https://amplitude.com/books/north-star/defining-your-North-Star).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| R1 | Review completion rate | Of review tasks created, % completed. | 80% or more | Nikhil, 1 Dec 2026 | `DOCFLOW-V1-E12-07` |
| R2 | Time to complete a review | From opening a task to completing it, median. | Under 2 minutes | Nikhil, 1 Dec 2026 | `DOCFLOW-V1-E12-07` |

### Quality in production

Based on: [Document-processing accuracy](https://docs.uipath.com/ixp/automation-cloud/latest/user-guide/evaluating-model-performance); [Straight-through processing](https://arxiv.org/pdf/2609.20110).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| R3 | Correction rate per field | Of fields reviewed, % a person changed, per field, weekly. | A rise of more than 5 points in a week triggers a review | Extraction EVALS.md, production monitoring | `REVIEW-V1-E4-04` |
| R4 | Missed flags | Of fields a person changed, % that had not been flagged: the production check on straight-through accuracy (E6). | None: any one triggers a review of the threshold | Mirrors EVALS.md EXT-13 | `REVIEW-V1-E4-04` |

### Service health

Based on: [SRE golden signals and SLOs](https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| H1 | Availability | Share of minutes in which `/api/health` answers and requests succeed. | 99.5% per month | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H2 | Error rate | Share of requests answered with a server error (5xx). | Under 1% of requests | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H3 | Response time | API response time, 95th percentile. | p95 under 500 ms | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |

