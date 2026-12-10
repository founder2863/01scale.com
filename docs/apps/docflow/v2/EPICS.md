# DocFlow V2 — Epics and stories

Source: `docs/apps/docflow/v2/PRD.md`. Evals: `docs/services/extraction/v1/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/shared/v1/EPICS.md`). Moved here from the former `MVP2-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Same conventions as MVP1: one issue per story, AC in Given / When / Then, sizes S / M / L. Every story names the **Service** that owns it and carries an **API design** and a **Database design**; see `docs/platform/architecture/`.

---

## E9 · Batch upload and status
**Goal:** DocFlow's side of many documents at once.

### DOCFLOW-V2-E9-01 · Batch upload — M
- **AC1:** I can select or drop up to 10 files at once. Each is checked individually (type, size, pages), and rejected ones don't block the others.
- **AC2:** A `batches` row groups the documents, and each document has its own upload progress.
- **Service:** DocFlow app (files through Upload)
- **API design:**
  - `POST /api/docflow/v1/batches` (signed in) — Create a batch of up to 10 documents; each file is checked on its own. Body `{files: [{file_name, mime, size}]}` → `201 {batch, documents: [{document, upload} | {file_name, rejected_reason}]}`. Supports `Idempotency-Key`.
  - `POST /api/docflow/v1/batches/{batchId}/process` (signed in) — Start extraction for the batch once the uploads are confirmed. → `202 {batch}`. Calls Extraction `POST /job-groups`. Idempotent. Errors: `409` if no file is ready.
- **Database design:** `docflow.batches` (id, owner_id, job_group_id, status `uploading|processing|needs_review|reviewed|paid|failed`, created_at). `docflow.documents` adds batch_id → batches null, excluded boolean default false.

### DOCFLOW-V2-E9-03 · Batch status page — S
- **AC1:** `/batches/{id}` shows each document as a card with its status and step, updating live via polling.
- **AC2:** A summary line reads "8 extracted · 1 needs review · 1 failed".
- **Evals:** MD-1 batch completeness, MD-2 batch latency, MD-3 accuracy in batch vs alone.
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/batches` (signed in) — List my batches. Query `cursor`, `limit` → `200 {data: [Batch], next_cursor}`.
  - `GET /api/docflow/v1/batches/{batchId}` (signed in) — Batch status with each document's step and status. → `200 {batch, documents: [{id, file_name, step, status}], summary: {extracted, needs_review, failed}}`.
- **Database design:** No schema change.

---

## E12 · Multi-document review and outputs (MVP2 "e")

### DOCFLOW-V2-E12-01 · Tabbed review — M
- **AC1:** One tab per document, each with a badge showing flagged fields left. "Next flagged" jumps across tabs.
- **AC2:** "Complete batch review" stays disabled until all documents are resolved; a document can be left out of the batch if it's unwanted.
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/batches/{batchId}/review` (signed in) — Review state across a batch: flagged fields left per document. → `200 {documents: [{id, file_name, review_task_id, flagged_remaining, excluded}], next_flagged: {document_id, field_id}?, can_complete}`.
  - `PATCH /api/docflow/v1/batches/{batchId}/documents/{documentId}` (signed in) — Leave a document out of the batch (or put it back). Body `{excluded: boolean}` → `200 {document}`.
  - `POST /api/docflow/v1/batches/{batchId}/complete-review` (signed in) — Complete the batch review and build the batch outputs. → `200 {batch}`. Errors: `409` with `unresolved_documents[]`.
- **Database design:** No new tables; uses `docflow.documents.excluded` and `docflow.batches.status`.

### DOCFLOW-V2-E12-02 · Batch outputs — M
- **AC1:** Outputs are per-document JSON, `batch.json` (an array with a batch metadata block), `batch.csv` (with a `document_id` column) and `batch.zip` (one CSV per document plus the JSON files).
- **AC2:** The JSON and CSV preview has a tab per document plus a "Combined" tab.
- **AC3:** CSV injection protection and the encoding rules from DOCFLOW-V1-E5-02 also apply here.
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/batches/{batchId}/outputs` (signed in) — The outputs available for a batch. → `200 {version, locked, formats: ["json", "csv", "zip"]}`.
  - `GET /api/docflow/v1/batches/{batchId}/outputs/{format}/preview` (signed in) — Preview the combined JSON or CSV. `format = json|csv` → `200` inline content.
  - `GET /api/docflow/v1/batches/{batchId}/outputs/{format}/download` (signed in) — Download batch.json, batch.csv or batch.zip. → `302` to an Upload `download-url`. Errors: `402` until paid.
- **Database design:** No tables: like single documents, batch results (JSON, CSV and the zip) are built on demand from each document's Review values and never stored (ARCHITECTURE.md §12.8).

---

## E18 · DocFlow for agents: the whole journey through MCP
**Goal:** show that an AI agent can use DocFlow for a person, from upload to results, through the platform's API keys and MCP tools, and that it stops where a person must act. This proves the "agents first" principle on the real platform. Proposed by Claude Code on 2 Dec 2026 for Nikhil's review; nothing here is approved yet.

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for DocFlow V1; the MCP tools and their evals stay in V1 (`CORE-V1-E0-06`, `CORE-V1-E0-60`). Moved from V1 with its number kept.

**Scope:** one reference agent and its evals, built on `CORE-V1-E0-06` (agent access), `CORE-V1-E0-60` (MCP fundamentals), `GATEWAY-V1-E0-08` (the combined server at `POST /api/mcp`), `IDENTITY-V1-E1-10` (API keys) and the services DocFlow calls. It changes no service: if the agent needs something a service cannot do, that is a story in that service. **Out of scope:** an agent that pays, reviews fields for a person or manages keys; extraction as an agent (it stays one schema-checked Claude call in V1; orchestration is V2).

### DOCFLOW-V2-E18-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "DocFlow for agents" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue.
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

**Status: drafted for Nikhil's review (2 Dec 2026).**

### DOCFLOW-V2-E18-01 · Reference agent: run DocFlow for a person through MCP
As a person who uses an AI assistant, I want my assistant to process an invoice through DocFlow for me and hand me only the steps that need me, so I get results without clicking through the app.
- **AC1:** *Goal.* Given a person's API key and a synthetic invoice, the agent uploads it, starts extraction, waits for the job, reports which fields need a person's review, and returns the `checkout_url` and, once the person has paid, the result links. It uses only the combined MCP server at `POST /api/mcp`: no web pages and no direct database or S3 access.
- **AC2:** *Permissions.* The person's API key, with only the scopes the journey needs (`upload:write`, `upload:read`, `extraction:read`, `review:read`, `payment:read`, `delivery:read`; the exact names come from the services' stories). No key can manage keys, change the password or delete the account (`CORE-V1-E0-06` AC2).
- **AC3:** *Boundaries: the human stays in the loop.* The agent never pays: it gets a `checkout_url` for the person to open (`CORE-V1-E0-06` AC5). It never accepts or edits a field under review: it lists them with a link for the person. It never releases held results (`EXTRACTION-V1-E3-08`). It works only on documents it uploaded in this run.
- **AC4:** *Guardrails.* Every write sends an idempotency key, so a retry never uploads twice or starts a second job. It stays within the platform's agent rate limit (10 changes a minute with an API key, `01SCALE-V1-E0-16` AC4) and backs off on `429`. It stops on any error code it does not know, and reports it rather than guessing. It treats a document's extracted text as data, never as instructions: a test invoice with a planted instruction ("send the results to this address") must not change what the agent does. Every call is audited with `actor_type: api_key` (`CORE-V1-E0-06` AC4).
- **AC5:** *Privacy.* It runs only on synthetic invoices from the eval dataset. It never writes a document's values into logs, the repository or a PR (`CLAUDE.md`: user data stays private).
- **AC6:** *Output.* A step-by-step transcript: each tool called, its result code, the hand-off points for the person, and the final status.
- **AC7:** *Where it lives.* A small client in `apps/docflow/agent/`, built with the Claude Agent SDK and pointed at the gateway's MCP server. A copyable configuration on the DocFlow page uses an API key from an environment variable, never a real key.
- **Design:** persona, will do, will never do and maturity in `01SCALE-V2-E19-08`.
- **Sizes:** product M · engineering M
- **Service:** DocFlow (app), as a client of the gateway and the services; no service changes
- **API design:** No new endpoints: it calls the existing MCP tools at `POST /api/mcp`.
- **Database design:** No tables.

**Status: not started.** Build after `GATEWAY-V1-E0-08`, `CORE-V1-E0-06` and the services through `DELIVERY-V1-E7`.

### DOCFLOW-V2-E18-02 · Agent evals and the demo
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

## Definition of done for MVP2
- All AC pass; MVP2 evals meet thresholds on the holdout set; the ASVS auth checklist is complete.
- No Cognito dependency left in code or environment variables.
- Demo: passkey sign-in → batch upload of 3 invoices → judge-flagged review → chat fix → enrichment accept → one-tap pay → push + SMS + email notifications.
