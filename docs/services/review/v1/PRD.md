# PRD — Human Review V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
Human Review is the platform service where a person checks the values the system is unsure about. In DocFlow it is the step between reading an invoice and producing the results.

An app sends it a set of values with their evidence and the reason each one was flagged. Review shows the uncertain ones first, records the person's decision on each (accept, correct, or not on the document) with a full history, and marks the review finished when the person is done. Values can still be corrected afterwards, and the latest values are the final document.

Every correction is also kept as a candidate model mistake, which the owner can approve inside the app. Only counts and rates are reported from them: no user's data ever leaves their account.

## Why it exists
| Reason | In plain terms |
|---|---|
| People check only what matters | Showing the flagged values first, with the evidence beside each, turns a full re-check into a few decisions. |
| Every change is accountable | Who changed what, from what, and when is recorded for every value, so the final data can always be explained. |
| Mistakes improve the model's measurement | Corrections become candidate test cases, so quality is measured against the errors people actually find. |
| Reusable for any document | Review knows field types, not invoices, so the next app can send it purchase orders or contracts unchanged. |

## What is in this version
**In scope**

- Create a review from any set of values with their evidence and flags
- A queue of flagged values first, least certain first, with 'Show all fields'
- Accept, edit (checked by type) or mark not on the document, with full history
- Complete only when every flagged value is decided; correct values later, with every change recorded
- Record when a person confirms values that still fail a rule check
- Keep corrections as candidate model mistakes; admin approval and an accuracy report of counts only

**Not in this version**

- Fixing values by describing the change in a chat: `REVIEW-V2-E11-03`
- Reviewing many documents at once in tabs: `DOCFLOW-V2-E12-01`
- Comparing a judge model's verdicts with people's decisions: `REVIEW-V2-E10-03`
- Assigning reviews to other people: not planned
- Re-checking values against document rules: the LLM Extraction service does that
