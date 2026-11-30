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

## Definition of done for MVP2
- All AC pass; MVP2 evals meet thresholds on the holdout set; the ASVS auth checklist is complete.
- No Cognito dependency left in code or environment variables.
- Demo: passkey sign-in → batch upload of 3 invoices → judge-flagged review → chat fix → enrichment accept → one-tap pay → push + SMS + email notifications.
