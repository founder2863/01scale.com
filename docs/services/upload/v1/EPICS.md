# Upload V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V1 epics file; content unchanged. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none.

---

## E2 · Document upload to S3 (MVP1 "b")
**Goal:** files go from the browser straight to a private S3 bucket, safely.

### UPLOAD-V1-E2-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Document upload to S3" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #333. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### UPLOAD-V1-E2-01 · S3 bucket and IAM
- **AC1:** The bucket has Block Public Access on, encryption on (SSE-S3), versioning off and a lifecycle rule that deletes objects after 30 days.
- **AC2:** CORS allows PUT and GET only from `https://01scale.com` and localhost.
- **AC3:** The app's IAM credentials allow only `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` and `s3:HeadObject` on this bucket, documented in `docs/infra/s3.md`.
- **Sizes:** product none · engineering S
- **Service:** Upload
- **API design:** No endpoints; infrastructure only.
- **Database design:** No schema change.

### UPLOAD-V1-E2-02 · Presigned upload URL
- **AC1:** `POST /api/upload/v1/files` with `{file_name, mime, size}` returns a presigned PUT URL valid for 5 minutes, with key `users/{userId}/{fileId}/original.{ext}`.
- **AC2:** Requests for file types other than PDF/PNG/JPG, or over 10 MB, are rejected with a clear message before any URL is issued.
- **AC3:** A file record is created with status `pending_upload`.
- **Sizes:** product XS · engineering M
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files` (signed in) — Create a file record and get a presigned upload URL. Body `{file_name, mime, size, accept?: {mimes[], max_bytes, max_pages}}` → `201 {file, upload: {url, method: "PUT", headers, expires_at}}`. Supports `Idempotency-Key`. Errors: `415` wrong type, `413` too large, `422`.
  - `GET /api/upload/v1/files/{fileId}` (signed in) — Get one file's details and status. → `200 {file: {id, file_name, mime, size_bytes, pages, status}}`. Errors: `404` (also for other users' files).
  - `DELETE /api/upload/v1/files/{fileId}` (signed in) — Delete a file and its stored object. → `204`.
  - `POST /api/docflow/v1/documents` (signed in) — Start the DocFlow process for one invoice: creates the document and its upload. Body `{file_name, mime, size}` → `201 {document, upload}`. Calls Upload `POST /files` with DocFlow's limits (PDF/PNG/JPG, 10 MB, 10 pages). Supports `Idempotency-Key`.
- **Database design:** `upload.files` (id, owner_id, s3_key, file_name, mime, size_bytes, pages, accept jsonb, status `pending_upload|ready|rejected|deleted`, rejection_reason, created_at). DocFlow: inserts `docflow.documents` with `file_id`.

### UPLOAD-V1-E2-03 · Upload confirmation and checks
- **AC1:** `POST /api/upload/v1/files/{fileId}/complete` confirms the object exists (HeadObject) and its size matches.
- **AC2:** The file's first bytes are checked to confirm the real type. A mismatch, or a PDF over 10 pages, marks the file `rejected` and deletes the object.
- **AC3:** If it passes, the file's status becomes `ready` and `file.uploaded` is audited. In DocFlow, the app then queues extraction (E3).
- **Sizes:** product XS · engineering S
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files/{fileId}/complete` (signed in) — Confirm the upload; the service verifies the stored file. → `200 {file}` with status `ready` or `rejected` (+ `rejection_reason`). Idempotent. Errors: `404`, `409` if the object is missing or the size differs.
  - `GET /api/upload/v1/files/{fileId}/download-url` (signed in) — A short-lived link to read the file. Query `filename?`, `disposition=inline|attachment` → `200 {url, expires_at}` (presigned GET, 5 minutes).
  - `POST /api/docflow/v1/documents/{documentId}/upload-complete` (signed in) — Confirm the upload and start extraction. → `200 {document}`. Calls Upload `complete`, then Extraction `POST /jobs`. Idempotent. Errors: `409` if the file was rejected.
- **Database design:** No new tables; sets `upload.files.status`, `pages`, `rejection_reason` and `docflow.documents.status`, `job_id`.

### UPLOAD-V1-E2-04 · Upload page UI
As Priya, I want to drag and drop or pick a file on my phone and see progress.
- **AC1:** Drag and drop on desktop and the file picker on mobile both work, including the camera option on phones.
- **AC2:** A progress bar shows upload percentage. On failure I see a retry button and a plain-language error.
- **AC3:** Once the file is uploaded and checked, the upload screen shows its preview (Upload's `FilePreview` component) while extraction starts in the background; "Continue" takes me to the document's extraction page, which shows the same preview beside the fields (Nikhil's decision on PR #65).
- **Note:** Uploaded files are deleted after 30 days. The person is not told beforehand (Nikhil's decision on #64).
- **Note:** Each upload is its own file. Pages of one invoice uploaded separately, for example several photos, are separate files and separate documents (Nikhil's decision on #64).
- **Sizes:** product XS · engineering M
- **Service:** Upload (UI component), used by the DocFlow app
- **API design:** No new endpoints. The Upload UI component calls `POST /files`, PUTs the file to S3 and calls `complete`. Inside DocFlow it is pointed at DocFlow's `POST /documents` and `upload-complete` instead.
- **Database design:** No schema change.

### UPLOAD-V1-E2-06 · Design: Upload API spec
As a product manager, I want Upload's API spec written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`API-SPEC.md`](API-SPEC.md) holds every endpoint with its inputs, constraints, behaviour, responses, error codes and a sample request and response, following `docs/process/DESIGN-RULES.md` and written with the `design-api-spec` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints: it documents them.
- **Database design:** No tables.
- **Sizes:** product M · engineering none

Issue #288. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-07 · Design: Upload data model
As a product manager, I want Upload's data model written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`DATA-MODEL.md`](DATA-MODEL.md) holds its entities, how they relate, the life of each record, what every field means and the business rules, following `docs/process/DESIGN-RULES.md` and written with the `design-data-model` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product S · engineering none

Issue #289. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-08 · Design: Upload schema
As a product manager, I want Upload's schema written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`SCHEMA.md`](SCHEMA.md) holds its tables, named constraints, indexes, grants, sample rows and common queries, matching the data model and checked with PGlite, following `docs/process/DESIGN-RULES.md` and written with the `design-schema` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product XS · engineering none

Issue #290. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-09 · Design: Upload user journeys
As a product manager, I want Upload's user journeys written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`USER-JOURNEYS.md`](USER-JOURNEYS.md) holds each journey step by step, what the person sees and what the system does, with what happens when something goes wrong, following `docs/process/DESIGN-RULES.md` and written with the `design-user-journey` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #291. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-10 · Design: Upload UI components
As a product manager, I want Upload's UI components written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`UI-COMPONENTS.md`](UI-COMPONENTS.md) holds each component it ships for apps: its purpose, inputs, states and the endpoint it calls, following `docs/process/DESIGN-RULES.md` and written with the `design-ui-components` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #292. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-11 · Design: Upload Read Me
As a product manager, I want Upload's Read Me written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`README.md`](README.md) holds what it is, why it exists, what is in and out of this version, how it works, a quick start and its configuration, following `docs/process/DESIGN-RULES.md` and written with the `design-readme` skill.
- **AC2:** It is written last, from the other design documents, and links to them.
- **AC3:** It is published on Upload's product page by `npm run site:data`.
- **Service:** Upload (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #293. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### UPLOAD-V1-E2-12 · Design: Upload MCP tools
As someone building an AI agent, I want Upload's MCP tools designed before they are built, so an agent knows what it may do for a person and what always needs the person.
- **AC1:** `docs/services/upload/v1/MCP.md` lists every tool on Upload's MCP server: its name, the operation it maps to (`operationId`), its scope, its inputs and outputs (from the API spec), whether it needs the person's approval, and a sample call.
- **AC2:** It says what an agent may never do through Upload: reach another user's files, or skip the checks that make a file ready.
- **AC3:** It follows the rules of `CORE-V1-E0-60` and is written with the `design-mcp` skill; the MCP section of the product page reads it (`01SCALE-V1-E0-16`).
- **AC4:** Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). A change it needs to an endpoint is proposed in that endpoint's story.
- **Service:** Upload
- **API design:** No new endpoints: the tools map to the endpoints in the API spec and are served at `POST /api/upload/mcp` (`CORE-V1-E0-06`). Building them stays with `CORE-V1-E0-06` and each endpoint's story.
- **Database design:** No tables.
- **Sizes:** product S · engineering S

Issue #355. **Status: not started.**

