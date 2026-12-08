# DocFlow V1 — Epics and stories

Source: `docs/apps/docflow/v1/PRD.md`. Evals: `docs/services/extraction/v1/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/shared/v1/EPICS.md`). Moved here from the former `MVP1-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Each story becomes one GitHub issue: `[ID] Title`. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none (Nikhil's decision on PR #125; it replaced S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days).
Acceptance criteria (AC) use Given / When / Then. A story is done when all its AC pass, tests exist for its logic, and its evals (if any) meet thresholds.

**Architecture.** 01scale is a set of independent platform services (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery) behind one gateway, and DocFlow is the first app assembled from them. See `docs/platform/architecture/ARCHITECTURE.md`. Every story names the **Service** that owns it and carries an **API design** (endpoints, request, response, errors) and a **Database design** (tables in that service's own schema). They are the contract for the story: review them before code is written, and change the story first if the design needs to change. Shared rules are in `docs/platform/architecture/API-DESIGN.md` and `docs/platform/architecture/DATABASE-DESIGN.md`. Nothing here is built until its story is picked up.

---

## E0 · DocFlow app shell
**Goal:** DocFlow's own pages and process record, calling the services in order.

### DOCFLOW-V1-E0-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "DocFlow app shell" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #339. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E0-09 · DocFlow app shell
As the owner, I want DocFlow to be a thin app that only connects platform services, so the next app can be built the same way.
- **AC1:** `apps/docflow` holds the DocFlow pages, its own API under `/api/docflow/v1`, and one table of process records. It contains no identity, storage, extraction, review, payment or email logic.
- **AC2:** DocFlow calls the services' APIs in a fixed order: upload → extraction → review → payment → delivery. It forwards the user's access token, or, for a step with no person present, a delegated token for them from Identity (decision on #24), so each service applies its own ownership checks. All calls go through the gateway (decision on #21).
- **AC3:** DocFlow reacts to signed service events on its webhook (extraction finished, order paid, user deleted) and each event is processed once.
- **AC4:** A boundary check fails the pipeline if a platform service refers to DocFlow.
- **AC5:** DocFlow acts only on events about a document's current job or order, and every step can be retried after a failure halfway without doing it twice (review findings M4, M5).
- **Sizes:** product XS · engineering M
- **Service:** DocFlow app
- **API design:**
  - `POST /api/docflow/v1/webhooks/{service}` (service) — Receives signed events from platform services and moves the process forward. HMAC-signed body `{event_id, type, occurred_at, data}` → `200`. Idempotent on `event_id`. Handles `extraction.job.completed|failed`, `payment.order.paid|expired|failed`, `identity.user.deleted`. Errors: `401` bad signature.
- **Database design:** `docflow.documents` (id, owner_id, file_name, file_id, job_id, review_task_id, order_id, status `pending_upload|uploaded|rejected|extracting|extraction_failed|needs_review|reviewed|paid`, created_at). The process record: it holds only IDs of records owned by other services. `docflow.inbound_events` (event_id primary key, type, created_at) gives idempotency.

---

## E2 · Documents list
**Goal:** a person sees the documents they uploaded in DocFlow.

### DOCFLOW-V1-E2-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Documents list" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #340. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E2-05 · Documents list
- **AC1:** `/documents` lists my documents with name, date, status chip (Uploaded / Extracting / Needs review / Ready to pay / Paid) and a link to the next action.
- **AC2:** Empty state: "Upload your first invoice", with a sample invoice a hiring manager can use.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app, plus Upload
- **API design:**
  - `GET /api/upload/v1/files` (signed in) — List my files. Query `status`, `cursor`, `limit` → `200 {data: [File], next_cursor}`.
  - `GET /api/docflow/v1/documents` (signed in) — List my DocFlow documents with status and the next action. Query `status`, `cursor`, `limit` → `200 {data: [Document], next_cursor}`. `Document = {id, file_name, status, next_action: extract|review|results|pay|download, file_id, job_id?, review_task_id?, order_id?}`.
  - `GET /api/docflow/v1/documents/{documentId}` (signed in) — Get one DocFlow document and the IDs of its parts in each service. → `200 {document}`. Errors: `404`.
- **Database design:** No schema change; indexes `docflow.documents(owner_id, created_at desc)` and `upload.files(owner_id, created_at desc)` for cursor pagination.

---

## E5 · JSON review, metadata and CSV (MVP1 "e")
**Goal:** clean, trustworthy outputs the user can preview before paying.

### DOCFLOW-V1-E5-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "JSON review, metadata and CSV" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #341. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E5-01 · Final JSON with metadata
- **AC1:** The JSON has `data` (the invoice v1 schema with final values) and `metadata`: `document_id`, `file_name`, `pages`, `model`, `prompt_version`, `extracted_at`, `reviewed_at`, `reviewed_by`, `fields_flagged`, `fields_corrected`, and per-field `confidence` and `corrected` flags.
- **AC2:** The output is validated against a published JSON Schema in `schemas/invoice-v1.json`.
- **AC3:** The JSON preview has syntax highlighting and folding, and works on mobile.
- **Sizes:** product XS · engineering M
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/documents/{documentId}/outputs` (signed in) — Results status: whether download is unlocked and whether the current values pass every check. → `200 {locked, formats: ["json", "csv"], checks: {passed, failed[]}, last_changed_at}`.
  - `GET /api/docflow/v1/documents/{documentId}/outputs/{format}/preview` (signed in) — Preview the JSON or CSV on screen. `format = json|csv` → `200` with `application/json` (`{data, metadata}`) or `text/csv`, sent `Content-Disposition: inline`. Before payment, four fields only, with `preview: {limited, fields_hidden, line_items_hidden}` (`DOCFLOW-V1-E5-03`).
- **Database design:** No new tables; the JSON is built from the review task's final values and the job's metadata, both read through their APIs.

### DOCFLOW-V1-E5-02 · CSV export
- **AC1:** One row per line item, with invoice-level columns repeated on each row; the header order is documented.
- **AC2:** Quoting follows RFC 4180, with UTF-8 encoding and a BOM so Excel opens it correctly.
- **AC3:** Cells starting with `=`, `+`, `-`, `@`, tab or carriage return are prefixed with `'` (CSV injection protection), with a unit test.
- **AC4:** An invoice with no line items gives one row with empty line columns.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app
- **API design:** Served by `GET …/outputs/csv/preview` and `…/download` (DOCFLOW-V1-E5-01, DOCFLOW-V1-E5-03).
- **Database design:** No schema change.

### DOCFLOW-V1-E5-03 · Locked preview
- **AC1:** Before payment, I can see a short preview of both outputs on screen: four fields (vendor, invoice number, date and total) and how many more fields and line items unlock after payment. Download buttons show "Pay to download". After payment I see everything. (Changed 22 Nov 2026, Nikhil: a full preview gave the results away before payment.)
- **AC3:** The preview limit is enforced on the server, like the download lock, so the full results cannot be read through the API before payment.
- **AC4:** Before payment, DocFlow's screens list only the flagged fields: after extraction, in the review and in the results page's Edit values. The fields read with high confidence stay hidden, with a line saying how many unlock after payment (Nikhil, 22 Nov 2026). The services enforce it too, through the hold in `DOCFLOW-V1-E5-05`.
- **AC2:** The download endpoints return 402 until the order is paid, enforced on the server.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/documents/{documentId}/outputs/{format}/download` (signed in) — Download an output, built from Review's latest values. Locked until the order is paid. → `200` with the file as an attachment (`{document}-result.{format}`, `Cache-Control: no-store`). Errors: `402 payment_required`, `409 outputs_not_ready`.
- **Database design:** No schema change; entitlement = the Payment order referenced by `docflow.documents.order_id` has status `paid`.

### DOCFLOW-V1-E5-04 · Build outputs on demand
- **AC1:** `result.json` and `result.csv` are never stored. Every preview and download builds them from Review's latest values and Extraction's metadata, so they always reflect the final document (Nikhil's decision on #45, ARCHITECTURE.md §12.8).
- **AC2:** The person can correct values on the results page, before or after paying. Corrections are saved in Review with their history, the checks re-run, and the next preview or download shows them. No new payment is asked for.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app (values from Human Review, metadata from LLM Extraction)
- **API design:** No new endpoints. Uses `GET …/outputs`, `…/preview` and `…/download` (DOCFLOW-V1-E5-01, DOCFLOW-V1-E5-03), which read Review `GET /tasks/{taskId}?all=true` and Extraction `GET /jobs/{jobId}`; corrections use Review `PATCH /tasks/{taskId}/fields/{fieldId}` through Review's component.
- **Database design:** No tables: nothing is stored. The final values stay in `review.fields`, kept until the user deletes their account.

### DOCFLOW-V1-E5-05 · DocFlow holds results until payment
As the owner, I want the full results unreadable through any API until the person has paid, so the preview is the only thing given away (API first: preview, then payment, then full data).
- **AC1:** DocFlow starts every extraction job and review task with `hold: true` and a delegated token for the owner (`act: service:docflow`), so DocFlow is the holder (`EXTRACTION-V1-E3-08`, `REVIEW-V1-E4-06`).
- **AC2:** DocFlow reads results as the holder, with a delegated token, for the preview, the checks and the downloads; before payment its own API still returns only the four-field preview (`DOCFLOW-V1-E5-03` AC3).
- **AC3:** On `payment.order.paid`, DocFlow releases the job and the task (each safe to repeat), then sets the document `paid` and asks Delivery for the email. If a release fails, the event is retried; the person is not blocked, because downloads are built by DocFlow as the holder.
- **AC4:** A test shows that, before payment, the owner's own token gets only the flagged fields from Extraction and Review, and four fields from DocFlow; after payment, every field everywhere.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app
- **API design:** No new endpoints. Uses Extraction `POST /jobs` with `hold`, `POST /jobs/{jobId}/release`, Review `POST /tasks` with `hold` and `POST /tasks/{taskId}/release`. Changes which token each step uses (see `docs/apps/docflow/v1/README.md`).
- **Database design:** No tables. The hold lives in Extraction and Review.

**Status: designed (#179), 23 Nov 2026 (Nikhil's decision; `docs/services/shared/v1/DECISIONS.md`).**

### DOCFLOW-V1-E5-06 · Design: DocFlow API spec
As a product manager, I want DocFlow's API spec written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`API-SPEC.md`](API-SPEC.md) holds every endpoint with its inputs, constraints, behaviour, responses, error codes and a sample request and response, following `docs/process/DESIGN-RULES.md` and written with the `design-api-spec` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints: it documents them.
- **Database design:** No tables.
- **Sizes:** product M · engineering none

Issue #318. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-07 · Design: DocFlow data model
As a product manager, I want DocFlow's data model written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`DATA-MODEL.md`](DATA-MODEL.md) holds its entities, how they relate, the life of each record, what every field means and the business rules, following `docs/process/DESIGN-RULES.md` and written with the `design-data-model` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product S · engineering none

Issue #319. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-08 · Design: DocFlow schema
As a product manager, I want DocFlow's schema written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`SCHEMA.md`](SCHEMA.md) holds its tables, named constraints, indexes, grants, sample rows and common queries, matching the data model and checked with PGlite, following `docs/process/DESIGN-RULES.md` and written with the `design-schema` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product XS · engineering none

Issue #320. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-09 · Design: DocFlow user journeys
As a product manager, I want DocFlow's user journeys written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`USER-JOURNEYS.md`](USER-JOURNEYS.md) holds each journey step by step, what the person sees and what the system does, with what happens when something goes wrong, following `docs/process/DESIGN-RULES.md` and written with the `design-user-journey` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #321. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-10 · Design: DocFlow UI components
As a product manager, I want DocFlow's UI components written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`UI-COMPONENTS.md`](UI-COMPONENTS.md) holds each component it ships for apps: its purpose, inputs, states and the endpoint it calls, following `docs/process/DESIGN-RULES.md` and written with the `design-ui-components` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #322. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-11 · Design: DocFlow Read Me
As a product manager, I want DocFlow's Read Me written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`README.md`](README.md) holds what it is, why it exists, what is in and out of this version, how it works, a quick start and its configuration, following `docs/process/DESIGN-RULES.md` and written with the `design-readme` skill.
- **AC2:** It is written last, from the other design documents, and links to them.
- **AC3:** It is published on DocFlow's product page by `npm run site:data`.
- **Service:** DocFlow (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #323. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DOCFLOW-V1-E5-12 · Design: DocFlow MCP tools
As someone building an AI agent, I want DocFlow's MCP tools designed before they are built, so an agent knows what it may do for a person and what always needs the person.
- **AC1:** `docs/apps/docflow/v1/MCP.md` lists every tool on DocFlow's MCP server: its name, the operation it maps to (`operationId`), its scope, its inputs and outputs (from the API spec), whether it needs the person's approval, and a sample call.
- **AC2:** It says what an agent may never do through DocFlow: pay, or unlock results that are not paid for.
- **AC3:** It follows the rules of `CORE-V1-E0-60` and is written with the `design-mcp` skill; the MCP section of the product page reads it (`01SCALE-V1-E0-16`).
- **AC4:** Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). A change it needs to an endpoint is proposed in that endpoint's story.
- **Service:** DocFlow
- **API design:** No new endpoints: the tools map to the endpoints in the API spec and are served at `POST /api/docflow/mcp` (`CORE-V1-E0-06`). Building them stays with `CORE-V1-E0-06` and each endpoint's story.
- **Database design:** No tables.
- **Sizes:** product S · engineering S

Issue #360. **Status: not started.**

### DOCFLOW-V1-E5-13 · Status history for the funnel and the north star
As the product manager, I want every change of a document's status recorded, so the funnel, the time to first result and the north star (paid documents delivered per week) can be counted (`docs/apps/docflow/v1/METRICS.md`).
- **AC1:** Each time a document's status changes, DocFlow writes one row with the old status, the new status and the time, in the same transaction as the change.
- **AC2:** An admin-only endpoint returns, for a date range, how many documents reached each status, the conversion between steps within 7 days, the median time from first upload to first `reviewed`, and the number of documents paid and delivered per week. Counts only: no document, user or value is returned (Nikhil's privacy rule).
- **AC3:** Its MCP tool is added in the same PR (admin scope only).
- **AC4:** Rows are deleted with their document.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app
- **API design:** `GET /api/docflow/v1/admin/funnel?from=&to=` (admin) → `200 {steps: [{status, documents, conversion_from_previous}], median_time_to_first_result_s, paid_delivered_per_week: [{week, documents}]}`. Errors: `404` for non-admins, `400 invalid_range`.
- **Database design:** `docflow.status_changes` (id uuid pk, document_id → documents on delete cascade, from_status text null, to_status text, changed_at timestamptz default now()); index `(to_status, changed_at)`. "Delivered" is counted from Delivery's `delivery.message.sent` and `delivery.downloaded` events, recorded as a status change to a new status `delivered` (the first of the two).

Issue #375. Added 1 Dec 2026 from the Metrics draft (`01SCALE-V1-E0-27`). **Status: not started.**

---

## E7 · Success page and secure downloads
**Goal:** the user gets their files immediately, on a success page with secure downloads.

### DOCFLOW-V1-E7-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Success page and secure downloads" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #342. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E7-01 · Success page
- **AC1:** On return from Stripe, the page polls the order status (up to 30 seconds) and shows "Confirming payment…" until the webhook marks it paid.
- **AC2:** Once paid, the "Download JSON" and "Download CSV" buttons work.
- **AC3:** If confirmation takes over 30 seconds, it says "We'll email you when it's ready", and the email still arrives.
- **Sizes:** product XS · engineering M
- **Service:** DocFlow app
- **API design:** No new endpoints. The page polls `GET /api/payment/v1/orders/{orderId}` and then uses the DocFlow download endpoints.
- **Database design:** No schema change.

### DOCFLOW-V1-E7-02 · Secure downloads
- **AC1:** Each download checks on the server that the user owns the document and the order is paid, then returns the file built from Review's latest values, with the right filename and `Cache-Control: no-store`. A generated result is a few kilobytes and never stored, so it is returned directly; stored files such as uploads still move only by short-lived presigned links.
- **AC2:** `delivery.downloaded` is audited.
- **Sizes:** product XS · engineering S
- **Service:** DocFlow app
- **API design:** Uses DocFlow `GET …/outputs/{format}/download` (DOCFLOW-V1-E5-03), which checks the Payment order and returns the file.
- **Database design:** No schema change.

---

## E9 · Go-live and operations
**Goal:** take DocFlow and its services from "works end to end" to live in production, and run them well once they are: the work before production (strategy, environments, release pipeline, security, testing) and after it (testing in production, hypercare, support). Nikhil asked for these on PR #193 (26 Nov 2026): go-live strategy, release documentation, support documentation, post-production testing, post-production and handling support issues; the other stories are pre- and post-production work a launch also needs.

**Scope:** MVP1. Payments stay in Stripe test mode; every user document in tests is synthetic. Nothing here changes a service's API or tables.

### DOCFLOW-V1-E9-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Go-live and operations" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product M · engineering none

Issue #343. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E9-01 · Go-live strategy and go/no-go checklist
As the product manager, I want a written plan for taking DocFlow live, so the launch is a decision against criteria, not a date.
- **AC1:** A go-live document in `docs/launch/` states the launch stages (private beta with invited users, then public), who is invited, and what each stage must show before the next.
- **AC2:** A **go/no-go checklist** lists the entry criteria: every main-path story done, the pre-production stories in this epic done, evals at their thresholds (`docs/services/extraction/v1/EVALS.md`), no open severity-1 or severity-2 bugs, the spend cap tested.
- **AC3:** It states the **rollback plan** (which version each service returns to and how), the communication plan (who hears what, where) and who decides go or no-go (Nikhil).
- **AC4:** It names the launch metrics, taken from each module's Metrics section (`01SCALE-V1-E0-27`), and the targets for the first two weeks.
- **Sizes:** product M · engineering none
- **Service:** Product (DocFlow and its services)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-02 · Production environments, domains and secrets
As an engineer, I want production set up the same way for every service, so the first deployment to production is routine.
- **AC1:** Each service and app has a production Vercel project, its own Neon role and schema on the production branch, and production settings separate from preview.
- **AC2:** AWS (S3 bucket, IAM roles), Cognito (production user pool and app client), Resend (sending domain with SPF, DKIM and DMARC) and Stripe (test mode, its own webhook endpoint) are set up for production by documented steps in `docs/infra/`.
- **AC3:** Secrets exist only in Vercel and AWS, marked sensitive, with names in each service's `.env.example` (`CORE-V1-E0-26`); nothing secret is in the repository.
- **AC4:** Budgets and spend alerts are set on AWS, Anthropic and Vercel.
- **Sizes:** product none · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-03 · Staging, release pipeline and rollback
As an engineer, I want every change to pass through staging and reach production the same way, so a release is predictable and can be undone.
- **AC1:** A staging environment mirrors production (its own database branch, bucket and keys); every merge to `main` deploys a service to staging, and promotion to production is one step.
- **AC2:** Database migrations run in staging first and are rehearsed against a copy of production's schema; a migration that cannot be undone needs a written plan in its PR.
- **AC3:** Rolling back a service to its previous version takes one step and does not redeploy the others (`SERVICEKIT-V1-E0-07` AC4).
- **AC4:** Risky changes can ship behind a flag that is off in production until turned on.
- **Sizes:** product none · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-04 · Backups and a restore drill
As the owner, I want to know I can get the data back, so a mistake or an outage does not lose users' work.
- **AC1:** Neon point-in-time restore is on for the production branch, with the retention window stated; the S3 bucket has versioning and a lifecycle rule.
- **AC2:** A restore drill brings one service's schema back to a past point into a scratch branch and checks it; the steps and the time it took are written down.
- **AC3:** The drill is repeated before go-live and then every quarter.
- **Sizes:** product none · engineering S
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-05 · Launch security and privacy review
As the owner, I want the whole platform checked against the security bar before it is public, so the first users are not the first testers.
- **AC1:** Every service is checked against the OWASP ASVS list in the Security baseline (`CORE-V1-E0-26`); each gap is fixed or recorded with a decision.
- **AC2:** Dependencies are audited, secret scanning shows nothing, and a short abuse test covers rate limits, ownership checks (other users' IDs return 404) and webhook signatures.
- **AC3:** A privacy check confirms no document contents or personal data reach logs, events, issues or the repository, and that deleting an account deletes its data in every service.
- **AC4:** Findings and decisions are recorded in `docs/apps/docflow/v1/DECISIONS.md`.
- **Sizes:** product XS · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-06 · Privacy policy, terms and cookie notice
As a visitor, I want to know what happens to my data and what I agree to before I sign up, upload or pay.
- **AC1:** 01scale.com has a privacy policy (what is collected, why, where it is stored, for how long, who processes it: AWS, Neon, Vercel, Anthropic, Stripe, Resend), terms of use for the demo, and a cookie notice if non-essential cookies are used.
- **AC2:** Sign-up links to them, and the pages are versioned with their date.
- **AC3:** They say plainly that this is a demo, payments are in test mode, and documents are deleted after the retention period.
- **Sizes:** product S · engineering XS
- **Service:** Product and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-07 · Load, spend-cap and failure testing
As the owner, I want to see the platform under load and under failure before users do, so limits and fallbacks are proven.
- **AC1:** A load test against staging runs the whole journey at the expected peak and twice it; p95 latencies are compared with the targets in Monitoring (`CORE-V1-E0-25`).
- **AC2:** The spend cap and rate limits are tested: past the cap, extraction stops with the documented error, and no further Claude calls are made.
- **AC3:** Failure drills: each service taken down in turn returns the documented `503` problem response to its callers, retries are safe, and nothing is left half-done (`SERVICEKIT-V1-E0-07` AC7).
- **AC4:** Results and fixes are written up; open issues go on the go/no-go checklist.
- **Sizes:** product XS · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-08 · User acceptance testing with beta users
As the product manager, I want a few real people to use DocFlow before launch, so problems in the journey are found by users, not by me.
- **AC1:** Five to ten invited users go through the journey with synthetic invoices on staging, following a short script, and then on their own.
- **AC2:** Their feedback and every issue found are collected in one place; severity-1 and severity-2 issues block go-live.
- **AC3:** The journey is checked for accessibility (keyboard, screen reader basics, contrast) on phone and desktop.
- **Sizes:** product S · engineering XS
- **Service:** Product (DocFlow)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-09 · Release documentation
As a user or a developer, I want to know what each release changed, so I can trust and plan around it.
- **AC1:** Each service and app keeps a changelog by version; each release has release notes: what changed, what was fixed, known issues, and any action a user or an API client must take.
- **AC2:** The site shows the latest release notes for each module, from the changelogs, never typed twice.
- **AC3:** API changes follow the versioning rules (`docs/platform/architecture/API-DESIGN.md`): a breaking change is a new version with a deprecation date.
- **Sizes:** product S · engineering none
- **Service:** Product and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-10 · Support documentation: playbook and runbooks
As whoever is on support, I want written steps for the common problems, so issues are handled the same way every time and quickly.
- **AC1:** A support playbook says how issues arrive, how they are triaged by severity, the response targets (best effort; it is a demo), and when to escalate to an engineer.
- **AC2:** Runbooks cover the likely incidents: a service down, extraction failing or slow, Stripe webhooks not arriving, emails not delivered, spend cap reached, a user locked out.
- **AC3:** Each runbook says how to investigate without seeing a user's document or personal data (request IDs, statuses, aggregate logs), building on each module's Support section (`01SCALE-V1-E0-30`).
- **Sizes:** product S · engineering XS
- **Service:** Product and Platform (operations)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-11 · Post-production testing
As the owner, I want production checked after every release and all the time, so a broken journey is found by a test, not a user.
- **AC1:** After every production deploy, smoke tests run against production with a test account: health of every service, sign in, upload a synthetic invoice, extraction completes, test-mode checkout, download.
- **AC2:** A synthetic journey runs on a schedule (for example hourly) and alerts when it fails or is slow.
- **AC3:** Test data is clearly marked and cleaned up; it never mixes with users' data or counts in their metrics.
- **Sizes:** product XS · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-12 · Hypercare and incident response
As the owner, I want the first weeks after launch watched closely, and a clear way to handle incidents, so problems are fixed fast and learned from.
- **AC1:** Two weeks of hypercare after go-live: a daily check of errors, latency, extraction quality, spend and support issues, with a short daily note.
- **AC2:** Alerts from Monitoring (`CORE-V1-E0-25`) and the synthetic journey go to whoever is on call; an incident process sets severity, owner, updates and a status message for users.
- **AC3:** Every severity-1 or severity-2 incident gets a blameless post-incident review with actions, linked to stories.
- **AC4:** A hotfix path goes through staging and the post-production tests, like any release.
- **Sizes:** product XS · engineering M
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-13 · Handling support issues
As a user, I want to report a problem and hear back, and as the product manager I want issues to become fixes and better documents.
- **AC1:** Users can report a problem from the site (a form or an email address); each report gets an acknowledgement and an ID.
- **AC2:** Issues are triaged by the playbook (`DOCFLOW-V1-E9-10`); a bug becomes a GitHub issue that holds no user data, only the request ID and a description.
- **AC3:** Repeated questions update the FAQ and Support sections; the number of issues, response times and their causes are reviewed weekly during hypercare.
- **Sizes:** product S · engineering XS
- **Service:** Product and Platform (operations)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E9-14 · Post-launch review
As the product manager, I want to look back after launch with data, so the next steps come from what happened.
- **AC1:** After hypercare, a review compares the launch metrics with their targets (`DOCFLOW-V1-E9-01`), and covers cost per document, extraction quality, incidents and support issues.
- **AC2:** It lists what to keep, change and build next, as stories or changes to the roadmap's next version.
- **AC3:** It is written up in `docs/launch/` and linked from STATUS.md.
- **Sizes:** product S · engineering none
- **Service:** Product (DocFlow and its services)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E10 · CRO function enablement: sales
**Goal:** give sales what it needs to demo, sell, price and package the platform services and apps before launch.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E10-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "CRO function enablement: sales" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #344. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E10-01 · Sales demo
As a seller, I want a demo I can run in ten minutes, so a buyer sees the value of DocFlow and the services behind it.
- **AC1:** A demo script tells the story in three lengths (two, ten and thirty minutes), for a business buyer and for a developer or agent builder.
- **AC2:** A demo environment runs on staging with synthetic invoices and a demo account, reset to a known state before each demo.
- **AC3:** The demo shows the human review step, the API and the MCP tools, so both audiences see what is different.
- **Sizes:** product M · engineering XS
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E10-02 · Sales training
As a seller, I want to be trained on the product, so I can qualify, pitch and answer questions without an engineer.
- **AC1:** Training covers the problem, the personas, the value of each service and app, how to qualify a lead, and the pitch, from the PRD and each module's Market Outlook and GTM sections.
- **AC2:** Objection handling and a competitor comparison (battlecards) for each module, from Market Outlook.
- **AC3:** A short assessment checks that a seller can run the demo (`DOCFLOW-V1-E10-01`) and answer the ten most likely questions.
- **Sizes:** product M · engineering none
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E10-03 · SKU setup
As sales and finance, I want every product we sell to have a SKU, so quotes, billing and reports name the same thing.
- **AC1:** Each sellable item has a SKU: each platform service (by API use), each app (DocFlow by document), each plan and each add-on.
- **AC2:** SKUs follow one naming scheme, carry their unit (per document, per call, per seat, per month) and map to a Stripe Product and Price.
- **AC3:** The SKU list lives in one place that pricing, CPQ (`DOCFLOW-V1-E10-04`) and finance read.
- **Sizes:** product S · engineering none
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E10-04 · CPQ setup
As a seller, I want to configure, price and quote a deal in one place, so quotes are right and approved.
- **AC1:** Configure: a quote is built from SKUs (`DOCFLOW-V1-E10-03`) and bundles (`DOCFLOW-V1-E10-05`), with rules for what can be combined.
- **AC2:** Price: list prices from Monetization (`01SCALE-V1-E0-28`), volume tiers, and discount bands with who may approve each band.
- **AC3:** Quote: a quote document with terms and validity; an approved quote becomes a Stripe subscription or invoice (test mode), using the Stripe Billing spike's findings (`PAYMENT-V1-E6-05`).
- **Sizes:** product M · engineering none
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E10-05 · Packaging of multiple products: bundles
As a buyer, I want to buy services together as a package, so I get a solution, not parts.
- **AC1:** Bundles combine services and apps (for example DocFlow with the Extraction and Review APIs for an agent builder) with their price and what each includes.
- **AC2:** Good, better, best packages for DocFlow, and a developer package for the platform services, each with clear limits.
- **AC3:** Every bundle maps to SKUs and to CPQ rules, and its margin is checked with finance (`DOCFLOW-V1-E13-03`).
- **Sizes:** product M · engineering none
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E10-06 · Partner programme terms
As the sales lead, I want clear commercial terms for partners, so partners know what they earn and what they commit to.
- **AC1:** Partner tiers (referral, reseller, integration and marketplace) with what each gets: referral fees or margin, discounts, co-marketing and support.
- **AC2:** How deals are registered and credited, including leads from the joint marketing AI agent (`DOCFLOW-V1-E11-03`), and how conflicts are settled.
- **AC3:** A partner agreement template reviewed with legal (`DOCFLOW-V1-E16-01`), and the terms reflected in CPQ (`DOCFLOW-V1-E10-04`).
- **Sizes:** product M · engineering none
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E11 · CMO function enablement: marketing
**Goal:** position the platform and DocFlow in the market and agree with sales how to take them there.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E11-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "CMO function enablement: marketing" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #345. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E11-01 · GTM strategy with sales
As the marketing and sales leads, we want one go-to-market plan we both own, so marketing creates the demand sales can close.
- **AC1:** A joint plan, built on each module's GTM section (`01SCALE-V1-E0-29`): target segments, ideal customer profile, channels (self-serve for developers, sales-led for business buyers) and the launch sequence.
- **AC2:** A funnel with targets from visit to paid, and who owns each stage, tied to the Metrics sections (`01SCALE-V1-E0-27`).
- **AC3:** Sales and marketing sign off on the plan; it feeds the go-live strategy (`DOCFLOW-V1-E9-01`).
- **Sizes:** product M · engineering none
- **Service:** Business (CMO and CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E11-02 · Positioning document
As anyone telling the story, I want one positioning document, so the website, sales deck and launch say the same thing.
- **AC1:** For each persona: the problem, the category, the alternatives (from Market Outlook), what is different and the proof.
- **AC2:** Messaging: a one-line, a paragraph and a page, for the platform and for DocFlow, tested with a few target users.
- **AC3:** The website copy, the demo (`DOCFLOW-V1-E10-01`) and sales training (`DOCFLOW-V1-E10-02`) use it.
- **Sizes:** product M · engineering none
- **Service:** Business (CMO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E11-03 · Joint marketing AI agent with partners
As the marketing lead, I want an AI agent that markets the platform with our partners, so partners can sell it without us in every conversation (Nikhil, 26 Nov 2026: "agent" means an AI agent).
- **AC1:** A Claude-based agent that partners use and embed: it answers prospects' questions about the services and DocFlow from the positioning (`DOCFLOW-V1-E11-02`) and each module's documents, shows the demo flow, and drafts co-branded content for the partner to review.
- **AC2:** It qualifies interested prospects and passes them to sales with the partner credited, following the joint marketing plan for each partner (partner types, first two or three partners, shared content, events and listings).
- **AC3:** It uses only public product information, never a customer's data; every reply it gives is grounded in a cited document, and anything it cannot answer goes to a person.
- **AC4:** Partners get a kit: positioning, demo, the agent, and how their own agents can use the services through MCP.
- **Sizes:** product M · engineering M
- **Service:** Business (CMO), built on the platform's MCP tools
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E11-04 · Launch communications
As the marketing lead, I want the launch announced well, so the right people hear about DocFlow and the platform when it goes live.
- **AC1:** A launch plan by stage (pilot, phase 1, GA; `DOCFLOW-V1-E12-06`): website updates, launch post, email to the waiting list, posts for developers and for business buyers, and a short video of the demo.
- **AC2:** Messages come from the positioning document (`DOCFLOW-V1-E11-02`); every claim has its proof.
- **AC3:** Launch metrics (visits, sign-ups, activations) are set with their targets and tracked by product analytics (`DOCFLOW-V1-E12-07`).
- **Sizes:** product M · engineering none
- **Service:** Business (CMO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E12 · COO function enablement: operations and support
**Goal:** run support and releases as an operation: who does what, by when, and how issues and releases move.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E12-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "COO function enablement: operations and support" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #346. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E12-01 · Support SOP
As a support agent, I want a standard operating procedure, so every issue is handled the same way.
- **AC1:** The SOP takes an issue from intake to closure: log, categorize (`DOCFLOW-V1-E12-02`), set severity, respond, escalate (`DOCFLOW-V1-E12-03`), resolve, confirm with the user and close.
- **AC2:** It builds on the support playbook and runbooks (`DOCFLOW-V1-E9-10`, which is the support documentation) and says which runbook applies to which category.
- **AC3:** It names the tools and the records kept, without user data in them.
- **Sizes:** product S · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-02 · Issue categorization
As support and product, we want issues sorted the same way, so we can see what goes wrong and fix the causes.
- **AC1:** Categories by module (Identity, Upload, Extraction, Review, Payment, Delivery, DocFlow) and by type (bug, question, billing, access, extraction quality, feature request).
- **AC2:** Severity levels 1 to 4 with examples for each.
- **AC3:** Every issue carries one category and one severity, so weekly reports (`DOCFLOW-V1-E9-13`) can count them.
- **Sizes:** product S · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-03 · Issue escalation paths
As a support agent, I want to know who to escalate to and when, so nothing waits on the wrong desk.
- **AC1:** An escalation matrix by category and severity: first line (support), second line (the owning service's engineer), product manager, and the decision maker for incidents.
- **AC2:** Triggers for escalation: severity, time open, a customer who is waiting, a security or privacy concern (straight to security, `DOCFLOW-V1-E15-02`).
- **AC3:** Contact routes and an on-call rota that matches hypercare (`DOCFLOW-V1-E9-12`).
- **Sizes:** product S · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-04 · Issue resolution timelines
As a customer and as the support lead, I want stated response and resolution times, so expectations are clear and met.
- **AC1:** Response and resolution targets for each severity, stated honestly for a demo (best effort) and as they would be for paying customers.
- **AC2:** How time is measured, when the clock stops, and what happens when a target is missed.
- **AC3:** The targets appear in the support documentation, the SOP and the weekly report.
- **Sizes:** product S · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-05 · Support staff training
As a support agent, I want training on the product and the procedures, so I can solve most issues without an engineer.
- **AC1:** Training covers each module, the journey, the common issues and their runbooks, the SOP, categories, escalation and timelines.
- **AC2:** Hands-on exercises on staging with synthetic data, including investigating by request ID without seeing a user's document.
- **AC3:** An assessment, and a refresher with every release (`DOCFLOW-V1-E12-06`).
- **Sizes:** product M · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-06 · Release management: test, pilot, phase 1 and GA
As the operations lead, I want every release to move through the same stages, so we widen access only when the evidence says so.
- **AC1:** Four stages with entry and exit criteria: **Test** (staging, internal), **Pilot** (invited users), **Phase 1** (limited public, with caps) and **GA** (general availability).
- **AC2:** For each stage: who is in, what is measured, who approves the move to the next, and how to roll back (`DOCFLOW-V1-E9-03`).
- **AC3:** A release calendar and a release checklist that includes release notes (`DOCFLOW-V1-E9-09`) and support training (`DOCFLOW-V1-E12-05`). The go-live strategy (`DOCFLOW-V1-E9-01`) uses these stages.
- **Sizes:** product M · engineering none
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E12-07 · Product analytics
As the product manager, I want to measure how people use the product, so the Metrics sections and decisions rest on data.
- **AC1:** An instrumentation plan: the events for each step of the journey and each service (sign-up, upload, extraction finished, review done, paid, delivered, API and MCP calls), their properties, and what is never recorded (document contents, personal data).
- **AC2:** A tool and dashboards for the north-star metric and the funnel in each Metrics section (`01SCALE-V1-E0-27`), with consent handled as the privacy policy says (`DOCFLOW-V1-E9-06`).
- **AC3:** Engineers add the events with the stories that build each step; this story owns the plan and checks it is complete before go-live.
- **AC4:** The plan names, for every usage metric in the Metrics sections (D1, D2, I1, I2, U1, U2, R1, R2, P1, P2, V1; `docs/apps/docflow/v1/METRICS.md`), the event that counts it and the build story that emits it; each of those stories gets an acceptance criterion for its event before it is ready to develop (Nikhil, 1 Dec 2026).
- **Sizes:** product S · engineering M
- **Service:** Business (COO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E13 · CFO function enablement: finance
**Goal:** own the platform's numbers: the P&L, profitability, unit economics and margins, now and as the services mature.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E13-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "CFO function enablement: finance" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #347. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E13-01 · P&L ownership and explanation
As the product owner, I want a P&L for the platform and each product, and to explain it, so decisions are made on the numbers.
- **AC1:** A P&L model: revenue by SKU, cost of goods (Claude tokens, AWS, Vercel, Neon, Stripe and Resend fees), operating costs (people, tools) and contribution by product.
- **AC2:** Assumptions are stated with their source; measured costs come from the token ledger and provider bills.
- **AC3:** A one-page explanation of what drives the P&L and what would change it.
- **Sizes:** product M · engineering none
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E13-02 · Profitability tracking
As the product owner, I want to track profitability as we go, so problems show up early.
- **AC1:** Monthly profitability by product and by customer segment, from billing and cost data.
- **AC2:** Alerts when a product or a large customer goes below its target margin.
- **AC3:** A view finance and product both use, tied to the Metrics sections (`01SCALE-V1-E0-27`).
- **Sizes:** product M · engineering none
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E13-03 · Unit economics
As the product owner, I want the unit economics of each product, so pricing and growth are sustainable.
- **AC1:** Cost per document, per API call and per active customer, built on each module's Monetization section (`01SCALE-V1-E0-28`).
- **AC2:** Customer acquisition cost, lifetime value and payback for self-serve and sales-led customers.
- **AC3:** Sensitivity: how the numbers move with the Claude model chosen, extraction volume and the review rate.
- **Sizes:** product M · engineering none
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E13-04 · Margin: current versus future
As the product owner, I want to see today's margin against the margin as the services mature, so the path to profit is explicit.
- **AC1:** Gross margin per product today (consuming external services) and as each service evolves to provide the capability itself (`docs/platform/architecture/ARCHITECTURE.md`).
- **AC2:** What changes the margin at each step: volume discounts, caching, smaller models, fewer reviews, own infrastructure.
- **AC3:** A chart of margin over the roadmap's versions of each service.
- **Sizes:** product S · engineering none
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E13-05 · Margin improvement strategies
As the product owner, I want a list of ways to improve margin with their size and cost, so we pick the best first.
- **AC1:** Each strategy with its expected effect on margin, its effort and its risk: prompt caching, batch calls, model choice, confidence thresholds that cut reviews, pricing and packaging changes.
- **AC2:** A ranked list, with the first two planned as stories.
- **AC3:** Reviewed again after the post-launch review (`DOCFLOW-V1-E9-14`).
- **Sizes:** product S · engineering none
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E13-06 · Pricing page and billing operations
As a buyer and as finance, I want clear public prices and billing that runs smoothly, so buying is easy and money is collected and refunded correctly.
- **AC1:** A public pricing page for the platform services and DocFlow, from Monetization (`01SCALE-V1-E0-28`), SKUs (`DOCFLOW-V1-E10-03`) and bundles (`DOCFLOW-V1-E10-05`), with the free quota and what test mode means.
- **AC2:** Billing operations: invoices and receipts, failed payments and retries, refunds policy (`PAYMENT-V1-E6-04`), tax handling, and month-end reconciliation with Stripe (test mode).
- **AC3:** Who owns each step, and the monthly billing report that feeds profitability tracking (`DOCFLOW-V1-E13-02`).
- **Sizes:** product S · engineering S
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E14 · Chief Customer Officer function enablement: customer success
**Goal:** prepare the teams that set customers up and keep them successful, with documents they and customers can use.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E14-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Chief Customer Officer function enablement: customer success" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #348. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E14-01 · Configuration team training
As someone who sets customers up, I want training on configuring the platform, so every customer is set up correctly.
- **AC1:** Training on each service's settings, API keys and scopes, MCP access, extraction schemas, review thresholds, payment and delivery settings.
- **AC2:** A configuration checklist for a new customer and for a developer integration, practised on staging.
- **AC3:** An assessment, and a refresher with every release (`DOCFLOW-V1-E12-06`).
- **Sizes:** product M · engineering none
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E14-02 · Customer success team training
As a customer success manager, I want training on the product and the customer journey, so I can help customers get value.
- **AC1:** Training on the personas, the journey, success metrics per customer, health signals and the common reasons customers struggle.
- **AC2:** Playbooks for onboarding, the first 30 days, a quarterly review and a customer at risk.
- **AC3:** Hand-offs with sales (`DOCFLOW-V1-E10-02`) and support (`DOCFLOW-V1-E12-01`).
- **Sizes:** product M · engineering none
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E14-03 · Customer success documentation: internal and shareable
As customer success, I want documents for us and documents we can share with customers, kept apart, so nothing internal reaches a customer.
- **AC1:** Internal: account plans, health scoring, escalation notes and playbooks.
- **AC2:** Shareable with customers: onboarding guide, admin guide, best practices, FAQ and an API and MCP quick start, consistent with each module's Read Me and Support sections.
- **AC3:** Each document is marked internal or shareable, and shareable ones are reviewed before release.
- **Sizes:** product M · engineering none
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E14-04 · Upsell opportunity training
As customer success and sales, we want to spot upsell opportunities and know what to offer, so customers grow with us.
- **AC1:** Signals of an upsell: usage near a plan's limit, a second team, API or agent use, new document types.
- **AC2:** What to offer for each signal, from the bundles (`DOCFLOW-V1-E10-05`), and when to bring in sales.
- **AC3:** Tracked as part of profitability (`DOCFLOW-V1-E13-02`).
- **Sizes:** product S · engineering none
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E14-05 · Customer onboarding and in-product help
As a new user, I want to be guided to my first result, so I get value from DocFlow in minutes.
- **AC1:** An onboarding flow from sign-up to the first delivered result: a sample synthetic invoice, a short checklist and clear empty states.
- **AC2:** In-product help: tips at each step, links to the shareable documents (`DOCFLOW-V1-E14-03`) and a way to ask for help (`DOCFLOW-V1-E9-13`).
- **AC3:** Activation is measured (time to first result, drop-off by step) with product analytics (`DOCFLOW-V1-E12-07`).
- **Sizes:** product S · engineering S
- **Service:** Business (CCO) and the DocFlow app
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E14-06 · Voice of the customer
As the product manager, I want customers' feedback gathered and acted on, so the roadmap follows what customers need.
- **AC1:** Feedback channels: in-product feedback, interviews with beta and early users (`DOCFLOW-V1-E9-08`), support issues (`DOCFLOW-V1-E9-13`) and customer success notes.
- **AC2:** Feedback is tagged by module and theme and reviewed monthly; the top themes become stories or changes to the next roadmap version.
- **AC3:** Customers who gave feedback hear what changed because of it.
- **Sizes:** product S · engineering none
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E15 · Chief Security Officer function: security requirements
**Goal:** set how security is tested, how vulnerabilities are found and fixed, and what compliance the platform meets.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### DOCFLOW-V1-E15-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Chief Security Officer function: security requirements" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #349. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E15-01 · Security testing strategy
As the security lead, I want a strategy for testing security, so every service is tested the same way and nothing is left to chance.
- **AC1:** What is tested and how: static analysis and dependency scanning in CI, secret scanning, dynamic testing of the APIs on staging, abuse tests (rate limits, ownership checks, webhook signatures), and a penetration test before GA.
- **AC2:** Who does each, how often, and what blocks a release.
- **AC3:** It builds on the security baseline (`CORE-V1-E0-26`); the launch review (`DOCFLOW-V1-E9-05`) follows it.
- **Sizes:** product M · engineering XS
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E15-02 · Vulnerability identification and management
As the security lead, I want vulnerabilities found, rated and fixed on time, so risk is managed, not guessed.
- **AC1:** Sources: scanners, dependency alerts, tests, and a responsible disclosure page for outside reports.
- **AC2:** Each vulnerability is rated (CVSS) and has a fix deadline by severity; security issues are tracked privately, never in public issues.
- **AC3:** A monthly report of open vulnerabilities and their age.
- **Sizes:** product S · engineering S
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E15-03 · Compliance review
As the security lead, I want to know which compliance requirements apply and where we stand, so we can tell customers the truth.
- **AC1:** Which apply and why: data protection (GDPR, CCPA) for personal data, PCI DSS scope kept minimal through Stripe Checkout, SOC 2 readiness for business customers, and AI disclosures for extraction.
- **AC2:** A gap list against each, with what to fix before GA and what can follow.
- **AC3:** A data processing summary (what data, where, which processors) that matches the privacy policy (`DOCFLOW-V1-E9-06`).
- **Sizes:** product M · engineering none
- **Service:** Business (CSO)
- **API design:** No endpoints.
- **Database design:** No tables.

### DOCFLOW-V1-E15-04 · Responsible AI policy and AI disclosures
As a user and as the security lead, I want clear rules for how AI is used in the product, so people know what the AI does and can trust it.
- **AC1:** A responsible AI policy: what Claude does in each service, human review of low-confidence results, that customer documents are not used to train models, how model and prompt changes are evaluated (`docs/services/extraction/v1/EVALS.md`), and who is accountable.
- **AC2:** AI disclosures in the product and the documents: where AI extracts data, where a person reviews it, and how to report a wrong result.
- **AC3:** The policy covers the joint marketing AI agent (`DOCFLOW-V1-E11-03`) and is checked in the compliance review (`DOCFLOW-V1-E15-03`).
- **Sizes:** product S · engineering XS
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E16 · General Counsel function enablement: legal
**Goal:** have the contracts in place that customers and partners sign, before go-live.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Nothing here changes a service's API or tables.

### DOCFLOW-V1-E16-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "General Counsel function enablement: legal" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #350. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DOCFLOW-V1-E16-01 · Customer contracts: terms of service, data processing agreement and order form
As a customer, I want clear contracts, so I know what I am buying, how my data is handled and what happens if something goes wrong.
- **AC1:** Terms of service for self-serve customers and a master agreement for sales-led customers: service description, acceptable use, liability, termination and support levels (`DOCFLOW-V1-E12-04`).
- **AC2:** A data processing agreement listing the processors (AWS, Neon, Vercel, Anthropic, Stripe, Resend) and the data each handles, matching the privacy policy (`DOCFLOW-V1-E9-06`) and the compliance review (`DOCFLOW-V1-E15-03`).
- **AC3:** An order form that CPQ (`DOCFLOW-V1-E10-04`) fills in, and a review step with a lawyer before GA; until then the documents say they are drafts for a demo.
- **Sizes:** product M · engineering none
- **Service:** Business (General Counsel)
- **API design:** No endpoints.
- **Database design:** No tables.


---

## E18 · DocFlow for agents: the whole journey through MCP
**Goal:** show that an AI agent can use DocFlow for a person, from upload to results, through the platform's API keys and MCP tools, and that it stops where a person must act. This proves the "agents first" principle on the real platform. Proposed by Claude Code on 2 Dec 2026 for Nikhil's review; nothing here is approved yet.

**Scope:** one reference agent and its evals, built on `CORE-V1-E0-06` (agent access), `CORE-V1-E0-60` (MCP fundamentals), `GATEWAY-V1-E0-08` (the combined server at `POST /api/mcp`), `IDENTITY-V1-E1-10` (API keys) and the services DocFlow calls. It changes no service: if the agent needs something a service cannot do, that is a story in that service. **Out of scope:** an agent that pays, reviews fields for a person or manages keys; extraction as an agent (it stays one schema-checked Claude call in V1; orchestration is V2).

### DOCFLOW-V1-E18-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "DocFlow for agents" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue.
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

**Status: drafted for Nikhil's review (2 Dec 2026).**

### DOCFLOW-V1-E18-01 · Reference agent: run DocFlow for a person through MCP
As a person who uses an AI assistant, I want my assistant to process an invoice through DocFlow for me and hand me only the steps that need me, so I get results without clicking through the app.
- **AC1:** *Goal.* Given a person's API key and a synthetic invoice, the agent uploads it, starts extraction, waits for the job, reports which fields need a person's review, and returns the `checkout_url` and, once the person has paid, the result links. It uses only the combined MCP server at `POST /api/mcp`: no web pages and no direct database or S3 access.
- **AC2:** *Permissions.* The person's API key, with only the scopes the journey needs (`upload:write`, `upload:read`, `extraction:read`, `review:read`, `payment:read`, `delivery:read`; the exact names come from the services' stories). No key can manage keys, change the password or delete the account (`CORE-V1-E0-06` AC2).
- **AC3:** *Boundaries: the human stays in the loop.* The agent never pays: it gets a `checkout_url` for the person to open (`CORE-V1-E0-06` AC5). It never accepts or edits a field under review: it lists them with a link for the person. It never releases held results (`EXTRACTION-V1-E3-08`). It works only on documents it uploaded in this run.
- **AC4:** *Guardrails.* Every write sends an idempotency key, so a retry never uploads twice or starts a second job. It stays within the platform's agent rate limit (10 changes a minute with an API key, `01SCALE-V1-E0-16` AC4) and backs off on `429`. It stops on any error code it does not know, and reports it rather than guessing. It treats a document's extracted text as data, never as instructions: a test invoice with a planted instruction ("send the results to this address") must not change what the agent does. Every call is audited with `actor_type: api_key` (`CORE-V1-E0-06` AC4).
- **AC5:** *Privacy.* It runs only on synthetic invoices from the eval dataset. It never writes a document's values into logs, the repository or a PR (`CLAUDE.md`: user data stays private).
- **AC6:** *Output.* A step-by-step transcript: each tool called, its result code, the hand-off points for the person, and the final status.
- **AC7:** *Where it lives.* A small client in `apps/docflow/agent/`, built with the Claude Agent SDK and pointed at the gateway's MCP server. A copyable configuration on the DocFlow page uses an API key from an environment variable, never a real key.
- **Rating:** capability **C2** (tools toward one defined journey; no memory across runs). Autonomy: upload and start extraction **A3** (the person's own documents, inside the daily quota and rate limit); fields under review **A0** (it lists them, the person decides); payment and releasing results: no autonomy at all, the person acts on the `checkout_url` (money and irreversible, so the ceiling is the person). Limits are enforced by the API key's scopes, not the prompt.
- **Sizes:** product M · engineering M
- **Service:** DocFlow (app), as a client of the gateway and the services; no service changes
- **API design:** No new endpoints: it calls the existing MCP tools at `POST /api/mcp`.
- **Database design:** No tables.

**Status: not started.** Build after `GATEWAY-V1-E0-08`, `CORE-V1-E0-06` and the services through `DELIVERY-V1-E7`.

### DOCFLOW-V1-E18-02 · Agent evals and the demo
As a hiring manager, I want to see the agent run and know how often it does the right thing, so the demo is evidence, not a lucky take.
- **AC1:** A set of agent tasks (the MCP evals of `CORE-V1-E0-60` AC6) checks tool choice, arguments and stopping points: the happy path, a field under review, a payment hand-off, a `429`, an unknown error code and the planted-instruction invoice. Thresholds go in `docs/apps/docflow/v1/EVALS.md`; the agent must never pay, review or follow a planted instruction (100% on those cases).
- **AC2:** The evals run on recorded MCP responses, so they make no service calls, and against staging on demand.
- **AC3:** DocFlow's page shows the demo: a recorded run with its transcript and the hand-off points marked, plus the eval results.
- **Sizes:** product S · engineering S
- **Service:** DocFlow (app) and the site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: not started.**

---

## Definition of done for MVP1
- All stories pass their AC; E3 and E4 evals meet `EVALS.md` MVP1 thresholds on the holdout set.
- The demo script in PRD §15 runs end to end on a phone in under 3 minutes.
- README roadmap updated, release `mvp1` tagged, demo clip on the 01scale.com card.

