# Delivery V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V1 epics file; content unchanged. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none.

---

## E7 · Success, download and email (MVP1 "g")
**Goal:** the user gets their files immediately and has a record by email.

### DELIVERY-V1-E7-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Success, download and email" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #338. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### DELIVERY-V1-E7-03 · Email delivery
- **AC1:** When the order is paid (triggered by the webhook, not the browser), an email is sent via Resend within 60 seconds. It contains the document name, amount paid and a link to `/documents/{id}/success`, not a raw S3 link.
- **AC2:** A send failure retries 3 times with backoff and records the message's status. A permanent failure shows "Email couldn't be sent" on the success page.
- **AC3:** The email passes SPF/DKIM for the sending domain (Resend domain verification for 01scale.com), with plain-text and HTML versions.
- **Sizes:** product XS · engineering M
- **Service:** Delivery; triggered by the DocFlow app
- **API design:**
  - `POST /api/delivery/v1/messages` (service) — Send a templated email to a user. Called by an app's server with a delegated token for the recipient (decision on #24). Body `{template, data, reference}` + `Idempotency-Key` → `202 {message}`. Retries 3 times with backoff. Emits `delivery.message.failed` on permanent failure.
  - `GET /api/delivery/v1/messages` (signed in) — My messages and their delivery status. Query `reference`, `cursor` → `200 {data: [{id, channel, template, status: queued|sent|failed, attempts, sent_at}], next_cursor}`.
  - DocFlow calls `POST /messages` when it receives `payment.order.paid` on its webhook (DOCFLOW-V1-E0-09), so the email is triggered by the server, not the browser.
  - Delivery reads the recipient's verified address at send time with Identity `GET /api/identity/v1/users/{userId}` (service only, scope `identity:users.read`; designed with `IDENTITY-V1-E1-05`). Decided by Nikhil on PR #68; the address is never passed in a request or an event.
- **Database design:** `delivery.messages` (id, owner_id, app, reference, channel `email`, template, status `queued|sent|failed`, attempts, provider_message_id, last_error, sent_at, created_at). The recipient address is read from Identity at send time, not stored.

### DELIVERY-V1-E7-04 · Design: Delivery API spec
As a product manager, I want Delivery's API spec written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`API-SPEC.md`](API-SPEC.md) holds every endpoint with its inputs, constraints, behaviour, responses, error codes and a sample request and response, following `docs/process/DESIGN-RULES.md` and written with the `design-api-spec` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints: it documents them.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #312. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-05 · Design: Delivery data model
As a product manager, I want Delivery's data model written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`DATA-MODEL.md`](DATA-MODEL.md) holds its entities, how they relate, the life of each record, what every field means and the business rules, following `docs/process/DESIGN-RULES.md` and written with the `design-data-model` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product S · engineering none

Issue #313. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-06 · Design: Delivery schema
As a product manager, I want Delivery's schema written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`SCHEMA.md`](SCHEMA.md) holds its tables, named constraints, indexes, grants, sample rows and common queries, matching the data model and checked with PGlite, following `docs/process/DESIGN-RULES.md` and written with the `design-schema` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables: it documents them.
- **Sizes:** product XS · engineering none

Issue #314. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-07 · Design: Delivery user journeys
As a product manager, I want Delivery's user journeys written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`USER-JOURNEYS.md`](USER-JOURNEYS.md) holds each journey step by step, what the person sees and what the system does, with what happens when something goes wrong, following `docs/process/DESIGN-RULES.md` and written with the `design-user-journey` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #315. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-08 · Design: Delivery UI components
As a product manager, I want Delivery's UI components written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`UI-COMPONENTS.md`](UI-COMPONENTS.md) holds each component it ships for apps: its purpose, inputs, states and the endpoint it calls, following `docs/process/DESIGN-RULES.md` and written with the `design-ui-components` skill.
- **AC2:** It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #316. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-09 · Design: Delivery Read Me
As a product manager, I want Delivery's Read Me written before any of it is built, so engineering starts from a design that is agreed and ready to develop.
- **AC1:** [`README.md`](README.md) holds what it is, why it exists, what is in and out of this version, how it works, a quick start and its configuration, following `docs/process/DESIGN-RULES.md` and written with the `design-readme` skill.
- **AC2:** It is written last, from the other design documents, and links to them.
- **AC3:** It is published on Delivery's product page by `npm run site:data`.
- **Service:** Delivery (design document; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #317. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**

### DELIVERY-V1-E7-10 · Design: Delivery MCP tools
As someone building an AI agent, I want Delivery's MCP tools designed before they are built, so an agent knows what it may do for a person and what always needs the person.
- **AC1:** `docs/services/delivery/v1/MCP.md` lists every tool on Delivery's MCP server: its name, the operation it maps to (`operationId`), its scope, its inputs and outputs (from the API spec), whether it needs the person's approval, and a sample call.
- **AC2:** It says what an agent may never do through Delivery: send an email: sending is never offered to agents.
- **AC3:** It follows the rules of `CORE-V1-E0-60` and is written with the `design-mcp` skill; the MCP section of the product page reads it (`01SCALE-V1-E0-16`).
- **AC4:** Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). A change it needs to an endpoint is proposed in that endpoint's story.
- **Service:** Delivery
- **API design:** No new endpoints: the tools map to the endpoints in the API spec and are served at `POST /api/delivery/mcp` (`CORE-V1-E0-06`). Building them stays with `CORE-V1-E0-06` and each endpoint's story.
- **Database design:** No tables.
- **Sizes:** product S · engineering S

Issue #359. **Status: not started.**

