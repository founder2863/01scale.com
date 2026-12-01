# DocFlow V1 — Metrics

> **Proposal.** Drafted by Claude on 1 Dec 2026, awaiting Nikhil's approval (01SCALE-V1-E0-27 AC4).
>
> Every number is an aggregate count or rate across all users; no user's documents, values or personal data are shown (Nikhil's rule). Generated from `scripts/site/metrics.py` by `npm run site:data`; do not edit by hand.

## North star

A north-star metric is the one number that best captures the value customers get from the product. If it grows, the product is succeeding; every other metric is an input that explains why it moved.

**Paid documents delivered per week:** Invoices a person uploaded, reviewed, paid for and received as JSON and CSV, by download or email.

- **Target:** 20 in the first two weeks of private beta; 100 in the first month after public launch (Proposal).
- **Built by:** `DOCFLOW-V1-E5-13`, `DOCFLOW-V1-E12-07`.

**Why this one:**

- **It counts value, not activity.** Sign-ups and uploads can grow while the product fails; a paid delivery means the person got what they came for.
- **It needs every service to work.** One document counts only if Identity, Upload, Extraction, Review, Payment and Delivery all succeeded, so a drop points to a broken step.
- **It includes trust.** People pay only for results they believe, so extraction quality shows up in it.
- **It can be counted without anyone's data.** It is a count of documents, never their contents.

Based on: [North Star Framework](https://amplitude.com/books/north-star/about-north-star-framework).

## App metrics

### Funnel

Based on: [Funnel conversion](https://amplitude.com/books/north-star/defining-your-North-Star).

| ID | Metric | Definition | Target | Target from | Built by |
|---|---|---|---|---|---|
| D1 | Funnel conversion | Signed up → uploaded → extracted → reviewed → paid → delivered: the share reaching each step from the one before, within 7 days. | Set per step on each service below | Proposal | `DOCFLOW-V1-E5-13`, `DOCFLOW-V1-E12-07` |
| D2 | Time to first result | From a person's first upload to their first reviewed document, median. | Under 5 minutes | Proposal | `DOCFLOW-V1-E5-13` |

## Service metrics

Each service DocFlow is built on owns its metrics; DocFlow's page shows them all. Each service's own file:

- [Identity](../../../services/identity/v1/METRICS.md)
- [Upload](../../../services/upload/v1/METRICS.md)
- [LLM Extraction](../../../services/extraction/v1/METRICS.md)
- [Human Review](../../../services/review/v1/METRICS.md)
- [Payment](../../../services/payment/v1/METRICS.md)
- [Delivery](../../../services/delivery/v1/METRICS.md)

## New stories these metrics need

- `DOCFLOW-V1-E5-13` Status history for the funnel and the north star: DocFlow records every status change, so D1, D2 and the north star can be counted.
- `EXTRACTION-V1-E3-18` Recognise documents that are not invoices: Measures E1, and stops people paying for fields read from a document that is not an invoice.
- `EXTRACTION-V1-E3-19` Field-level and straight-through evals: Adds E2, E3, E5 and E6 to the eval report.

## Questions for Nikhil

1. Is paid documents delivered per week the right north star, or would you rather count paying people?
2. Are the proposed targets the right bar for a demo?
3. Straight-through accuracy: 99.5% (gated) with the count of wrong fields shown, or 100%? On a 30-invoice holdout (about 500 fields), one wrong field gives 99.8%, so 100% would turn the release on a single value.
4. Should the new quality metrics (E1 to E3, E5, E6) gate releases in EVALS.md, or be tracked only?
