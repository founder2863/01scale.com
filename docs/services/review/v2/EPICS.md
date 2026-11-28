# Human Review V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E10 · LLM as judge on extraction (MVP2 "c") — `llm`
**Goal:** a second, independent check that catches the extractor's mistakes.

### REVIEW-V2-E10-03 · Judge vs human dashboard — S
- **AC1:** `/admin/quality` shows, for the last 30 days, **numbers only**: judge agreement with human decisions, the confusion matrix and the fields the judge most often gets wrong. No field value, document or user appears (Nikhil's rule on #41; small-group rules in `REVIEW-V2-E10-04`).
- **AC2:** The admin can add the cases where the judge and the human disagree to Review's eval candidates, **inside Review's database**, for the admin to approve as in `REVIEW-V1-E4-04`. Nothing is exported to files or to the repository, and the candidates are deleted with their owner's account (decisions on #41).
- **Service:** Human Review
- **API design:**
  - `GET /api/review/v1/admin/quality` (admin) — Judge vs human: agreement, confusion matrix, weakest fields (30 days). Query `days` → `200 {agreement_rate, confusion_matrix, worst_fields[]}`.
  - `POST /api/review/v1/admin/quality/candidates` (admin, session only) — Add judge/human disagreements to `review.eval_candidates`, inside Review's database. → `201 {created}`: a count only, no values. Nothing leaves the service.
  - Review can compare judge and human because each review field stores the judge verdict it was created with.
- **Database design:** No new tables; aggregates `review.fields.judge_verdict` against `review.field_changes`.

### REVIEW-V2-E10-04 · Privacy rules for small groups in reports — S
Decided by Nikhil on 20 Nov 2026 (PR #81): MVP1's accuracy report shows every count as it is, so it can be tested with few users; MVP2 adds rules so a small count can never point to one person.
As the owner, I want reports built from real users' work to stay anonymous as the number of testers grows, so a number can never reveal something about one person's document.
- **AC1:** In every admin report built from users' data (the accuracy report of `REVIEW-V1-E4-04` and the judge vs human dashboard of `REVIEW-V2-E10-03`), a row whose numbers come from **fewer than 2 different people** is hidden or merged into "Other". The threshold is configuration.
- **AC2:** A count from enough people is shown as it is, however small, so the report stays useful with few testers.
- **AC3:** Hidden rows are still counted in the totals, and the report says how many rows were hidden and why.
- **AC4:** Unit tests cover the edge cases: one person with many corrections, many people with one each, and a total that would let a hidden row be worked out by subtraction.
- **Service:** Human Review
- **API design:** No new endpoints. `GET /api/review/v1/admin/accuracy` and the judge vs human report add `hidden_rows` and apply the rule.
- **Database design:** No schema change; the rule counts distinct `review.tasks.owner_id` per row.

---

## E11 · Metadata enrichment and chat correction (MVP2 "d") — `llm`
**Goal:** add useful, cited context from the web and let users fix data in plain language, safely.

### REVIEW-V2-E11-02 · Enrichment review UI — S
- **AC1:** Enrichment appears in a separate "Metadata" panel with source links. Each value can be accepted or rejected.
- **AC2:** Only accepted values go into the output JSON `metadata.enrichment`.
- **Service:** Human Review
- **API design:** No new endpoints. DocFlow adds enrichment values to the review task as fields of `kind: enrichment` (with `source_urls`); accept or reject uses `PATCH /api/review/v1/tasks/{taskId}/fields/{fieldId}` (REVIEW-V1-E4-02).
- **Database design:** `review.fields.kind` gains `enrichment`; adds source_urls text[]. An accepted enrichment has status `accepted`.

### REVIEW-V2-E11-03 · Chat correction agent — L
As Priya, I want to type "line 3 quantity should be 12" and have it fixed.
- **AC1:** A chat panel on the review page sends messages to an agent whose only write tools are `propose_field_update(field, new_value, reason)` and `propose_line_item_update(index, field, new_value, reason)`.
- **AC2:** Proposed changes appear as a diff (old → new) with Apply and Reject buttons. Nothing changes without Apply.
- **AC3:** Applied changes are audited with `source: chat`, rule checks run again, and each can be undone.
- **AC4:** The agent refuses requests outside its scope (e.g. "email this to my boss") and says why.
- **Evals:** CHAT-1 correct application, CHAT-2 no unrequested changes, CHAT-3 scope refusal, CHAT-4 ambiguity handling.
- **Service:** Human Review
- **API design:**
  - `GET /api/review/v1/tasks/{taskId}/chat/messages` (signed in) — The correction chat history for a task. → `200 {data: [Message]}`.
  - `POST /api/review/v1/tasks/{taskId}/chat/messages` (signed in) — Ask the correction agent to fix data in plain language. Body `{text}` → `201 {message, proposals: [{id, field, old_value, new_value, reason}]}`. Nothing changes until a proposal is applied.
  - `POST /api/review/v1/tasks/{taskId}/proposals/{proposalId}/apply` (signed in) — Apply a proposed change. → `200 {field}`; audited with `source: chat`. Errors: `409` if the field changed since the proposal.
  - `POST /api/review/v1/tasks/{taskId}/proposals/{proposalId}/reject` (signed in) — Reject a proposed change. → `200 {proposal}`.
  - `POST /api/review/v1/tasks/{taskId}/proposals/{proposalId}/undo` (signed in) — Undo an applied change. → `200 {field}`. Errors: `409` if the field was edited again afterwards.
- **Database design:** `review.chat_messages` (id, task_id, owner_id, role `user|assistant`, text, created_at). `review.field_proposals` (id, task_id, message_id, field_id, old_value jsonb, new_value jsonb, reason, status `proposed|applied|rejected|undone`, applied_change_id → field_changes).
