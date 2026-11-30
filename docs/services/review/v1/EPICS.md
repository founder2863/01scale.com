# Human Review V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V1 epics file; content unchanged. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none.

---

## E4 · Human review of low-confidence fields (MVP1 "d")
**Goal:** a person checks only what the system is unsure about, quickly, with evidence beside each field.

### REVIEW-V1-E4-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Human review of low-confidence fields" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #336. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### REVIEW-V1-E4-01 · Review queue
- **AC1:** `/documents/{id}/review` lists flagged fields first, ordered by lowest confidence, each with its reason, current value and source quote.
- **AC2:** A counter shows "N of M resolved". Unflagged fields are available under "Show all fields".
- **Sizes:** product XS · engineering M
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — Create a review task from a set of fields. Body `{reference, fields: [{name, line_index?, value, confidence, source_page, source_quote, flagged, flag_reasons[]}]}` → `201 {task}`. Supports `Idempotency-Key`.
  - `GET /api/review/v1/tasks/{taskId}` (signed in) — The review queue: flagged fields first, lowest confidence first. Query `all=true` → `200 {task: {id, status, resolved, total, can_complete}, fields: [Field]}`.
- **Database design:** `review.tasks` (id, owner_id, reference, status `open|completed`, checks_overridden boolean, completed_at, completed_by, created_at). `review.fields` (id, task_id → tasks, kind `extracted`, name, line_index null, original_value jsonb, value jsonb, confidence, source_page, source_quote, flagged, flag_reasons text[], status `pending|accepted|edited|not_present`, updated_by, updated_at). Review holds its own copy of the fields, so it never reads Extraction's tables.

### REVIEW-V1-E4-02 · Accept, edit or mark not present
- **AC1:** Per field, I can accept, edit (with input checks: dates, numbers, currency code) or mark "Not on document".
- **AC2:** Every change stores the original value, the new value, who changed it and when, and audits `review.field_updated`.
- **AC3:** On desktop: Enter accepts, E edits, ↓ moves to the next field. On mobile: large tap targets.
- **AC4:** Fields can still be corrected after the review is completed, including after payment; each change is recorded the same way, and the latest values are the final document (Nikhil's decision on #45).
- **Sizes:** product XS · engineering M
- **Service:** Human Review
- **API design:**
  - `PATCH /api/review/v1/tasks/{taskId}/fields/{fieldId}` (signed in) — Accept, edit or mark a field as not on the document. Body `{action: accept|edit|not_present, value?}` → `200 {field}`. Errors: `422` invalid date, number or currency. Allowed after completion (decision on #45).
- **Database design:** `review.field_changes` (id, field_id → fields, old_value jsonb, new_value jsonb, action, source `review|chat`, changed_by, created_at) keeps the full history so any change can be traced or undone.

### REVIEW-V1-E4-03 · Complete review
- **AC1:** "Complete review" stays disabled until every flagged field is resolved.
- **AC2:** On completion, the rule checks run again on the corrected data. If any still fail, I see which ones and can either fix them or confirm "Values are correct as on the document".
- **AC3:** The document status becomes `reviewed`, and I'm taken to results (E5).
- **Sizes:** product XS · engineering S
- **Service:** Human Review; composed by the DocFlow app
- **API design:**
  - `POST /api/review/v1/tasks/{taskId}/complete` (signed in) — Complete the task once every flagged field is resolved. Body `{checks_overridden?: boolean}` → `200 {task, final_values}`. Emits `review.task.completed`. Errors: `409` with `unresolved_fields[]`.
  - `POST /api/docflow/v1/documents/{documentId}/complete-review` (signed in) — Finish review for a document: re-checks the corrected data and completes the Review task; results are built on demand afterwards (ARCHITECTURE.md §12.8). Body `{confirm_failed_checks?: boolean}` → `200 {document}`. Calls Extraction `POST /validations`, then Review `complete`. Errors: `409` with `unresolved_fields[]` or `failed_checks[]`.
- **Database design:** Sets `review.tasks.status`, `completed_at`, `completed_by`, `checks_overridden` and `docflow.documents.status`.

### REVIEW-V1-E4-04 · Corrections feed the eval set
- **AC1:** Each human correction is saved as a candidate eval case (document reference, field, model value, human value) in `eval_candidates`.
- **AC2:** Approved corrections stay in Review's database; they are never exported to files or to the repository (Nikhil's decision on #41: the repository is public and one user's data must never be seen by another). Reports built from them show aggregates only, never values. Evals that test new prompts use only the synthetic and licensed datasets in `evals/`.
- **Sizes:** product XS · engineering S
- **Service:** Human Review
- **API design:**
  - `GET /api/review/v1/admin/eval-candidates` (admin) — Human corrections waiting for approval as eval cases. Query `status`, `cursor` → `200 {data: [EvalCandidate], next_cursor}`.
  - `GET /api/review/v1/admin/accuracy` (admin) — How often people correct each field, as counts and rates only, seen by the admin alone (every count shown as it is, decided on #81). Query `since`, `source` → `200 {since, totals, fields[]}`. Replaces the export of corrections (decision on #41).
- **Database design:** `review.eval_candidates` (id, task_id, reference, field_name, model_value jsonb, human_value jsonb, status `candidate|approved|rejected`, created_at). `task_id` references `review.tasks` with delete cascade, so candidates are deleted with the task and the account (decision on #41).

### REVIEW-V1-E4-05 · Eval candidates and accuracy for the admin as UI components (`ui-review`)
As the owner, I want the admin's eval-candidate and accuracy screens built as Review's UI components, so I can approve real model mistakes as eval cases and see how accurate the fields are, inside the app.
- **AC1:** `EvalCandidatesTable` (corrections with both values, Approve and Reject) and `AccuracyReport` (per field, how often people corrected it and how well flagging caught it, as numbers only) are built as designed in `docs/services/review/v1/UI-COMPONENTS.md`. Neither exports or copies user data (Nikhil's privacy rule; decision on #41).
- **AC2:** Each component is built in `packages/ui-review` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (CORE-V1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Human Review (`packages/ui-review`); parent story `REVIEW-V1-E4-04`
- **API design:** No new endpoints. Uses `GET` and `PATCH /api/review/v1/admin/eval-candidates` and `GET /api/review/v1/admin/accuracy` (`REVIEW-V1-E4-04`).
- **Database design:** No tables.

**Status: built (#166), 23 Nov 2026,** in `ui-review` 0.2.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when CORE-V1-E0-19 AC5 marked these components "Designed, not built yet".

### REVIEW-V1-E4-06 · Hold a review task's fields for the app that started it
As an app (DocFlow), I want the person to review only the flagged fields until my own condition is met, so the values read with high confidence cannot be read around my paywall.
- **AC1:** `POST /api/review/v1/tasks` accepts `hold: true` only with a delegated token; the acting app in `act` becomes `held_by`. Otherwise `422 hold_requires_app`.
- **AC2:** While a task is held, `GET /tasks/{taskId}` with the owner's own token or API key returns only the flagged fields, even with `all=true`, with `held: true` and `fields_hidden`; the holder gets every field. The owner may decide only flagged fields: an unflagged one answers `404 field_not_found`.
- **AC3:** `POST /tasks/{taskId}/release` lets only the holder release the task (`403 not_holder`, `409 not_held`); safe to repeat; records `review.task_released`. After release, the owner sees and corrects every field (Nikhil's decision on #45 still holds).
- **AC4:** Review never learns why a task is held. Review's UI components work unchanged: `ReviewQueue` shows what the API returns, and an app may also hide its "Show all fields" toggle with `allowShowAll`.
- **Sizes:** product XS · engineering S
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — adds body `hold?: boolean` (delegated token only). Errors add `422 hold_requires_app`.
  - `GET /api/review/v1/tasks/{taskId}` and `PATCH …/fields/{fieldId}` (signed in) — while held, flagged fields only for the owner.
  - `POST /api/review/v1/tasks/{taskId}/release` (service: delegated token of the holder) — Release held fields. → `200 {task}`. Errors: `403 not_holder`, `404 task_not_found`, `409 not_held`. No MCP tool.
- **Database design:** `review.tasks` adds `held_by` text null and `released_at` timestamptz null (only when `held_by` is set).

**Status: designed (#178), 23 Nov 2026 (Nikhil's decision; `docs/services/shared/v1/DECISIONS.md`).**

### REVIEW-V1-E4-07 · Design: Human Review API spec
As a product manager, I want Human Review's API spec written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`API-SPEC.md`](API-SPEC.md) holds every endpoint with its inputs, constraints, behaviour, responses, error codes and a sample request and response, following `docs/process/DESIGN-RULES.md` and written with the `design-api-spec` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints: it documents them.
- **Database design:** No tables.
- **Sizes:** product M · engineering none

Issue #300. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-08 · Design: Human Review data model
As a product manager, I want Human Review's data model written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`DATA-MODEL.md`](DATA-MODEL.md) holds its entities, how they relate, the life of each record, what every field means and the business rules, following `docs/process/DESIGN-RULES.md` and written with the `design-data-model` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product S · engineering none

Issue #301. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-09 · Design: Human Review schema
As a product manager, I want Human Review's schema written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`SCHEMA.md`](SCHEMA.md) holds its tables, named constraints, indexes, grants, sample rows and common queries, matching the data model and checked with PGlite, following `docs/process/DESIGN-RULES.md` and written with the `design-schema` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product S · engineering none

Issue #302. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-10 · Design: Human Review user journeys
As a product manager, I want Human Review's user journeys written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`USER-JOURNEYS.md`](USER-JOURNEYS.md) holds each journey step by step, what the person sees and what the system does, with what happens when something goes wrong, following `docs/process/DESIGN-RULES.md` and written with the `design-user-journey` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #303. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-11 · Design: Human Review UI components
As a product manager, I want Human Review's UI components written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`UI-COMPONENTS.md`](UI-COMPONENTS.md) holds each component it ships for apps: its purpose, inputs, states and the endpoint it calls, following `docs/process/DESIGN-RULES.md` and written with the `design-ui-components` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #304. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-12 · Design: Human Review Read Me
As a product manager, I want Human Review's Read Me written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`README.md`](README.md) holds what it is, why it exists, what is in and out of this version, how it works, a quick start and its configuration, following `docs/process/DESIGN-RULES.md` and written with the `design-readme` skill.
- **AC2:** It is written last, from the other design documents, and links to them.
- **AC3:** It is published on Human Review's product page by `npm run site:data`.
- **Service:** Human Review (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #305. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### REVIEW-V1-E4-13 · Design: Human Review MCP tools
As someone building an AI agent, I want Human Review's MCP tools designed before they are built, so an agent knows what it may do for a person and what always needs the person.
- **AC1:** `docs/services/review/v1/MCP.md` lists every tool on Human Review's MCP server: its name, the operation it maps to (`operationId`), its scope, its inputs and outputs (from the API spec), whether it needs the person's approval, and a sample call.
- **AC2:** It says what an agent may never do through Human Review: complete a review task for the person without their approval.
- **AC3:** It follows the rules of `CORE-V1-E0-60` and is written with the `design-mcp` skill; the MCP section of the product page reads it (`01SCALE-V1-E0-16`).
- **AC4:** Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). A change it needs to an endpoint is proposed in that endpoint's story.
- **Service:** Human Review
- **API design:** No new endpoints: the tools map to the endpoints in the API spec and are served at `POST /api/review/mcp` (`CORE-V1-E0-06`). Building them stays with `CORE-V1-E0-06` and each endpoint's story.
- **Database design:** No tables.
- **Sizes:** product S · engineering S

Issue #357. **Status: not started.**

