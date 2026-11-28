# Platform Core V1 — Epics and stories

Source: `docs/platform/core/v1/PRD.md`. Evals: `docs/evals/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/v1/EPICS.md`). Moved here from the former `MVP1-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Each story becomes one GitHub issue: `[ID] Title`. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15 (Nikhil's decision on PR #125; it replaced S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days).
Acceptance criteria (AC) use Given / When / Then. A story is done when all its AC pass, tests exist for its logic, and its evals (if any) meet thresholds.

**Architecture.** 01scale is a set of independent platform services (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery) behind one gateway, and DocFlow is the first app assembled from them. See `docs/architecture/ARCHITECTURE.md`. Every story names the **Service** that owns it and carries an **API design** (endpoints, request, response, errors) and a **Database design** (tables in that service's own schema). They are the contract for the story: review them before code is written, and change the story first if the design needs to change. Shared rules are in `docs/architecture/API-DESIGN.md` and `docs/architecture/DATABASE-DESIGN.md`. Nothing here is built until its story is picked up.

---

## E0 · Foundation
**Goal:** the plumbing every later epic relies on.

### CORE-V1-E0-01 · Database and migrations — S
As a developer, I want Neon Postgres with Drizzle migrations so the schema evolves safely.
- **AC1:** Given a service's `DATABASE_URL` is set, when that service deploys, then its pending migrations run before the new version serves traffic. Each service migrates only its own schema.
- **AC2:** Given a test run, when tests use the database, then they run against PGlite with the same migrations and need no network.
- **AC3:** One Neon project holds a separate schema and database role per service. A test proves a service's role cannot read another service's schema. Each service's tables are created by the story that needs them.
- **Service:** Platform (service template)
- **API design:** No endpoints.
- **Database design:** One Neon project; each service has its own Postgres schema (`identity`, `upload`, `extraction`, `review`, `payment`, `delivery`, `docflow`) and its own database role that can reach only that schema. No foreign keys between schemas: another service's record is stored as a plain ID. Conventions for every table: `id uuid` primary key (UUIDv7), `created_at timestamptz default now()`, snake_case, status as `text` with a `CHECK` list, money as integer minor units + ISO currency, `owner_id uuid` (the user ID from the access token) on every user-owned table with an index.

### CORE-V1-E0-02 · Audit log — S
As the owner, I want every important event recorded so I can trace what happened.
- **AC1:** A single `audit(actorId, action, target, metadata)` helper in the service template writes to that service's `audit_events`.
- **AC2:** The metadata is checked against an allow-list: document contents, tokens and full card or phone numbers are rejected by a unit test.
- **AC3:** Actions are a fixed list (`auth.*`, `document.*`, `review.*`, `order.*`, `delivery.*`).
- **Service:** Platform (service template)
- **API design:**
  - `GET /api/{service}/v1/audit-events` (signed in) — List my audit events in that service (admins: all users). Query `action`, `cursor`, `limit` → `200 {data: [AuditEvent], next_cursor}`.
- **Database design:** In every service's schema: `audit_events` (id, actor_id, actor_type `user|api_key|service|system`, action, target_type, target_id, metadata jsonb, request_id, created_at). Append-only: the service's role has no `UPDATE` or `DELETE` grant on it.

### CORE-V1-E0-03 · CI — S
- **AC1:** On every PR, lint, typecheck and unit tests run in GitHub Actions for each service or app the PR touches, and the PR can't merge if they fail.
- **AC2:** Given a PR with the label `evals`, the eval workflow runs and posts its summary as a PR comment.
- **Service:** Platform (service template)
- **API design:** No endpoints. Each service's pipeline also fails if its committed OpenAPI file differs from the one generated from code.
- **Database design:** No schema change. Each service's pipeline runs its migrations against PGlite to prove they apply from empty.

### CORE-V1-E0-05 · API contract in every service — M
As a developer or an AI agent, I want every service to follow the same API rules so I learn them once.
- **AC1:** Each service's endpoints live under `/api/{service}/v1`, take and return JSON, and are described in an OpenAPI 3.1 document served at `GET /api/{service}/v1/openapi.json`. The document is generated from the zod schemas the handlers validate with, and that service's pipeline fails if the committed copy is out of date.
- **AC2:** Errors use one shape, RFC 9457 `application/problem+json`: `{type, title, status, detail, code, request_id, errors[]}`. `code` is a stable machine-readable string.
- **AC3:** List endpoints use cursor pagination (`cursor`, `limit` ≤ 100 → `{data, next_cursor}`).
- **AC4:** `POST` endpoints that create things accept an `Idempotency-Key` header; a repeat with the same key and body returns the first response, and a repeat with a different body returns `422`.
- **AC5:** Each service versions its API on its own. Additive changes stay in the current version; a breaking change ships as `/v2` while `/v1` keeps working until its consumers have moved.
- **AC6:** Every response carries `X-Request-Id`, the same ID is passed on every call to another service, and rate-limited responses carry `Retry-After`.
- **Service:** Platform (service template)
- **API design:**
  - `GET /api/{service}/v1/health` (public) — Liveness check for that service. → `200 {status: "ok", service, version}`.
  - `GET /api/{service}/v1/openapi.json` (public) — That service's OpenAPI 3.1 contract. → `200` OpenAPI document, generated from the zod schemas the handlers validate with.
- **Database design:** In every service's schema: `idempotency_keys` (key, owner_id, method, path, request_hash, response_status, response_body jsonb, created_at; primary key (owner_id, key); rows expire after 24 hours).

### CORE-V1-E0-06 · Agent access: API keys and MCP — M
As an AI agent acting for a user, I want to authenticate without a browser and discover what I can do.
- **AC1:** An API key is created, listed and revoked in Identity (`SVC-V1-E1-10`). Split from this story on 28 Nov 2026 (Nikhil): the key store is Identity's; what every service relies on stays here.
- **AC2:** `Authorization: Bearer <key>` is accepted by the gateway wherever a session cookie is, limited to the key's scopes (`upload:read`, `upload:write`, `extraction:read`, …). Keys can never manage keys, change the password or delete the account.
- **AC3:** Every service has an MCP server at `POST /api/{service}/mcp` exposing its operations as tools with the same names, inputs and outputs as its OpenAPI document. A test fails if an operation tagged `agent` has no matching tool.
- **AC4:** Every API-key and MCP call is audited with `actor_type: api_key` and the key ID.
- **AC5:** Payment still needs a human: an agent receives a `checkout_url` for the user to open and cannot complete payment itself.
- **Service:** Platform Core (gateway and service template), with every service; the keys are Identity's (`SVC-V1-E1-10`)
- **API design:**
  - `POST /api/{service}/mcp` (signed in) — That service's MCP server: its operations exposed as tools for AI agents. Streamable HTTP. Tools map 1:1 to the service's OpenAPI `operationId`s and call the same service functions as the REST handlers.
- **Database design:** No tables: the gateway verifies a key against Identity's `identity.api_keys` (`SVC-V1-E1-10`) through Identity's API.

### CORE-V1-E0-07 · Service template — L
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
- **Service:** Platform (service template)
- **API design:** No endpoints of its own. The template gives every service the endpoints in CORE-V1-E0-02, CORE-V1-E0-05 and CORE-V1-E0-06, access-token verification, the error format, and signed outbound events: `POST <subscriber_url>` with `{event_id, type, occurred_at, data}` and an `X-01scale-Signature` HMAC header, retried with backoff.
- **Database design:** In every service's schema: `outbound_events` (id, type, payload jsonb, subscriber, status `pending|delivered|failed`, attempts, next_attempt_at, created_at). Events are written in the same transaction as the change they describe, then delivered (outbox pattern), so an event is never lost or sent for a change that rolled back.

### CORE-V1-E0-08 · Gateway — M
As a user or an agent, I want one address for the whole platform.
- **AC1:** `01scale.com/api/{service}/…` is routed to the service that owns it. Services are not reachable by browsers at any other public address.
- **AC2:** The gateway turns a session cookie or API key into a short-lived access token and forwards it; services never see cookies or API keys. An access token Identity already issued (a service or delegated token) is checked for signature and expiry and passed through unchanged.
- **AC6:** Services and apps call each other through the gateway, like every other client (decision on #21).
- **AC3:** `GET /api/openapi.json` returns one combined contract and `POST /api/mcp` one combined MCP server with tools namespaced by service.
- **AC4:** The gateway applies rate limits per user and per IP, checks `Origin` on cookie-authenticated writes, and adds `X-Request-Id`. These are demo services, with no batch or programmatic use yet (Nikhil's decision on #64): each user may make 10 requests a minute that change something (POST, PUT, PATCH, DELETE), on any service, and 60 reads a minute so pages and progress checks keep working; calls with an API key are limited to 10 a minute in total. Sign-in endpoints keep their tighter limits per IP. Over a limit: `429 rate_limited` with `Retry-After`.
- **AC5:** The gateway contains no business logic and no data.
- **Service:** Gateway
- **API design:**
  - `GET /api/health` (public) — Health of the platform: the gateway and each service behind it. → `200 {status, services: {identity, upload, …}}`; `503` if the gateway itself is unhealthy.
  - `GET /api/openapi.json` (public) — One combined OpenAPI document for every service. → `200`; merged from each service's own contract, so agents can discover the whole platform in one call.
  - `POST /api/mcp` (signed in) — One combined MCP server: every service's tools, namespaced by service. Tool names are `<service>.<operationId>` (for example `upload.createFile`). Calls are forwarded to the owning service's MCP server.
- **Database design:** No tables; the gateway holds no data.

### CORE-V1-E0-12 · Design skills and How It's Built page — M
As a hiring manager, I want to see how the work is done with AI, not only what was built, so I can judge how the builder works.
- **AC1:** Designing a module is written down as one skill per document (API spec, data model, schema, user journey, UI components, read me), one that publishes the product page, and one that runs them in order. They live in `.claude/skills/` and follow one shared rules file, `docs/process/DESIGN-RULES.md`.
- **AC2:** Each skill states what to read first, what to produce, the rules that are easy to get wrong, and the checks that say it is done.
- **AC3:** The scripts that generate the design documents and the product page data are kept in the repository (`scripts/site/`) and run with `npm run site:data`, so the next session can reproduce them.
- **AC4:** The product page template works for any module with a design, not only Identity.
- **AC5:** The site has a How It's Built page in the navigation, with a Skills section listing each skill, its job, what it reads and produces, and a link to its file; and an Agents section marked "Coming Soon...".
- **AC6:** The skills are proven by designing a second module with them (Upload is next). Until then the page says their first run is pending.
- **AC7:** How It's Built has three sections, each its own tab and address: Skills (`/how-its-built`, the default), Token Costs (`/how-its-built/token-costs`) and Agents (`/how-its-built/agents`). The header's How It's Built item opens a menu with the same three; choosing How It's Built lands on the tabbed page with Skills open. The tab bar stays in view and works from 320 to 1920 pixels wide, in light and dark mode. (Added from Nikhil's review of PR #62.)
- **Service:** Site (`apps/web`) and repository tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E0-13 · Token cost tracking — S
As a hiring manager, I want to see what each story cost to build with AI, including rework, so I can judge the builder's cost discipline.
- **AC1:** Every request in a working session is measured: tokens used and cost, from the session record, using the cost Claude Code computes itself. No cost is entered by hand.
- **AC2:** Each request is assigned to a story as build or rework, or to a scaffolding area (questions, discovery, tooling, process), in a ledger kept in the repository (`docs/process/token-ledger.json`).
- **AC3:** The How It's Built page has a Token Costs section with a table per story: tokens, build cost, rework cost, total and token yield; a separate scaffolding table; and running totals.
- **AC4:** Token yield per story is build tokens divided by build plus rework tokens, and is defined on the page.
- **AC5:** A cost the tool has not recorded yet is shown as pending, never estimated.
- **AC6:** Updating the table is one command (`npm run costs`) and a skill (`record-token-costs`) describes when and how to do it.
- **Service:** Site (`apps/web`) and repository tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E0-19 · Design system: shared tokens and base components (`packages/ui-core`) — M
As the owner, I want every service's screens to share one look and one set of base components, so the platform looks like one product while each service stays independent.
- **AC1:** `packages/ui-core` holds the **design tokens** (brand colours including `#0b00bf`, type, spacing, radius, shadows, light and dark themes) and **base components**: button, input, select, checkbox, card, badge, dialog, tabs, toast and form-field errors, plus alert, progress bar, skeleton and spinner, which every service's loading and failure states need (added when building the DocFlow prototype, 22 Nov 2026).
- **AC2:** Every base component is keyboard reachable, has visible focus, labelled controls and WCAG AA contrast, and works at 320 pixels wide in both themes, so every service gets accessibility for free.
- **AC3:** It contains **no business logic and no calls to any service**. Each service's UI package (`packages/ui-<service>`) builds on it and pins its version, so services stay independent and update on their own schedule.
- **AC4:** The site itself uses the same tokens, so the site and the services' components look the same.
- **AC5:** The UI Components section of every module page shows each component **live, in each of its states** (loading, empty, error, success), from the same packages, as a component gallery.
- **AC6:** The design rules in `docs/process/DESIGN-RULES.md` and the `design-ui-components` skill say to build on `ui-core` and never restyle its base components inside a service.
- **Service:** Platform (`packages/ui-core`); every service's UI package; Site

**Status: built (22 Nov 2026).** AC1 to AC4 and AC6 are built in `packages/ui-core` 0.1.0, and the site imports its tokens. AC5: every built component is shown live, from its package, in each of its designed states, on its module's UI Components section (`app/products/gallery/`), with a stand-in client fixed to each state and synthetic data. To complete the galleries for what a DocFlow user meets, ten more pieces were built: Identity's SessionProvider and useSession(), SignOutButton, RequireSignIn and SignInError; Upload's useUpload(), FileList, OpenFileButton and DeleteFileButton; Extraction's useExtractionJob(); and Payment's OrderList. The account screens (AccountDetails, PasswordChangeButton, DeleteAccountDialog, ApiKeysManager) and the admin screens (JobsTable, EvalCandidatesTable, AccuracyReport) are marked "Designed, not built yet" and come with their own stories: `SVC-V1-E1-09`, `SVC-V1-E3-07` and `SVC-V1-E4-05` (Nikhil's decision, 22 Nov 2026). Closed with PRs #161, #162 and #163.
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E0-25 · Monitoring — M
As the owner, I want to follow one request through every service and know when something is broken, so I can fix problems before a visitor reports them.
- **AC1:** The gateway gives every request an `X-Request-Id` (and a W3C `traceparent`); every service passes them on to each call and event it makes, and every log line carries them, so one request can be followed across services.
- **AC2:** Logs are structured JSON with a fixed set of fields. They never contain document contents, field values, tokens, secrets or personal data (CLAUDE.md, secure by default); a test fails the pipeline if a log call includes a field outside the allowed list.
- **AC3:** Each service reports, per endpoint: request count, error rate and p95 latency. Each service states its targets (SLOs) in its Architecture & System Design section.
- **AC4:** Nikhil is alerted when a service's `/api/health` fails, when its error rate or latency breaks its target, or when spending crosses a budget (`CORE-V1-E0-26`).
- **AC5:** Monitoring is part of `service-kit`, so a new service gets it without extra work. It uses **Vercel's built-in monitoring** (Observability, logs and Web Analytics), with no extra vendor (Nikhil's decision on PR #87).
- **Service:** Platform (`service-kit` and gateway)
- **API design:** No new endpoints; uses `GET /api/health` (`CORE-V1-E0-08`).
- **Database design:** No tables.

### CORE-V1-E0-26 · Security baseline, secrets and a safe live demo — M
As the owner of a public repository, I want visitors to use the real functionality while no one can see my secrets or run up my bills, and every service to meet the same security bar.
- **AC1:** A **Security baseline** page in Platform Core lists the OWASP ASVS checks every service meets, the user-data privacy rule, and the rate limits (`CORE-V1-E0-08`), with each service's status against them.
- **AC2:** **Secrets never touch the repository.** They live only in Vercel environment variables (marked Sensitive) and AWS. The repository has a `.env.example` per service with names only. GitHub secret scanning with push protection is on, and CI runs a secret scan on every pull request. Pull requests from forks get no secrets.
- **AC3:** **Secrets never reach a browser.** Only a service's server uses them, so visitors use the live site without seeing any key.
- **AC4:** **Environments:** local, preview and production each have their own keys. Outside providers run in test or sandbox mode for the demo (Stripe test mode, so no real money moves). Anyone who forks the repository runs it with their own keys.
- **AC5:** **Safe live demo:** per-user limits (`CORE-V1-E0-08`) plus a daily cap of **20 extractions per user**; the Claude API budget of **$5 a month on Opus 5.5, then $5 on Haiku 5.5, for each app** (`SVC-V1-E3-02` AC7; $20 a month in all with DocFlow and AutoRep, Nikhil's decision on 21 Nov 2026); bot protection on sign-up; files deleted after 30 days as decided. Nothing else costs more than Nikhil's existing subscriptions: Vercel Pro ($20 a month, with spend management set to pause rather than charge more), AWS within its $10 credit with a budget alert, Neon and Resend on free plans, Stripe in test mode (Nikhil's decisions on PR #87).
- **AC6:** The page says how each secret is rotated (client secret rotation: `SVC-V2-E8-12`).
- **Service:** Platform (all services) and Site (`apps/web`)
- **API design:** No new endpoints. Over a daily cap: `429 daily_limit_reached` with `Retry-After`.
- **Database design:** No new tables; daily caps are counted by the owning service.

### CORE-V1-E0-44 · Product names and versions in folders, documents and story IDs — L
As the owner, I want every product's documents and stories named by product and version, in the same structure as the website, so anyone can tell which product and version a file or story belongs to (Nikhil's decisions, 22 and 28 Nov 2026). This story applies the naming conventions of `CORE-V1-E0-55` to the repository and to GitHub; the rules themselves live there.
- **AC1:** Documents follow `CORE-V1-E0-55` AC5: one folder per product version, with `PRD.md`, `EPICS.md`, `DECISIONS.md` and the product's design documents. DocFlow's design documents move up to `docs/apps/docflow/v1/` (specific to DocFlow); the gateway and service-kit design documents move down to `docs/platform/core/<component>/v1/` (generic); every service's design documents move to `docs/services/<service>/v1/`.
- **AC2:** Today's documents are moved into that structure, by product as decided by Nikhil on 28 Nov 2026:
  - `MVP1-PRD.md` and `MVP2-PRD.md` are DocFlow's PRDs (V1 and V2) and move whole; `AUTOREP-PRD.md` and `AUTOREP-EPICS.md` move to `docs/apps/autorep/v1/`.
  - The 01scale, Core and Services PRDs are new. Claude drafts them only from what already exists (`ARCHITECTURE.md`, `scripts/site/platform_core.py`, the stories, CLAUDE.md), invents nothing, marks them as drafts, and Nikhil reviews them in the PR. PRDs refer downward only (`CORE-V1-E0-55` AC6).
  - `MVP1-EPICS.md` and `MVP2-EPICS.md` are split by each story's product: the site's own stories to 01scale; the foundation, repository structure, naming, design skills and cost tooling to Core (E0-12, E0-13, E0-44, E0-55, E8-02 to E8-09, E8-12 to E8-18); the pages that show them to 01scale (E0-17, E0-31, E0-45 to E0-47, E0-54, E8-01, E8-10, E8-11); the eval harness (E0-04) to the Extraction service; route protection (E1-06) to Core; the services' stories to Services; DocFlow's to DocFlow.
  - The decision logs move by entry: MVP1-E0's gateway and events entries to Core, its Products-menu entries to 01scale; MVP1-E1 and MVP1-E5 to Services; MVP1-E8 to Core; AUTOREP-E1 to AutoRep.
  - Content is not changed, only moved, except where this story says otherwise.
- **AC3:** Story IDs follow `CORE-V1-E0-55` AC4, keeping the epic and story numbers. The full old → new mapping is written once, by the rename script, to `docs/process/id-map.json`. Every story issue is retitled, its body gains "Previously `MVP1-E1-02`", and its labels move from `mvp1`/`epic:E#` to the product, version and epic (`CORE-V1-E0-55` AC7). Merged pull requests, commit messages, dated reviews and frozen roadmap versions keep the old IDs: history is not rewritten. Short references such as "E8-02" in current documents are written out in full under the new IDs, so they cannot be confused with the V2 epics that reuse the numbers E8 to E16.
- **AC4:** Every rename is a move (`git mv`), so history follows the file. Website addresses do not change (`/products/docflow`, `/products/docflow/v2`; decided on PR #118); any repository link that changes is updated in the same PR, and a check finds no broken link.
- **AC5:** Everything that names a path or an ID is updated in the same PR:
  - `CLAUDE.md`: "Where things live", "Issue IDs" (an epic issue first, then its stories as sub-issues), the workflow steps that name paths (4, 6, 8) and "Current status";
  - `docs/process/DESIGN-RULES.md`, `docs/process/STATUS.md` and the skills in `.claude/skills/`;
  - the generators and checks: `scripts/site/build_products.py`, `render.py`, the `*_design.py` files, `platform_core.py`, `review_architecture.py` and `check_schema.mjs`;
  - token costs: the story keys in `docs/process/token-ledger.json`, `docs/process/token-classes.json`, `docs/process/cost-model.json`, `scripts/costs/` and `TOKEN-COSTS.md`; the scripts that read frozen roadmap data translate it through `docs/process/id-map.json`;
  - the site's links to GitHub documents (`app/products/sections.tsx`, `apps.ts`, the app pages), its Requirement EPIC section and `app/apis/endpoints.ts`;
  - story references in `ARCHITECTURE.md`, `API-DESIGN.md`, `DATABASE-DESIGN.md`, `EVALS.md`, the PRDs, decision logs and `README.md`.
- **AC6:** `npm run site:data`, `npm run schema:check`, `npm run costs` and the build pass, and the site shows the same content as before, except: the eval harness moves from the Platform Core page to the Extraction service page (Nikhil, 28 Nov 2026), and the Token Costs table has a row per new epic. Roadmap v1 to v6 stay frozen with the old IDs (v6 frozen in its own commit first); roadmap v7 (`CORE-V1-E8-18`) uses the new IDs.
- **AC7:** *Two-level GitHub issues (Nikhil, 28 Nov 2026).* Every epic has one issue under the new naming (for example `[DOCFLOW-V1-E5] <epic title>`) with the epic's goal and scope, and each of its story issues is attached as a GitHub sub-issue. The 16 existing epic issues (#5 to #12, #194, #209 to #214, #241) are retitled and reused; new epic issues are created only where an epic is split between products. An epic issue is closed when all its stories are closed. V2 and AutoRep get no epic issues while their stories have none (AutoRep's stories stay in the file only, per CLAUDE.md, unless Nikhil says otherwise).
- **AC8:** *Go-live and business epics (Nikhil, 28 Nov 2026).* Every customer-facing product (DocFlow, AutoRep, SVC for developers) has its own go-live, operations and business-readiness epics; CORE and 01scale have none. Today's E9 to E16 were written for the DocFlow launch and move unchanged to `DOCFLOW-V1-E9` to `E16`. Writing those epics for SVC and AutoRep is `MVP1-E9-15` (#261), now `SVC-V1-E9-01` under a new `SVC-V1-E9` epic issue and is added to the epics file; it is not written in this story.
- **AC9:** *Agent access split (Nikhil, 28 Nov 2026).* `MVP1-E0-06` (now `CORE-V1-E0-06`) holds two layers. The API keys (created, listed and revoked in Identity, stored as hashes in `identity.api_keys`, endpoints `/api/identity/v1/api-keys`) become a new Identity story, `SVC-V1-E1-10`; `CORE-V1-E0-06` keeps the gateway accepting keys with scopes, the audit entries and the MCP server in every service.
- **Estimate (28 Nov 2026, recounted before the work):** about 40M tokens, mostly re-read context, about **$25–45** at Claude Opus 5.5 API prices ($4/$20 per million in and out, $0.20 cache reads). Basis: 3,010 full ID references in 202 current files plus 305 short references in 35 files (about 5,300 more in frozen roadmap versions and the dated review stay unchanged; about 850 in generated files are regenerated), 258 document path references in 103 files and 92 files moved, all changed by script (about $8–15); 180 GitHub issues (164 stories, 16 epics): each story issue read, updated and attached as a sub-issue, 16 epic issues retitled, 9 epic issues and 2 story issues (`CORE-V1-E0-55`, `SVC-V1-E1-10`) created, about 530 calls batched about 20 a step (about $10–18); checks and fixes (about $6–12). The 22 Nov estimate (2,359 references in 174 files, 148 paths, 85 issues, $12–25) is replaced. Measured afterwards with `npm run costs`.
- **Service:** Platform Core (repository structure and naming); docs, design tooling, the site's data and GitHub issues
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#133), 28 Nov 2026,** by script (`scripts/repo/restructure_e0_44.py`): 229 stories and 32 epics mapped (`docs/process/id-map.json`), documents moved with `git mv` into `docs/<product>/v<N>/`, epics files and decision logs split by product; 180 GitHub issues retitled (16 epic issues reused, 9 epic and 2 story issues created, #262 to #272) and every story attached to its epic issue. `npm run links:check` added.

### CORE-V1-E0-55 · Naming conventions: products, versions, IDs, documents and issues — S
As the owner, I want one written set of naming rules for every product, version, story, document and GitHub issue, so everything else in 01scale is built on the same names and anyone can tell where a file or story belongs (Nikhil, 28 Nov 2026). This is a platform requirement: it lives in Platform Core, and every other product follows it.
- **AC1:** *Products.* Each product has one prefix, in capitals (amended by `CORE-V1-E0-57`, Nikhil, 28 Nov 2026): `01SCALE` (the portfolio site, 01scale.com); the apps `DOCFLOW` and `AUTOREP`; each platform service as a product of its own, designed, built and released on its own: `IDENTITY`, `UPLOAD`, `EXTRACTION`, `REVIEW`, `PAYMENT`, `DELIVERY`, with `SVC` for what applies to all services; and Platform Core's components with a design of their own, `GATEWAY` and `SERVICEKIT`, with `CORE` for what applies to all of Platform Core. A new app, service or core component gets its own prefix when its PRD is written.
- **AC2:** *Layers: generic goes down, specific goes up.* Work that more than one product could use belongs to the lowest layer it is generic for (Core shared, then the services' shared part); work specific to one service, core component, app or the site belongs to that product. Repository structure, naming conventions, design skills and cost tooling are generic and belong to `CORE`; the pages that show them on 01scale.com belong to `01SCALE`. A capability stays with the product that needs it (for example the eval harness with Extraction) until a second product needs it, and only then moves down.
- **AC3:** *Versions.* Each product has its own versions, `V1`, `V2`, …. The phases MVP1 and MVP2 are no longer part of any ID: MVP1 work is V1 of its product and MVP2 work is V2. An app version names the service and core versions it is built on.
- **AC4:** *IDs.* An epic is `<PRODUCT>-V<N>-E<epic>` and a story is `<PRODUCT>-V<N>-E<epic>-<NN>`, for example `SERVICEKIT-V1-E0-07`, `CORE-V1-E0-55`, `IDENTITY-V1-E1-02`, `EXTRACTION-V1-E3-02`, `SVC-V1-E9-01`, `DOCFLOW-V1-E5-01`, `AUTOREP-V1-E2-03`, `01SCALE-V1-E0-14`. Epic and story numbers are kept when work moves between products and are never reused. Story number `00` in every epic is reserved for that epic's product-only "PRD and epic" story (CORE-V1-E8-18). Every story keeps one ID and one issue; phases (product, engineering) are never in the ID.
- **AC5:** *Documents.* Every product has one folder with a folder per version, `v1/` and `v2/`; each version holds fixed file names, `PRD.md` (which links its `EPICS.md` and `DECISIONS.md`), `EPICS.md`, `DECISIONS.md`, the product's design documents and, where it has LLM outputs, `EVALS.md`. A version not designed yet holds only a `README.md` saying so (Amended by `CORE-V1-E0-57`.)
  ```
  docs/01scale/v1/ v2/                     the portfolio site
  docs/apps/docflow/v1/ v2/                DocFlow
  docs/apps/autorep/v1/ v2/                AutoRep
  docs/services/<service>/v1/ v2/          each platform service: identity, upload, extraction, review, payment, delivery
  docs/services/shared/v1/ v2/             what applies to all services (the Services PRD)
  docs/platform/core/<component>/v1/ v2/   each core component with a design: gateway, service-kit
  docs/platform/core/shared/v1/ v2/        what applies to all of Platform Core (the Core PRD and these rules)
  docs/platform/architecture/              the platform's architecture, API and database rules, and reviews
  ```
  Process and infrastructure documents belong to no single product and stay where they are.
- **AC6:** *PRDs refer downward only.* Every product version has its PRD. A service's PRD may refer to the services' shared PRD and to Core; the services' shared PRD and a core component's PRD may refer to Core's shared PRD; the DocFlow and AutoRep PRDs may refer to any service or Core PRD; no PRD repeats what a lower one says, and none refers upward.
- **AC7:** *GitHub issues, two levels.* Every epic has one issue, titled `[<EPIC-ID>] <epic title>`, holding the epic's goal and scope; each of its stories has one issue, titled `[<STORY-ID>] <story title>`, attached as a GitHub sub-issue of the epic issue. The epic issue is created first. It is closed when all its stories are closed. Labels: `product:<prefix in lower case>` (for example `product:extraction`, `product:servicekit`), the version (`v1`), `epic:<EPIC-ID>`, plus `service:<name>` and `llm` where they apply; epic issues also carry `epic`. AutoRep keeps its stories in its file only, with no issues, unless Nikhil says otherwise.
- **AC8:** *History is not rewritten.* Merged pull requests, commit messages, dated reviews and frozen roadmap versions keep the IDs they were written with. One map file, `docs/process/id-map.json` (old ID → new ID), links them to today's IDs, and the scripts that read frozen data use it.
- **AC9:** *Where the rules live.* These rules are written once, in the Core PRD, and CLAUDE.md ("Issue IDs", "Where things live") points to them; skills and scripts follow them. A change to a rule is a change to this story first.
- **Service:** Platform Core (docs and process); applied to the repository by `CORE-V1-E0-44`, amended and applied again by `CORE-V1-E0-57`
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #271. **Status: approved by Nikhil, 28 Nov 2026; applied to the repository by `CORE-V1-E0-44`.**

### CORE-V1-E0-57 · One product folder per service and core component, each with v1 and v2 — M
As the owner, I want every platform service and core component treated as a product of its own, with its own ID prefix and its own `v1` and `v2` folders, so each one can be designed, built and released on its own, and the names never need to change again (Nikhil's review on PR #275, 28 Nov 2026).
- **AC1:** `CORE-V1-E0-55` is amended first (AC1, AC2, AC4 to AC7): its rules say what this story builds.
- **AC2:** Each service (`IDENTITY`, `UPLOAD`, `EXTRACTION`, `REVIEW`, `PAYMENT`, `DELIVERY`) and each core component with a design (`GATEWAY`, `SERVICEKIT`) gets its own prefix, and its stories are renamed by script, keeping epic and story numbers; what applies to all services stays `SVC` and what applies to all of Core stays `CORE`. A story goes to the service its **Service** line names first, except phone verification and SMS (V2 E14-02), which goes to Delivery with its notifications epic. `docs/process/id-map.json` maps every old ID (`MVP1-…` and the morning's `SVC-…`, `CORE-…`) to its final ID.
- **AC3:** Folders follow the amended AC5: `docs/services/v1/` and `docs/services/v2/` are split into each service's `v1/` and `v2/` and `docs/services/shared/`; `docs/platform/core/v1/` and `v2/` into `docs/platform/core/shared/`, `gateway/` and `service-kit/`; `docs/architecture/` becomes `docs/platform/architecture/`; `01scale`, `autorep`, the shared folders and any product with nothing yet get a `v2/` holding a `README.md` saying it is not designed yet. Every move is a `git mv`.
- **AC4:** Each service and core component gets a `PRD.md` per designed version, drafted only from its existing design documents (its README: what it is, why it exists, what is in and out of scope), marked as a draft for Nikhil's review; every PRD links its `EPICS.md` and `DECISIONS.md`.
- **AC5:** `docs/evals/EVALS.md` is split by owner: the runner, datasets, matching rules and Extraction's metrics to Extraction (`v1/EVALS.md`, `v2/EVALS.md`), chat correction to Review (`v2/EVALS.md`), and a short `EVALS.md` in DocFlow V1 that points to the evals DocFlow relies on.
- **AC6:** Decision logs are split by entry: delegated tokens to Identity, results held for the app to the services' shared log, the daily quota to Extraction, the gateway and event routing to Gateway, the cost entries to Core shared.
- **AC7:** GitHub issues follow: every renamed story issue is retitled with "Previously `<ID>`" and its labels updated; epic issues are retitled or created so every story is a sub-issue of its own epic issue.
- **AC8:** Everything that names a path or ID is updated (CLAUDE.md, README, STATUS, skills, generators and checks, cost scripts, site links); `npm run site:data`, `schema:check`, `costs`, `links:check` and the build pass, and the site shows the same content.
- **Service:** Platform Core (repository structure and naming)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #276. **Status: in progress** (PR #275).

---

## E1 · Route protection
**Goal:** every route behind the gateway and the service template requires a signed-in user or a valid key.

### CORE-V1-E1-06 · Route protection — S
- **AC1:** Middleware redirects signed-out users from `/documents`, `/review`, `/pay`, `/success` and `/account` to sign-in, and returns them to the page they asked for afterwards.
- **AC2:** The gateway returns 401 without a valid session or API key. Each service verifies the access token itself and returns 404 (not 403) for other users' resources, so IDs can't be probed.
- **Service:** Gateway and service template
- **API design:** No new endpoints. The gateway turns a session cookie or API key into an access token (`POST /api/identity/v1/token`) and forwards it. Every service verifies the token itself against `GET /api/identity/v1/jwks`, returns `401` without one and `404` for other users' resources.
- **Database design:** No schema change. Every query on a user-owned table filters by `owner_id` in the data-access layer, not in the route.

---

## E8 · Total projected cost: a human team versus Claude Code
**Goal:** show, story by story, what the whole initiative would cost and how long it would take with a human team, what it costs built with Claude Code and one product manager, and the difference. Nikhil's request, 22 Nov 2026; his answers on PR #125 are in `docs/platform/core/v1/DECISIONS.md`.

**Scope:** MVP1 only: Platform Core, the platform services, the DocFlow app (epics E0 to E7), E8 itself (Nikhil on PR #159: the cost work counts) and AutoRep V1, which is part of MVP1 (`docs/apps/autorep/v1/EPICS.md`, epics E1 to E6; Nikhil's correction on PR #125). MVP2 is out. Any value not calculated yet shows **TBD**.

### CORE-V1-E8-02 · The cost model's assumptions — S
- **AC1:** One data file holds every assumption, each with its source and date:
  - the build team: 5 full-stack engineers, 2 product managers, 1 QA automation engineer, 1 program manager, 1 engineering manager and 1 head of product;
  - the go-to-market team: one person each in sales, marketing, support, customer success, finance, compliance and security, onboarded once development reaches 50%;
  - typical North American salaries per role in USD, loaded for benefits, taxes and overhead, plus working hours a week and working weeks a year.
- **AC2:** The page shows the assumptions in a table, so a reader can see and question every input.
- **AC3:** A decision log entry records each choice and its alternatives.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-03 · Effort for every story — M
- **AC1:** Every MVP1 story, including AutoRep V1's, gets an effort in person-days from its size, on the human scale (S ≈ 3, M ≈ 8, L ≈ 15, including tests, review and QA), split into engineering, QA and product time.
- **AC2:** The sizes come from the epics files; a story with no size is listed as a gap, not guessed.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-04 · A dependency-aware timeline — M
- **AC1:** The timeline respects the build order: Platform Core first, then the platform services, then the customer-facing apps. Work inside a layer runs in parallel across the 5 engineers; work that depends on another layer waits for it.
- **AC2:** The page shows the timeline by phase and epic, with the critical path and the total weeks, and states how the parallel work was assigned.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-05 · The human team's cost, per story and in total — M
- **AC1:** Each story shows its projected cost (its effort × the rates of the roles doing it); epics and phases show subtotals.
- **AC2:** The program manager, engineering manager and head of product are costed over the whole timeline; the seven go-to-market roles from the point development reaches 50%. Both are shown separately from the story costs.
- **AC3:** The total is the sum of both, with the timeline from CORE-V1-E8-04.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-06 · The cost of building it with Claude Code and one product manager — M
- **AC1:** Each story shows its projected token cost at Claude API prices, from the token ledger: measured where the story is done, and projected from the measured design cost per story size, times a stated multiplier for writing code and tests, where it is not.
- **AC2:** The total adds one human product manager, full-time over Claude's projected timeline.
- **AC3:** Projections are labelled as projections, measured costs as measured.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-07 · The difference — S
- **AC1:** The page compares the two, per story and in total: cost, timeline and the difference in both, at the top of Total Projected Cost.
- **AC2:** It states the caveats: what the human estimate includes that Claude's does not (go-to-market, leadership), and that the Claude figures are API prices, not a subscription.
- **AC3:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-08 · Token estimate for every V1 story, and a story for every document — L
As the owner, I want each V1 story's token cost estimated separately for its product work and its development work, and every document in the repository tied to a story, so the Claude Code projection (`CORE-V1-E8-06`) is complete and nothing written goes uncounted (Nikhil's request, 22 Nov 2026).
- **AC1:** **Every document has a story.** An inventory lists every document in the repository (PRDs, epics, architecture and design documents, decision logs, reviews, skills, process documents, evals) and the story that produced it. A document with no story gets one, written and sized like any other, marked "backfilled" with the date the document was first written.
- **AC2:** **Every V1 story gets two estimates,** in tokens and in dollars at Claude API prices:
  - **product work:** discovery, PRD and story writing, design documents, reviews and decisions;
  - **development work:** code, tests, the build, and fixing what review finds.
- **AC3:** **Measured beats estimated.** Where the token ledger has measured a story, the measured figure is used and labelled "measured". Otherwise the estimate comes from the measured cost of comparable stories of the same size and kind, with the comparison named. A story that cannot be estimated yet shows TBD.
- **AC4:** **Scope** is every V1 story: Platform Core, the platform services, DocFlow V1, AutoRep V1 and the 01scale site, matching E8's scope.
- **AC5:** The estimates live in one data file next to the token ledger, and feed `CORE-V1-E8-06` (Claude Code cost per story) and `CORE-V1-E8-07` (the difference). The page lists them per story, with product and development shown separately and subtotals per epic and product.
- **AC6:** `npm run costs` keeps working; the estimates never overwrite a measured cost.
- **Service:** Site (`apps/web`), `scripts/costs/` and docs
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-09 · Human cost script and skill — M
**Status:** Done (22 Nov 2026).
As the owner, I want the human team's cost worked out by one script from the stories, so the site, the issues and the projections all use the same numbers and none is typed by hand (Nikhil's request, 22 Nov 2026).
- **AC1:** `docs/process/cost-model.json` holds the cost model: person-days per size (S 3, M 8, L 15, from `docs/platform/core/v1/DECISIONS.md`) and a loaded rate per role. Until CORE-V1-E8-02 sets the other roles, it has one: engineer, $1,000 per person-day (Nikhil, 22 Nov 2026).
- **AC2:** `npm run human-costs` (`scripts/costs/human_costs.py`) reads every story's ID, title and size from the epics files (MVP1 and AutoRep V1), and which stories are done from closed GitHub issues (`gh api search/issues`), saved into the cost model file so the site build needs no network. It writes `app/how-its-built/human-costs.ts` with, per story and in total: size, person-days, estimated human cost, and the measured token cost from the ledger where there is one.
- **AC3:** Two totals: **estimated human cost so far** (done stories) and **projected human cost** (every MVP1 story, AutoRep V1 included). A story without a size is listed as TBD, not guessed.
- **AC4:** A skill, `estimate-human-cost`, says when to run it (when an issue is closed, when stories are added or resized) and the rules: sizes only from the epics files, the rate always shown as an assumption until CORE-V1-E8-02, nothing entered by hand. CLAUDE.md step 8 points to it for the cost on a closed issue.
- **AC5:** Tested with Vitest or a Python test on a small sample epics file: sizes parsed, a missing size reported as TBD, the totals add up.
- **Service:** Repository tooling (`scripts/costs/`) and Site data
- **API design:** No endpoints.
- **Database design:** No tables.

### CORE-V1-E8-12 · Four estimates per story, and the plan without and with Claude Code — M
As a product manager, I want every story estimated four ways (product and development work, each without and with Claude Code) and the roadmap planned both ways, so I can see what Claude Code changes and pull reports by story (Nikhil, PR #189).
- **AC1:** Every story on the roadmap has four estimates in person-days: **product work without Claude Code**, **product work with Claude Code**, **development work without Claude Code** and **development work with Claude Code**. Without Claude Code they come from the story's size (stories the product manager owns are all product work; on an engineering story a stated share is product work); with Claude Code they are scaled by stated factors. The share and the factors live in `docs/process/cost-model.json` (`estimates`), each marked as an assumption until Nikhil decides it.
- **AC2:** `npm run roadmap` (now `roadmap:v1`) plans the team (3 engineers and 1 product manager) twice, without and with Claude Code, and writes `docs/process/estimates.csv` (now `docs/process/roadmap/v1/estimates.csv`): one row per story with its four estimates, owner and planned months, for reports.
- **AC3:** The Roadmap tab compares the two: each milestone's month and day both ways, a team chart for each on the same scale, a month board that switches between them, the four estimates per story and per wave, the assumptions in words, and the product manager's load in each plan.
- **AC4:** When an engineer has nothing ready, the plan gives them a spike (`SVC-V1-E3-10`, `SVC-V1-E6-05`), so spare time in month 2 goes to research on external services (Nikhil, PR #189).
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode; the switch works without JavaScript and by keyboard.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#192, PR #193; issue closed 26 Nov 2026). Grew in review into roadmap versions v1 to v4. It delivers part of `CORE-V1-E8-03` (effort split into product and development) and of `CORE-V1-E8-04` (a dependency-aware timeline, here for 3 engineers and a product manager rather than 5 engineers); those stories stay open for their other criteria.**

### CORE-V1-E8-13 · Roadmap v5: a second product manager, and the cost of each plan — M
As a product leader, I want the roadmap to show what a second product manager changes and what each plan costs, without and with Claude Code, so staffing and tools are decided on numbers (Nikhil, 26 Nov 2026).
- **AC1:** Roadmap v5 (`docs/process/roadmap/v5/`, `npm run roadmap:v5`, How It's Built › Roadmap › v5) plans 3 engineers and 2 product managers, and includes the product manager stories added on 26 Nov 2026 (`DOCFLOW-V1-E10-06`, `DOCFLOW-V1-E11-04`, `DOCFLOW-V1-E12-07`, `DOCFLOW-V1-E13-06`, `DOCFLOW-V1-E14-05`, `DOCFLOW-V1-E14-06`, `DOCFLOW-V1-E15-04`, `DOCFLOW-V1-E16-01`) and the joint marketing AI agent (`DOCFLOW-V1-E11-03`).
- **AC2:** Each plan's cost: product days at the product manager rate and development days at the engineer rate (both $1,000 a day, `docs/process/cost-model.json`), counting the sprint product work and the joint sessions; shown without and with Claude Code, as the cost of the work and the cost of the team over the plan's length.
- **AC3:** v4 is frozen with the gaps its review found, and v5's page opens with what it adds.
- **AC4:** Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#242, PR #251; issue closed 27 Nov 2026). Roadmap v5: two product managers and the cost of each plan; v4 frozen with its gaps.**

### CORE-V1-E8-14 · Roadmap v6: product work two sprints ahead, environments early, and tokens in the cost — M
As a product leader, I want the roadmap to act on my review of v5, so that no one sits idle for months, engineers never wait for product work, and the cost includes Claude Code's tokens (Nikhil, 27 Nov 2026).
- **AC1:** Roadmap v6 (`docs/process/roadmap/v6/`, `npm run roadmap:v6`, How It's Built › Roadmap › v6) opens with Nikhil's observations on v5 and the decision for each.
- **AC2:** The environments, staging and backups (`DOCFLOW-V1-E9-02` to `DOCFLOW-V1-E9-04`) are planned with the foundation; the sales demo and the support and configuration trainings need staging and the steps they show, not the whole journey.
- **AC3:** Product manager work runs in sprints and is ready ten working days before the engineering work that needs it; product manager stories can roll over without a limit in the forecast.
- **AC4:** Each plan's cost is the team for its length plus, with Claude Code, the projected token cost of the remaining stories (measured cost per person-day, three times for engineering stories, plus 25% for questions and process).
- **AC5:** v5 is frozen with Nikhil's observations as its gaps. Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built. Roadmap v6.**

### CORE-V1-E8-15 · Total Cost from the latest roadmap: so far and projected — M
As a product leader, I want Total Cost to show what has been spent and what the rest will cost, priced the way the roadmap plans the work, so the cost of building with and without Claude Code is one consistent story (Nikhil, 27 Nov 2026).
- **AC1:** Total Cost has two tabs, **So Far** and **Projected** (they replace the four tabs of `01SCALE-V1-E8-10`; the four earlier addresses open the tab that replaced them).
- **AC2:** So Far shows the tokens spent and what a human team would have cost for the stories built, priced like the roadmap: product days at the product manager rate, development days at the engineer rate; a built story the roadmap does not plan is engineering work plus the product manager's sprint share. Each story is listed in a folded table; the existing token detail stays below.
- **AC3:** Projected reads **the latest roadmap version** and shows, without and with Claude Code, the team for the plan's length, the projected tokens and the total, the days the stories take, and when DocFlow goes live. Stories in scope that the roadmap does not plan are listed with their size, not priced.
- **AC4:** The figures are generated by `npm run total-cost` (`scripts/costs/total_cost.py`) into `app/how-its-built/total-cost.ts`; none is typed by hand.
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built.**

### CORE-V1-E8-16 · Token Costs: Product and Engineering, so far and projected — M
As a product leader, I want token spend shown as Product versus Engineering, each spent so far and projected for the rest, so I can read it the way I read a team's budget, with nothing Claude did left out (Nikhil, 27 Nov 2026).
- **AC1:** The Token Costs tab keeps its cost baselines, its row of totals (order of `01SCALE-V1-E0-45`) and the token yield formula, then shows one table, **one row per epic** (Nikhil's layout, 27 Nov 2026), then a **Pre-requisites** row and a **Total** row. Columns: **Product** and **Engineering**, each with **Actuals** and **Projected**, each of those with **Tokens, Build cost, Rework cost and Total**; then a **Grand total** of Actuals, Projected and Total. No story-level view. It replaces the story and scaffolding tables of `CORE-V1-E0-13` AC3.
- **AC2:** Every ledger row is classified by Nikhil's rules (recorded in `docs/platform/core/v1/DECISIONS.md`): Product for PRDs, epics and stories, business functions, cost and roadmap work, non-technical documents and UX design; Engineering for code, architecture and sequence diagrams; API spec, data model and schema 75% Product, 25% Engineering; pre-requisites split by subject. Each story area goes to the first epic its ID names, or to the epic given for it. The classification and the epic of each area are one data file, `docs/process/token-classes.json`; `npm run costs` stops on a row or area it does not cover.
- **AC3:** Projected comes from the latest roadmap version (its cost by story, through `app/how-its-built/total-cost.ts`): each remaining story on the side of its owner there (product manager → Product, engineer → Engineering), priced by the roadmap's token rule. The roadmap gives one figure per story, so projected Tokens, Build and Rework show "—". Any cell with no data shows "—". Pre-requisites are one row with no build/rework split and no projection (turning them into an epic is `CORE-V1-E8-17`); tool overhead is in that row.
- **AC4:** The Total row equals the tab's total so far; its projected equals the token cost on Total Cost's Projected tab. No figure is typed by hand.
- **AC5:** The table is for wide screens (1280 pixels and up), in light and dark mode. Below that it is replaced by a short message: "Open on a laptop or desktop to see this report." The rest of the tab works from 320 pixels.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built.**

### CORE-V1-E8-17 · Pre-requisite work as an epic with stories and a projection — M
As a product leader, I want the work tied to no story (product discovery, questions, git and merges, cost recording and handoffs, access and tooling) to be an epic with stories, so it is documented, estimated and projected, and shows on the Token Costs table like every other epic (Nikhil, 27 Nov 2026: for now it stays one Pre-requisites row; this story is for later). Issue #258.
- **AC1:** A new epic (working name "Ways of working") has a sized story for each kind of pre-requisite work: product discovery and vision; questions and learning; git, pull requests and merges; cost recording, issue closing and handoffs; access and tooling.
- **AC2:** Every pre-requisite row in the token ledger is assigned to one of these stories; the Product and Engineering classification still applies.
- **AC3:** The Token Costs table shows the epic in place of the Pre-requisites row: actuals from the ledger (build and rework "—"); projected from the roadmap's allowance for questions and process (today 25% on top of each remaining story), moved out of the story figures into this row, so the grand total does not change.
- **AC4:** The roadmap and Total Cost read the same allowance, so the tabs agree.
- **AC5:** The tab's definitions and the `record-token-costs` skill say how new pre-requisite work is assigned.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: not started.**

### CORE-V1-E8-18 · Stories in two phases: product, then engineering — L
As a product leader, I want every story estimated and costed the way the work really happens, so the plan, the human cost and the token cost all tell the same story (Nikhil, 27 Nov 2026). A story starts as an empty shell. The product manager takes it to **ready to develop**, which is the product phase and product token cost. Engineers then build it, which is the engineering phase and engineering token cost. Some stories are product only (pricing, GTM strategy), some engineering only (sandbox set-up).
- **AC1:** Every MVP1 and AutoRep story has **two sizes**, a product size and an engineering size (S, M, L or none), on one line in the epics file: `- **Sizes:** product M · engineering S`. Each size is that phase's full effort, joint time included (the PM in acceptance, engineers in refinement); the flat 10% and 25% add-ons of the roadmap are retired.
- **AC2:** The **product phase** covers everything up to ready to develop: requirements and acceptance criteria, UX (user journeys, UI flows) and the technical design (API spec, data model, schema, architecture, sequence diagrams). Nikhil is a technical platform PM, and design is done with PM and UX before development starts. The **engineering phase** covers the build, tests and release. This replaces the 75% / 25% rule for API spec, data model and schema.
- **AC3:** Each epic gets a product-only story for its PRD and epic (for example `SVC-V1-E3-00 · PRD and epic`).
- **AC4:** Claude Code proposes the two sizes for every story in a CSV, done stories included; Nikhil reviews them before they go into the epics files.
- **AC5:** A new roadmap version, v7 (v6 frozen first, in its own commit), schedules each story's product phase before its engineering phase; `npm run human-costs` and Total Cost price product days at the product manager rate and engineering days at the engineer rate.
- **AC6:** Every token ledger request carries a **phase** (product or engineering), tagged when it is recorded; past requests are re-tagged from their summaries, with a mixed request split evenly and noted. Rework counts to the phase that does it (an engineer redoing work after a requirement change is engineering rework), with the cause in the summary. The Token Costs table reads the phase instead of the per-story shares in `docs/process/token-classes.json`; pre-requisites keep their classification by subject. The `record-token-costs` skill says how to tag.
- **AC7:** Projected tokens are worked out per phase: each remaining story's product size at the measured product rate and its engineering size at the measured engineering rate.
- **Service:** Site (`apps/web`), `scripts/costs/` and `scripts/site/`
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #259. **Status: not started.** It may be split when it is picked up (sizes and roadmap v7; ledger phases).
