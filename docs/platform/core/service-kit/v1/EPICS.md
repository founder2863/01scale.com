# Service kit V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the Platform Core V1 epics file; content unchanged. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none.

---

## E0 · Foundation
**Goal:** the plumbing every later epic relies on.

### SERVICEKIT-V1-E0-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Foundation" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #330. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### SERVICEKIT-V1-E0-01 · Database and migrations
As a developer, I want Neon Postgres with Drizzle migrations so the schema evolves safely.
- **AC1:** Given a service's `DATABASE_URL` is set, when that service deploys, then its pending migrations run before the new version serves traffic. Each service migrates only its own schema.
- **AC2:** Given a test run, when tests use the database, then they run against PGlite with the same migrations and need no network.
- **AC3:** One Neon project holds a separate schema and database role per service. A test proves a service's role cannot read another service's schema. Each service's tables are created by the story that needs them.
- **Sizes:** product XS · engineering S
- **Service:** Platform (service template)
- **API design:** No endpoints.
- **Database design:** One Neon project; each service has its own Postgres schema (`identity`, `upload`, `extraction`, `review`, `payment`, `delivery`, `docflow`) and its own database role that can reach only that schema. No foreign keys between schemas: another service's record is stored as a plain ID. Conventions for every table: `id uuid` primary key (UUIDv7), `created_at timestamptz default now()`, snake_case, status as `text` with a `CHECK` list, money as integer minor units + ISO currency, `owner_id uuid` (the user ID from the access token) on every user-owned table with an index.

### SERVICEKIT-V1-E0-02 · Audit log
As the owner, I want every important event recorded so I can trace what happened.
- **AC1:** A single `audit(actorId, action, target, metadata)` helper in the service template writes to that service's `audit_events`.
- **AC2:** The metadata is checked against an allow-list: document contents, tokens and full card or phone numbers are rejected by a unit test.
- **AC3:** Actions are a fixed list (`auth.*`, `document.*`, `review.*`, `order.*`, `delivery.*`).
- **Sizes:** product XS · engineering S
- **Service:** Platform (service template)
- **API design:**
  - `GET /api/{service}/v1/audit-events` (signed in) — List my audit events in that service (admins: all users). Query `action`, `cursor`, `limit` → `200 {data: [AuditEvent], next_cursor}`.
- **Database design:** In every service's schema: `audit_events` (id, actor_id, actor_type `user|api_key|service|system`, action, target_type, target_id, metadata jsonb, request_id, created_at). Append-only: the service's role has no `UPDATE` or `DELETE` grant on it.

### SERVICEKIT-V1-E0-03 · CI
- **AC1:** On every PR, lint, typecheck and unit tests run in GitHub Actions for each service or app the PR touches, and the PR can't merge if they fail.
- **AC2:** Given a PR with the label `evals`, the eval workflow runs and posts its summary as a PR comment.
- **Sizes:** product none · engineering S
- **Service:** Platform (service template)
- **API design:** No endpoints. Each service's pipeline also fails if its committed OpenAPI file differs from the one generated from code.
- **Database design:** No schema change. Each service's pipeline runs its migrations against PGlite to prove they apply from empty.

### SERVICEKIT-V1-E0-05 · API contract in every service
As a developer or an AI agent, I want every service to follow the same API rules so I learn them once.
- **AC1:** Each service's endpoints live under `/api/{service}/v1`, take and return JSON, and are described in an OpenAPI 3.1 document served at `GET /api/{service}/v1/openapi.json`. The document is generated from the zod schemas the handlers validate with, and that service's pipeline fails if the committed copy is out of date.
- **AC2:** Errors use one shape, RFC 9457 `application/problem+json`: `{type, title, status, detail, code, request_id, errors[]}`. `code` is a stable machine-readable string.
- **AC3:** List endpoints use cursor pagination (`cursor`, `limit` ≤ 100 → `{data, next_cursor}`).
- **AC4:** `POST` endpoints that create things accept an `Idempotency-Key` header; a repeat with the same key and body returns the first response, and a repeat with a different body returns `422`.
- **AC5:** Each service versions its API on its own. Additive changes stay in the current version; a breaking change ships as `/v2` while `/v1` keeps working until its consumers have moved.
- **AC6:** Every response carries `X-Request-Id`, the same ID is passed on every call to another service, and rate-limited responses carry `Retry-After`.
- **Sizes:** product XS · engineering M
- **Service:** Platform (service template)
- **API design:**
  - `GET /api/{service}/v1/health` (public) — Liveness check for that service. → `200 {status: "ok", service, version}`.
  - `GET /api/{service}/v1/openapi.json` (public) — That service's OpenAPI 3.1 contract. → `200` OpenAPI document, generated from the zod schemas the handlers validate with.
- **Database design:** In every service's schema: `idempotency_keys` (key, owner_id, method, path, request_hash, response_status, response_body jsonb, created_at; primary key (owner_id, key); rows expire after 24 hours).

### SERVICEKIT-V1-E0-07 · Service template
As the owner, I want one template every service is built from, so each new service is mostly copying and all of them behave the same way.
- **AC1:** The repository is one workspace: `apps/web` (the site and gateway), `apps/docflow`, `services/<name>` for each platform service, and `packages/` for shared code. Each service has its own package, version, changelog and Vercel project.
- **AC2:** `packages/service-kit` provides: access-token verification, the error format, request IDs and structured logs, the audit helper, idempotency, cursor pagination, OpenAPI and MCP generation, and signed outbound events.
- **AC3:** A boundary check fails the pipeline if a service imports another service's code or names another service's schema. Services depend only on each other's published contract.
- **AC4:** Each service has its own pipeline, triggered only by changes to its folder or to `packages/`, and deploys on its own. Reverting one service does not redeploy the others.
- **AC5:** Outbound events are written in the same database transaction as the change (outbox) and delivered with an HMAC signature and retries.
- **AC6:** Each service ships a UI package (`packages/ui-<name>`) of React components that call only its API, and a product page on 01scale.com built from the shared template (`01SCALE-V1-E0-10`): Read Me, Requirement EPIC, User Journey, UI Components, API Spec, Data Model and Schema, plus a try-it demo and its MCP tools once the service is live.
- **AC7:** Every call to another service has a timeout and a safe retry; a service being down returns a clear `503` problem response, never corrupt data.
- **AC8:** Calls to other services go through the gateway (decision on #21), with the caller's token, a service token or a delegated token (decision on #24). Every endpoint states the scope it needs.
- **AC9:** An event goes only to the app that started the work, found by its `reference` prefix (`EVENT_ROUTES`); platform-wide events such as `identity.user.deleted` go to every service and app (decision on #13).
- **AC10:** `service-kit` includes a **mock generator**: given a service's OpenAPI contract and sample responses, it serves a mock of that service's API. The tool is shared; each service keeps its own mock data, synthetic only, in its own folder. Try it (`01SCALE-V1-E0-18`) and apps building against a service before it ships use it (Nikhil's decision on PR #87).
- **Sizes:** product S · engineering L
- **Service:** Platform (service template)
- **API design:** No endpoints of its own. The template gives every service the endpoints in SERVICEKIT-V1-E0-02, SERVICEKIT-V1-E0-05 and CORE-V1-E0-06, access-token verification, the error format, and signed outbound events: `POST <subscriber_url>` with `{event_id, type, occurred_at, data}` and an `X-01scale-Signature` HMAC header, retried with backoff.
- **Database design:** In every service's schema: `outbound_events` (id, type, payload jsonb, subscriber, status `pending|delivered|failed`, attempts, next_attempt_at, created_at). Events are written in the same transaction as the change they describe, then delivered (outbox pattern), so an event is never lost or sent for a change that rolled back.

