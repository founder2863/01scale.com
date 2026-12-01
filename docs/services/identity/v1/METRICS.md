# Identity V1 — Metrics

> **Approved.** Drafted by Claude and approved by Nikhil on 1 Dec 2026 (01SCALE-V1-E0-27 AC4).
>
> Every number is an aggregate count or rate across all users; no user's documents, values or personal data are shown (Nikhil's rule). Generated from `scripts/site/metrics.py` by `npm run site:data`; do not edit by hand.

What Identity is measured by, whichever app uses it. Health (H1 to H3) applies to every service.

### Usage

Based on: [Funnel conversion](https://amplitude.com/books/north-star/defining-your-North-Star).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| I1 | Sign-up completion rate | Of sign-ups started, % that end with an account. | 80% or more | Nikhil, 1 Dec 2026 | `DOCFLOW-V1-E12-07` |
| I2 | Sign-in success rate | Of sign-ins started, % that succeed. | 95% or more | Nikhil, 1 Dec 2026 | `DOCFLOW-V1-E12-07` |

### Service health

Based on: [SRE golden signals and SLOs](https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| H1 | Availability | Share of minutes in which `/api/health` answers and requests succeed. | 99.5% per month | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H2 | Error rate | Share of requests answered with a server error (5xx). | Under 1% of requests | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |
| H3 | Response time | API response time, 95th percentile. | p95 under 500 ms | Nikhil, 1 Dec 2026 | `CORE-V1-E0-25` |

