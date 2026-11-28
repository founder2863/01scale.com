# LLM Extraction V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E9 · Multi-document support (MVP2 "b") — `llm`
**Goal:** process batches in parallel with a visible, recoverable pipeline.

### EXTRACTION-V2-E9-02 · LangGraph orchestrator on Lambda — L
- **AC1:** A Python LangGraph graph `batch_pipeline` (nodes: plan → extract (fan-out) → validate → judge (E10) → aggregate) is deployed on AWS Lambda as the Extraction service's worker and triggered by the service's API through a queue (SQS). The Extraction API contract does not change.
- **AC2:** At most 3 documents run at once. Each document's state is saved after each node, so a retry resumes rather than restarts.
- **AC3:** One document failing doesn't fail the batch: that document is marked `failed` with a retry action, and the rest continue.
- **AC4:** Progress is written to Extraction's own schema. The job-group status endpoint shows per-job step and status, and DocFlow's batch page reads it.
- **AC5:** The decision record explains why there's a separate Lambda service rather than an in-app job.
- **Service:** LLM Extraction (Python on AWS Lambda)
- **API design:**
  - `POST /api/extraction/v1/job-groups` (signed in) — Run several extraction jobs as one group with a concurrency limit. Body `{jobs: [{file_id, schema, reference?}], max_concurrency: 3}` → `202 {group, jobs[]}`. One job failing does not fail the group.
  - `GET /api/extraction/v1/job-groups/{groupId}` (signed in) — Group status with each job's current step. → `200 {group, jobs: [{id, file_id, node, status}], summary: {extracted, failed, running}}`.
  - The Lambda pipeline is part of the Extraction service and writes to Extraction's own schema. DocFlow follows progress through `GET /job-groups/{groupId}` and the `extraction.job.*` events.
- **Database design:** `extraction.job_groups` (id, owner_id, max_concurrency, status, created_at); `extraction.jobs` adds group_id. `extraction.pipeline_runs` (id, job_id, node, status, state jsonb, attempt, updated_at) stores per-node checkpoints so a retry resumes.

---

## E10 · LLM as judge on extraction (MVP2 "c") — `llm`
**Goal:** a second, independent check that catches the extractor's mistakes.

### EXTRACTION-V2-E10-01 · Judge node — L
- **AC1:** For each extracted field, the judge gets the document, the field name and its value (not the extractor's reasoning) and returns `{verdict: correct|incorrect|unsure, reason, evidence_quote}`.
- **AC2:** It uses prompt `prompts/judge-field/v1.md` and a model set separately from the extractor's.
- **AC3:** Calls are batched (several fields per call, grouped by page) to keep the added time to 30% or less.
- **Service:** LLM Extraction
- **API design:** No new endpoints; the judge is a pipeline node inside Extraction.
- **Database design:** `extraction.field_judgements` (id, field_id → fields, verdict `correct|incorrect|unsure`, reason, evidence_quote, model, prompt_version, created_at).

### EXTRACTION-V2-E10-02 · Combined confidence and routing — M
- **AC1:** Final confidence = a documented formula of model confidence, rule checks and judge verdict (`incorrect` caps it at 0.2, `unsure` at 0.6). The formula is versioned.
- **AC2:** Review routing uses the combined score. The UI shows the judge's reason next to flagged fields.
- **Evals:** JDG-1 judge agreement, JDG-2 routing recall with judge, JDG-3 flag rate, JDG-4 bias checks, JDG-5 added latency.
- **Service:** LLM Extraction
- **API design:** No new endpoints. `Field` gains `judge: {verdict, reason, evidence_quote}` and `confidence_version`; DocFlow passes them on when it creates the review task.
- **Database design:** `extraction.fields` adds confidence_version; `confidence` now holds the combined score. `review.fields` adds judge_verdict, judge_reason (copied in when the task is created).

---

## E11 · Metadata enrichment and chat correction (MVP2 "d") — `llm`
**Goal:** add useful, cited context from the web and let users fix data in plain language, safely.

### EXTRACTION-V2-E11-01 · Research agent — L
- **AC1:** For each document, the agent searches the web (Claude web search tool) using only `vendor_name`, `vendor_address` and `vendor_tax_id` (an allow-list).
- **AC2:** It returns `vendor_website`, `vendor_address_normalized`, `vendor_category` and `vendor_registered` (yes/no/unknown). Each has `source_urls[]` and `retrieved_at`, and a value without a source is dropped.
- **AC3:** Amounts, bill-to details and line items are never included in queries, enforced in code and covered by a unit test.
- **Evals:** ENR-1 citation coverage, ENR-2 accuracy, ENR-3 PII leakage, ENR-4 abstention.
- **Service:** LLM Extraction
- **API design:**
  - `GET /api/extraction/v1/jobs/{jobId}/enrichment` (signed in) — Web-sourced vendor metadata with citations for a job. → `200 {data: [{name, value, source_urls[], retrieved_at}]}`.
- **Database design:** `extraction.enrichments` (id, job_id → jobs, name, value jsonb, source_urls text[] not empty, retrieved_at).
