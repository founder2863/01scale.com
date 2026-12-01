# DocFlow V1 — Metrics (draft)

> **Proposal, not approved.** Drafted by Claude for story `01SCALE-V1-E0-27` (AC4: the choice of metrics and targets is Nikhil's). Nothing here is final until Nikhil approves it; the product page keeps showing "Coming Soon..." until then.
>
> Sources: DocFlow PRD §12 and §13 (`PRD.md`), Extraction's eval thresholds (`docs/services/extraction/v1/EVALS.md`), Monitoring (`CORE-V1-E0-25`), DocFlow's data model (`DATA-MODEL.md`). A target marked **new** is not in any of these and is my proposal.
>
> Every number is an aggregate count or rate across all users. No user's documents, field values or personal data appear here or on the page (Nikhil's rule).

## 1. North-star metric

**Documents delivered paid: invoices that a user reviewed, paid for and received as JSON + CSV, per week.**

Why this one: it is the only point where DocFlow has done its whole job. It needs every service to work (Upload, Extraction, Review, Payment, Delivery), it needs the user to trust the results enough to pay, and it counts value delivered, not activity. Sign-ups or uploads alone can grow while the product fails.

| Target | Value |
|---|---|
| Private beta, first two weeks | **new:** 20 documents delivered paid (test mode) |
| Public, first month | **new:** 100 documents delivered paid |

These are guesses for a portfolio demo with invited users; they set a bar, not a forecast.

## 2. Input metrics: the funnel

One step per stage of the journey. Each rate is the share of the previous step that reaches the next within 7 days.

| # | Step | Counted when | Target conversion | Source |
|---|---|---|---|---|
| 1 | Signed up | Account created | — | Identity |
| 2 | Uploaded | First file accepted (`uploaded`) | **new:** ≥ 70% of sign-ups | DocFlow |
| 3 | Extracted | Extraction finished (`needs_review`) | ≥ 98% of uploads (PRD §13: failure rate under 2%) | DocFlow |
| 4 | Reviewed | Review completed (`reviewed`) | **new:** ≥ 80% of extracted | DocFlow |
| 5 | Paid | Payment confirmed (`paid`) | **new:** ≥ 40% of reviewed | DocFlow / Payment |
| 6 | Delivered | JSON or CSV downloaded, or email sent | **new:** ≥ 95% of paid | Delivery |

Two supporting measures that explain the funnel:
- **Time to first result:** sign-up to first `reviewed` document, median. **new:** under 5 minutes.
- **Review burden:** share of fields flagged for review. ≤ 25% (EXT-6), because a long review is where people drop off between steps 3 and 4.

## 3. Quality

From the evals before launch (on the labelled sets in `evals/datasets/`), and from production after it (where the human's corrected value stands in for ground truth). Three levels: the document, the field, and the confidence score that decides which fields a human checks.

### 3a. Document level: is it the right type?

| Metric | Definition | Target | Source |
|---|---|---|---|
| Document type precision | Of documents accepted as invoices, % that are invoices | **new:** ≥ 98% | **needs a new eval** |
| Document type recall | Of invoices uploaded, % accepted as invoices | **new:** ≥ 98% | **needs a new eval** |
| Document type F1 | Harmonic mean of the two | **new:** ≥ 0.98 | **needs a new eval** |

V1 handles invoices only (PRD §3), so this is a two-class check: invoice or not. Today nothing in Extraction's design decides that, and the eval sets hold only invoices. Measuring it needs an Extraction story (a "not an invoice" outcome, plus non-invoice cases in the datasets). When later versions add document types, it becomes per-type precision, recall and F1 with a confusion matrix.

### 3b. Field level: was each value extracted correctly?

Counted per field across all documents, with the matching rules in Extraction's `EVALS.md` (strings normalized, numbers ±0.01, dates as ISO).

| Metric | Definition | Target | Source |
|---|---|---|---|
| Field precision | Of non-empty values returned, % correct | **new:** ≥ 97% | **new eval** (EXT-2 and EXT-4 cover parts of it) |
| Field recall | Of values present in the document, % returned correctly | **new:** ≥ 95% | **new eval** |
| Field F1 | Harmonic mean of the two | **new:** ≥ 0.96 | **new eval** |
| Header field accuracy | % of header fields matching ground truth | ≥ 95% clean · ≥ 85% scanned | EXT-2 |
| Line item F1 | Rows matched by description + amount | ≥ 0.90 | EXT-3 |
| Hallucination rate | Values whose quote is not in the document | ≤ 1% | EXT-4 |

Shown per field (vendor name, total, due date…) as well as overall, because a 96% average can hide one field that is always wrong.

### 3c. Confidence: which fields go to a human?

Each field gets a confidence score; below the threshold it is flagged for review, above it is accepted without a flag. This splits fields into two groups, and each needs its own measure.

| Metric | Definition | Target | Source |
|---|---|---|---|
| Auto-accept rate | % of fields above the threshold (not flagged) | **new:** ≥ 90% | inverse of EXT-6 (flag rate ≤ 25% today) |
| Auto-accept accuracy | Of fields not flagged, % correct | **new:** ≥ 99.5% | **new eval** |
| Flag precision | Of fields flagged, % that were wrong | **new:** ≥ 30%, tracked | **new eval** |
| Flag recall | Of wrong fields, % that were flagged | ≥ 90% | EXT-5 |
| Calibration | Gap between stated confidence and actual accuracy | ≤ 0.10, tracked | EXT-9 |
| Accuracy-vs-coverage curve | Auto-accept rate against auto-accept accuracy at every threshold | Reported, not gated | EVALS.md asks for the EXT-5/EXT-6 curve |

**The target as proposed in review (90% of fields accepted at 100% accuracy, 10% to a human) and why the draft differs:**
- **100% is not measurable as a gate.** On a 30-invoice holdout (about 500 fields), one wrong field drops it to 99.8%, so the release would turn on one value. The draft proposes ≥ 99.5% and reports the count of wrong accepted fields.
- **It is stricter than the current thresholds.** EXT-5 allows up to 10% of wrong fields to go unflagged, and EXT-6 allows 25% of fields to be flagged. Reaching 90% accepted at 99.5% accuracy needs both tightened; the accuracy-vs-coverage curve shows whether the model can get there.
- **In V1 a person still checks every document** (DocFlow's business rule: "every document is reviewed, even when nothing is flagged"). So an accepted wrong field is not lost, but the flags decide where the reviewer looks, and a missed flag is likely to be missed by the reviewer too.

### 3d. Production

| Metric | Target | Source |
|---|---|---|
| Human correction rate per field | Weekly; a rise of more than 5 points triggers a review | EVALS.md, production monitoring |
| Auto-accept accuracy in production | Fields not flagged that the reviewer changed, weekly | **new**, from Review's corrections (aggregate only) |

## 4. Service health

DocFlow's own API (`/api/docflow/v1`) and the journey across services.

| Metric | Target | Source |
|---|---|---|
| Availability of `/api/docflow/v1` | **new:** 99.5% per month | Monitoring (`CORE-V1-E0-25`) |
| Error rate (5xx) | **new:** < 1% of requests | Monitoring |
| p95 latency, DocFlow endpoints | **new:** < 500 ms (excludes extraction, which is asynchronous) | Monitoring |
| Extraction time, p95, ≤ 5 pages | ≤ 60 s | PRD §12, EXT-7 |
| Payment webhook to email, p95 | < 60 s | PRD §13 |
| Page load on 4G | < 2 s | PRD §12 |

`CORE-V1-E0-25` AC3 says each service states its targets in its Architecture & System Design section (`01SCALE-V1-E0-20`); the three **new** health targets should move there once approved.

## 5. Cost per document

| Metric | Target | Source |
|---|---|---|
| LLM cost per document (mean) | ≤ $0.10 | PRD §12, EXT-8 |
| Total cost per paid document (LLM + Stripe fee + email + storage) | Shown once Monetization (`01SCALE-V1-E0-28`) sets the price and breakdown | Monetization |

## 6. Launch metrics for the go-live plan

For `DOCFLOW-V1-E9-01` AC4, the first two weeks watch: documents delivered paid, the six funnel conversions, extraction failure rate, human correction rate, and LLM cost per document, against the targets above.

## 7. Gaps found while drafting

1. **The funnel cannot be counted from DocFlow's record alone.** `docflow.documents.status` holds only the current state, and it ends at `paid`. "Reached step N" needs the history: DocFlow's `audit_events` (from the service template) or `inbound_events` could give it, if they record each status change. Step 1 is Identity's and step 6 is Delivery's, so the funnel joins three services' aggregate counts.
2. **PRD §13 ends the funnel at "downloaded", the story at "delivered".** I used "delivered" (download or email) to match the story; the PRD should say the same.
3. **The quality metrics in §3 belong to Extraction.** Document type, field precision/recall/F1, auto-accept accuracy and flag precision are not in `docs/services/extraction/v1/EVALS.md` yet, and document-type checking is not in Extraction's design. If approved, they go into Extraction's EVALS.md and stories (in an Extraction PR), and DocFlow's page shows them.
4. **How live numbers reach the page** is still the story's open question (`docs/process/STATUS.md`). This draft names a source per metric to help answer it.

## 8. Questions for Nikhil

1. Is **documents delivered paid per week** the right north star, or would you rather count paying users?
2. Are the **new** targets (funnel conversions, time to first result, availability, error rate, latency, launch volumes) the right bar for a demo?
3. Should DocFlow record each status change (gap 1), as a change to its data model in a DocFlow story?
4. Auto-accept accuracy: ≥ 99.5% (gated) with the count of wrong fields shown, or 100% as written?
5. Should V1 reject documents that are not invoices (a new Extraction story), or keep document type as a later-version metric?
6. Should the new quality metrics become gating evals in Extraction's EVALS.md, or tracked only?
