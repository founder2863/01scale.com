# MVP1 — Epics and issues

Source: `docs/prd/MVP1-PRD.md`. Evals: `docs/evals/EVALS.md`.
Each story becomes one GitHub issue: `[ID] Title`. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15 (Nikhil's decision on PR #125; it replaced S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days).
Acceptance criteria (AC) use Given / When / Then. A story is done when all its AC pass, tests exist for its logic, and its evals (if any) meet thresholds.

**Architecture.** 01scale is a set of independent platform services (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery) behind one gateway, and DocFlow is the first app assembled from them. See `docs/architecture/ARCHITECTURE.md`. Every story names the **Service** that owns it and carries an **API design** (endpoints, request, response, errors) and a **Database design** (tables in that service's own schema). They are the contract for the story: review them before code is written, and change the story first if the design needs to change. Shared rules are in `docs/architecture/API-DESIGN.md` and `docs/architecture/DATABASE-DESIGN.md`. Nothing here is built until its story is picked up.

---

## E0 · Foundation
**Goal:** the plumbing every later epic relies on.

### MVP1-E0-01 · Database and migrations — S
As a developer, I want Neon Postgres with Drizzle migrations so the schema evolves safely.
- **AC1:** Given a service's `DATABASE_URL` is set, when that service deploys, then its pending migrations run before the new version serves traffic. Each service migrates only its own schema.
- **AC2:** Given a test run, when tests use the database, then they run against PGlite with the same migrations and need no network.
- **AC3:** One Neon project holds a separate schema and database role per service. A test proves a service's role cannot read another service's schema. Each service's tables are created by the story that needs them.
- **Service:** Platform (service template)
- **API design:** No endpoints.
- **Database design:** One Neon project; each service has its own Postgres schema (`identity`, `upload`, `extraction`, `review`, `payment`, `delivery`, `docflow`) and its own database role that can reach only that schema. No foreign keys between schemas: another service's record is stored as a plain ID. Conventions for every table: `id uuid` primary key (UUIDv7), `created_at timestamptz default now()`, snake_case, status as `text` with a `CHECK` list, money as integer minor units + ISO currency, `owner_id uuid` (the user ID from the access token) on every user-owned table with an index.

### MVP1-E0-02 · Audit log — S
As the owner, I want every important event recorded so I can trace what happened.
- **AC1:** A single `audit(actorId, action, target, metadata)` helper in the service template writes to that service's `audit_events`.
- **AC2:** The metadata is checked against an allow-list: document contents, tokens and full card or phone numbers are rejected by a unit test.
- **AC3:** Actions are a fixed list (`auth.*`, `document.*`, `review.*`, `order.*`, `delivery.*`).
- **Service:** Platform (service template)
- **API design:**
  - `GET /api/{service}/v1/audit-events` (signed in) — List my audit events in that service (admins: all users). Query `action`, `cursor`, `limit` → `200 {data: [AuditEvent], next_cursor}`.
- **Database design:** In every service's schema: `audit_events` (id, actor_id, actor_type `user|api_key|service|system`, action, target_type, target_id, metadata jsonb, request_id, created_at). Append-only: the service's role has no `UPDATE` or `DELETE` grant on it.

### MVP1-E0-03 · CI — S
- **AC1:** On every PR, lint, typecheck and unit tests run in GitHub Actions for each service or app the PR touches, and the PR can't merge if they fail.
- **AC2:** Given a PR with the label `evals`, the eval workflow runs and posts its summary as a PR comment.
- **Service:** Platform (service template)
- **API design:** No endpoints. Each service's pipeline also fails if its committed OpenAPI file differs from the one generated from code.
- **Database design:** No schema change. Each service's pipeline runs its migrations against PGlite to prove they apply from empty.

### MVP1-E0-04 · Eval harness skeleton — M
As the owner, I want `npm run eval` so the quality of LLM output is measured, not guessed.
- **AC1:** `npm run eval -- --set dev` runs every case in `evals/datasets/invoices/dev`, compares the output with ground truth and writes `evals/reports/<date>-<prompt-version>.md`.
- **AC2:** The report shows each metric from `EVALS.md` §MVP1 with pass/fail against its threshold, plus cost and latency.
- **AC3:** The command exits non-zero if any MVP1 threshold fails, or if a metric drops more than 2 points from the saved baseline.
- **AC4:** With `--record`, model responses are saved as fixtures, so later runs can use `--replay` without API calls.
- **Service:** LLM Extraction
- **API design:** No endpoints; the eval harness is a CLI in the Extraction service.
- **Database design:** No schema change; datasets and reports are files in `evals/`.

### MVP1-E0-05 · API contract in every service — M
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

### MVP1-E0-06 · Agent access: API keys and MCP — M
As an AI agent acting for a user, I want to authenticate without a browser and discover what I can do.
- **AC1:** A signed-in user can create, list and revoke API keys on `/account/api-keys`. The secret (`sk_01s_…`) is shown once; only its hash is stored, in Identity.
- **AC2:** `Authorization: Bearer <key>` is accepted by the gateway wherever a session cookie is, limited to the key's scopes (`upload:read`, `upload:write`, `extraction:read`, …). Keys can never manage keys, change the password or delete the account.
- **AC3:** Every service has an MCP server at `POST /api/{service}/mcp` exposing its operations as tools with the same names, inputs and outputs as its OpenAPI document. A test fails if an operation tagged `agent` has no matching tool.
- **AC4:** Every API-key and MCP call is audited with `actor_type: api_key` and the key ID.
- **AC5:** Payment still needs a human: an agent receives a `checkout_url` for the user to open and cannot complete payment itself.
- **Service:** Identity, plus every service
- **API design:**
  - `GET /api/identity/v1/api-keys` (signed in) — List my API keys (name, prefix, scopes, last used). Never returns the secret. → `200 {data: [ApiKey]}`.
  - `POST /api/identity/v1/api-keys` (signed in) — Create an API key for an agent or script. The secret is shown once. Body `{name, scopes[], expires_at?}` → `201 {api_key, secret}`. Session only: a key cannot create keys. Errors: `422`.
  - `DELETE /api/identity/v1/api-keys/{keyId}` (signed in) — Revoke an API key immediately. → `204`. Errors: `404`.
  - `POST /api/{service}/mcp` (signed in) — That service's MCP server: its operations exposed as tools for AI agents. Streamable HTTP. Tools map 1:1 to the service's OpenAPI `operationId`s and call the same service functions as the REST handlers.
- **Database design:** `identity.api_keys` (id, user_id → users, name, prefix, key_hash unique, scopes text[], last_used_at, expires_at, revoked_at, created_at). Only the SHA-256 hash of the secret is stored; `prefix` (first 8 characters) is kept for display.

### MVP1-E0-07 · Service template — L
As the owner, I want one template every service is built from, so each new service is mostly copying and all of them behave the same way.
- **AC1:** The repository is one workspace: `apps/web` (the site and gateway), `apps/docflow`, `services/<name>` for each platform service, and `packages/` for shared code. Each service has its own package, version, changelog and Vercel project.
- **AC2:** `packages/service-kit` provides: access-token verification, the error format, request IDs and structured logs, the audit helper, idempotency, cursor pagination, OpenAPI and MCP generation, and signed outbound events.
- **AC3:** A boundary check fails the pipeline if a service imports another service's code or names another service's schema. Services depend only on each other's published contract.
- **AC4:** Each service has its own pipeline, triggered only by changes to its folder or to `packages/`, and deploys on its own. Reverting one service does not redeploy the others.
- **AC5:** Outbound events are written in the same database transaction as the change (outbox) and delivered with an HMAC signature and retries.
- **AC6:** Each service ships a UI package (`packages/ui-<name>`) of React components that call only its API, and a product page on 01scale.com built from the shared template (`MVP1-E0-10`): Read Me, Requirement EPIC, User Journey, UI Components, API Spec, Data Model and Schema, plus a try-it demo and its MCP tools once the service is live.
- **AC7:** Every call to another service has a timeout and a safe retry; a service being down returns a clear `503` problem response, never corrupt data.
- **AC8:** Calls to other services go through the gateway (decision on #21), with the caller's token, a service token or a delegated token (decision on #24). Every endpoint states the scope it needs.
- **AC9:** An event goes only to the app that started the work, found by its `reference` prefix (`EVENT_ROUTES`); platform-wide events such as `identity.user.deleted` go to every service and app (decision on #13).
- **AC10:** `service-kit` includes a **mock generator**: given a service's OpenAPI contract and sample responses, it serves a mock of that service's API. The tool is shared; each service keeps its own mock data, synthetic only, in its own folder. Try it (`MVP1-E0-18`) and apps building against a service before it ships use it (Nikhil's decision on PR #87).
- **Service:** Platform (service template)
- **API design:** No endpoints of its own. The template gives every service the endpoints in E0-02, E0-05 and E0-06, access-token verification, the error format, and signed outbound events: `POST <subscriber_url>` with `{event_id, type, occurred_at, data}` and an `X-01scale-Signature` HMAC header, retried with backoff.
- **Database design:** In every service's schema: `outbound_events` (id, type, payload jsonb, subscriber, status `pending|delivered|failed`, attempts, next_attempt_at, created_at). Events are written in the same transaction as the change they describe, then delivered (outbox pattern), so an event is never lost or sent for a change that rolled back.

### MVP1-E0-08 · Gateway — M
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

### MVP1-E0-09 · DocFlow app shell — M
As the owner, I want DocFlow to be a thin app that only connects platform services, so the next app can be built the same way.
- **AC1:** `apps/docflow` holds the DocFlow pages, its own API under `/api/docflow/v1`, and one table of process records. It contains no identity, storage, extraction, review, payment or email logic.
- **AC2:** DocFlow calls the services' APIs in a fixed order: upload → extraction → review → payment → delivery. It forwards the user's access token, or, for a step with no person present, a delegated token for them from Identity (decision on #24), so each service applies its own ownership checks. All calls go through the gateway (decision on #21).
- **AC3:** DocFlow reacts to signed service events on its webhook (extraction finished, order paid, user deleted) and each event is processed once.
- **AC4:** A boundary check fails the pipeline if a platform service refers to DocFlow.
- **AC5:** DocFlow acts only on events about a document's current job or order, and every step can be retried after a failure halfway without doing it twice (review findings M4, M5).
- **Service:** DocFlow app
- **API design:**
  - `POST /api/docflow/v1/webhooks/{service}` (service) — Receives signed events from platform services and moves the process forward. HMAC-signed body `{event_id, type, occurred_at, data}` → `200`. Idempotent on `event_id`. Handles `extraction.job.completed|failed`, `payment.order.paid|expired|failed`, `identity.user.deleted`. Errors: `401` bad signature.
- **Database design:** `docflow.documents` (id, owner_id, file_name, file_id, job_id, review_task_id, order_id, status `pending_upload|uploaded|rejected|extracting|extraction_failed|needs_review|reviewed|paid`, created_at). The process record: it holds only IDs of records owned by other services. `docflow.inbound_events` (event_id primary key, type, created_at) gives idempotency.

### MVP1-E0-10 · Site navigation and product page template — M
As a hiring manager, I want every module to have its own page laid out the same way, on any device, so I can judge the product thinking quickly.
- **AC1:** The site has four navigation items: Home, Products, Platform and How It's Built (Platform replaced Architecture in `MVP1-E0-22`).
- **AC2:** The Products menu is organized at two levels, MVP1 and MVP2, with the numbered modules under each. Every number is fully visible on a phone, including 10 to 15.
- **AC3:** Choosing a module opens its own page in the same tab, with a service introduction at the top and its sections, in the order and groups of `MVP1-E0-21` (originally seven: Read Me, Requirement EPIC, User Journey, UI Components, API Spec, Data Model and Schema). On a desktop the sections are a vertical list on the left; on a phone or tablet they are a bar that scrolls sideways and stays in view.
- **AC4:** Every module uses the same template. A section whose design is not finalized shows "Coming Soon..." and says what will appear there. Requirements, endpoints and data notes that already exist in the stories are shown.
- **AC5:** All seven sections are filled for Login using AWS (Identity, version 1).
- **AC6:** Pages use the full width of the screen and work at 320, 390, 768, 1024, 1440 and 1920 pixels wide, in light and dark mode, with no sideways scrolling of the page.
- **AC7:** Old addresses keep working: `/demos` opens Products and `/demos/login` opens Login using AWS.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints. The pages are static and read their content from `app/products/data.ts` (generated from the stories in `docs/epics/`) and `app/products/identity.ts` (generated with `docs/services/identity/`).
- **Database design:** No tables.

### MVP1-E0-11 · Product vision page and flow diagram — S
As a hiring manager, I want one page that explains the whole product and shows where each component fits, so I understand the parts in context.
- **AC1:** In the Products menu and on the Products page, the group headings read "DocFlow Platform MVP1" and "DocFlow Platform MVP2". Choosing a heading opens the product vision page.
- **AC2:** The product vision page explains: what the product is, the problem and who it is for, why I am building it, why it is built from platform components, and what the end product will be (MVP1, MVP2, later).
- **AC3:** The page shows the whole flow as a diagram: Sign in → Upload → Extract → Review → Results → Pay → Deliver, with the component behind each step and what the step does. Each step opens that component's page.
- **AC4:** Every component page shows the same flow under its introduction, on every tab, with that component's step highlighted and the other steps visibly greyed out. The heading above it links to the vision page.
- **AC5:** A module that spans steps (for example web enrichment and chat correction) highlights each step it belongs to. MVP2 modules highlight the step they extend.
- **AC6:** On a phone every step is visible at once, so the highlighted step is never off-screen.
- **AC7:** The product name is defined in one place on the site, so a rename is a single edit. DocFlow is the working name, the same as in the design documents and API addresses.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints. The flow and the mapping of modules to steps live in `app/products/flow.tsx`.
- **Database design:** No tables.

### MVP1-E0-12 · Design skills and How It's Built page — M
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

### MVP1-E0-13 · Token cost tracking — S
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


### MVP1-E0-14 · Market Outlook section on every module page — M
As a hiring manager, I want to see why each platform component matters in the market, so I can judge the product thinking behind it, not only the build.
- **AC1:** Every module page has a **Market Outlook** section, the first in its navigation, before Read Me (Nikhil's decision on PR #87). It covers four things: **how big the market is**, **why I am building this component**, **where I have used it** in my own work, and **the key market players**.
- **AC2:** Market size gives a figure, the year it refers to, and its source with a link (an analyst report, a public filing or a company's own statement). A figure without a source is not shown. Where sources disagree, the range is shown with each source.
- **AC3:** Key market players are listed with one line each on how they approach the problem (for Identity, for example, a managed service such as AWS Cognito, an identity platform such as Okta or Auth0, and a developer-first product such as Clerk), and where this component sits against them.
- **AC4:** "Why I am building this" and "Where I have used it" are Nikhil's own words, written in the first person. Claude may draft the research parts but never invents personal experience; until Nikhil writes those two parts, they show "Coming Soon...".
- **AC5:** Each module's market content lives with its design (`scripts/site/<key>_design.py` or a file beside it) and is generated into the page with `npm run site:data`, like every other section. A skill (`design-market-outlook`) states how to research it: sources to prefer, how to cite, how recent a figure must be, and what never to invent.
- **AC6:** The section shows the date it was last researched. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-15 · PRD Reference section on every module page — S
As a hiring manager, I want to trace each module back to the product requirements, so I can see that what was designed is what the product needed.
- **AC1:** Every module page has a **PRD Reference** section in its navigation, after Read Me. It lists the PRD sections the module implements (for example MVP1 PRD §8 Functional requirements and §12 Non-functional requirements for Upload), each with a link to that section of `docs/prd/MVP1-PRD.md` or `docs/prd/MVP2-PRD.md`.
- **AC2:** Each referenced requirement shows the stories that deliver it, so the trace runs PRD → story → design on one screen.
- **AC3:** A requirement the module's stories do not cover yet is listed as a gap, not hidden.
- **AC4:** The mapping is kept in one place per module and generated into the page with `npm run site:data`. When a PRD section or a story changes, the page data changes in the same PR.
- **AC5:** A module whose mapping is not done yet shows "Coming Soon...". The section works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-16 · MCP section on every module page — M
As a developer or an AI agent, I want to see each module's MCP tools on its page, so I know what an agent can do with the component and how to connect.
- **AC1:** Every module page has an **MCP** section in its navigation, after API Spec. It lists the module's MCP tools, generated from its API spec: the tool name (`<service>.<operationId>`), what it does, its inputs, the scope it needs, and the endpoint it mirrors.
- **AC2:** Operations an agent cannot complete alone are marked and explained: session-only actions (API keys, password, deleting the account) and payment, where the agent gets a `checkout_url` for a person to open (`MVP1-E0-06` AC5).
- **AC3:** The section shows how to connect: the service's own server (`POST /api/{service}/mcp`), the combined server at the gateway (`POST /api/mcp`), and a copyable client configuration that uses an API key from an environment variable, never a real key.
- **AC4:** It also states the limits that apply to agents: 10 requests a minute in total with an API key, so no batch use yet (decision on PR #64).
- **AC5:** Until a module's MCP server is built, the section shows its designed tools marked "Designed, not live". Once built, it reads the tool list from the live server's contract, so the page and the server cannot drift apart.
- **AC6:** A module with no designed endpoints shows "Coming Soon...". The section works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and design tooling; tools come from each service's API spec (`MVP1-E0-05`, `MVP1-E0-06`)
- **API design:** No new endpoints. Reads each service's API spec now, and its `GET /api/{service}/v1/openapi.json` once built.
- **Database design:** No tables.

**Order and grouping of sections on a module page:** see `MVP1-E0-21`.

### MVP1-E0-17 · Explain how token yield is calculated on the Token Costs dashboard — S
As a hiring manager, I want the Token Costs dashboard to explain how token yield is worked out, so I can trust the number and understand what a low yield means.
- **AC1:** The Token Costs tab shows the formula on a single line, under the totals: **Token yield = build ÷ (build + rework)**, with "How is this calculated?". It stays on one line on every screen. Selecting it, by tap, click or keyboard, opens the explanation below; selecting it again closes it (Nikhil's design, 19 Nov 2026).
- **AC2:** The explanation says what 100% and 50% mean, and explains the three steps in plain words: **measure** (every token of every request is read from the Claude Code session record, nothing estimated or typed by hand), **classify** (each request is labelled build, rework or scaffolding against a story, with each label's meaning; scaffolding is left out of a story's yield) and **compute** (per story, then across stories).
- **AC3:** It shows a worked example taken from the live data: one story's build and rework tokens and the resulting yield, generated by `npm run costs` so it never goes stale.
- **AC4:** It explains the two totals: token yield across stories (build ÷ build + rework), and the share of all tokens that went into kept story work (scaffolding included).
- **AC5:** It states the caveats: yield is on tokens, not dollars, and most tokens are cheap cache re-reads (the cost-based yield is shown beside it for comparison); the build/rework/scaffolding labels are my judgement, listed row by row in the ledger with a link to it; a request after a break of more than an hour carries the cost of reloading the conversation; and a low yield means a decision changed after work was done, not that the work was poor.
- **AC6:** The panel works from 320 to 1920 pixels wide, in light and dark mode, and its numbers come from `app/how-its-built/costs.ts`, never typed into the page.
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E0-18 · A working journey on every module page ("Try it") — L
As a hiring manager, I want to click through a module's journey with its real screens, not only read about it, so I can judge the product experience in a minute.
- **AC1:** The User Journey section has a **Try it** mode beside the written journey. Each step is the module's real UI component, which I can click and type into; the written step for where I am is highlighted beside it.
- **AC2:** Before a service is built, Try it runs against a **mock of the service's API**, generated from its API spec and sample responses, with synthetic data only. Once the service is live, the same journey runs against the real API with test data, and the page says which.
- **AC3:** Try it covers the main journey and at least one failure from the journey's "When something goes wrong" table (for example an unsupported file, or a payment that's declined).
- **AC4:** No sign-up is needed, nothing is stored between visits, a **Reset** button starts again, and no real user's data is ever used (Nikhil's privacy rule).
- **AC5:** It works with touch and keyboard, from 320 to 1920 pixels wide, in light and dark mode. Where a step happens on an outside page (Cognito sign-in, Stripe Checkout), Try it shows a clearly labelled stand-in.
- **Service:** Site (`apps/web`) and each service's UI package; uses the design system (`MVP1-E0-19`)
- **API design:** No new endpoints. The mock answers exactly as each service's API spec says, and once live the page calls the gateway like any client.
- **Database design:** No tables.

**Status: DocFlow V1 built as a whole-journey prototype (22 Nov 2026).** It sits in DocFlow's User Journey section (`/products/docflow/user-journey#try-it`), with a Try it link on the Overview and a full-screen copy at `/products/docflow/try` (Nikhil's decision, 22 Nov 2026). It runs the journey from sign-in to download against an in-browser mock of each service's designed API, with the written journey highlighted beside it, an API-call log, Reset and three failures (an unsupported file, a failed extraction, a declined card), plus a failed check at Complete review. Its screens come from the services' UI packages (`packages/ui-identity`, `ui-upload`, `ui-extraction`, `ui-review`, `ui-payment`, `ui-delivery`, `MVP1-E0-07` AC6), each calling only its own API through a client the app supplies. The per-module Try it in each service's User Journey section is still to build; the mock moves to service-kit's generator (`MVP1-E0-07` AC10).

### MVP1-E0-19 · Design system: shared tokens and base components (`packages/ui-core`) — M
As the owner, I want every service's screens to share one look and one set of base components, so the platform looks like one product while each service stays independent.
- **AC1:** `packages/ui-core` holds the **design tokens** (brand colours including `#0b00bf`, type, spacing, radius, shadows, light and dark themes) and **base components**: button, input, select, checkbox, card, badge, dialog, tabs, toast and form-field errors, plus alert, progress bar, skeleton and spinner, which every service's loading and failure states need (added when building the DocFlow prototype, 22 Nov 2026).
- **AC2:** Every base component is keyboard reachable, has visible focus, labelled controls and WCAG AA contrast, and works at 320 pixels wide in both themes, so every service gets accessibility for free.
- **AC3:** It contains **no business logic and no calls to any service**. Each service's UI package (`packages/ui-<service>`) builds on it and pins its version, so services stay independent and update on their own schedule.
- **AC4:** The site itself uses the same tokens, so the site and the services' components look the same.
- **AC5:** The UI Components section of every module page shows each component **live, in each of its states** (loading, empty, error, success), from the same packages, as a component gallery.
- **AC6:** The design rules in `docs/process/DESIGN-RULES.md` and the `design-ui-components` skill say to build on `ui-core` and never restyle its base components inside a service.
- **Service:** Platform (`packages/ui-core`); every service's UI package; Site

**Status: built (22 Nov 2026).** AC1 to AC4 and AC6 are built in `packages/ui-core` 0.1.0, and the site imports its tokens. AC5: every built component is shown live, from its package, in each of its designed states, on its module's UI Components section (`app/products/gallery/`), with a stand-in client fixed to each state and synthetic data. To complete the galleries for what a DocFlow user meets, ten more pieces were built: Identity's SessionProvider and useSession(), SignOutButton, RequireSignIn and SignInError; Upload's useUpload(), FileList, OpenFileButton and DeleteFileButton; Extraction's useExtractionJob(); and Payment's OrderList. The account screens (AccountDetails, PasswordChangeButton, DeleteAccountDialog, ApiKeysManager) and the admin screens (JobsTable, EvalCandidatesTable, AccuracyReport) are marked "Designed, not built yet" and come with their own stories: `MVP1-E1-09`, `MVP1-E3-07` and `MVP1-E4-05` (Nikhil's decision, 22 Nov 2026). Closed with PRs #161, #162 and #163.
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-20 · Architecture & System Design section for every service and app — M
As a hiring manager or an engineer, I want each service and app to show its own architecture and system design, so I can judge the engineering behind it, not only its API.
- **AC1:** Every module page, including the DocFlow app's, has an **Architecture & System Design** section with:
  - a **context diagram:** who calls it and what it calls, always through the gateway;
  - its **inside:** API routes, service functions, database schema, outbox and inbox, background jobs, and outside providers (Cognito, S3, Claude, Stripe, Resend);
  - **sequence diagrams** for its two or three key flows;
  - **deployment:** its Vercel project, environment variables by name, and later changes such as AWS Lambda for Extraction;
  - **non-functional design:** latency and availability targets, scaling and limits, failure modes and what the person sees, security, and cost per use;
  - its **decisions** (links to the decision log) and how it evolves from version 1 to version 2.
- **AC2:** Diagrams are written as text (Mermaid) in the module's design source and generated into the page and the docs, like every other section; nothing is drawn by hand.
- **AC3:** A new skill, `design-system-architecture`, says how to write the section; `design-module` runs it, and `review-architecture` checks that every module's section agrees with its API spec, its data model and `ARCHITECTURE.md`.
- **AC4:** A module whose section is not designed yet shows "Coming Soon...". The section works from 320 to 1920 pixels wide, in light and dark mode, and diagrams stay readable on a phone.
- **Service:** Site (`apps/web`) and design tooling (skills and `scripts/site/`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-21 · Module page: section order and grouped navigation — S
As a visitor, I want the fifteen sections of a module page in a logical order and grouped, so I can find what I care about quickly, including on a phone.
- **AC1:** The sections are in this order, under four headings (Nikhil's decision on PR #87, Market Outlook first):
  - **Product:** Market Outlook, Read Me, PRD Reference, Requirement EPIC, Metrics, Monetization, GTM, Support (the last four from `MVP1-E0-27` to `E0-30`);
  - **Design:** Architecture & System Design, User Journey (with Try it), UI Components (live);
  - **Interfaces:** API Spec, MCP;
  - **Data:** Data Model, Schema.
- **AC2:** On a desktop the headings appear in the left menu. On a phone or tablet, the sideways-scrolling bar keeps the same order, with each group's first section marking where the group starts.
- **AC3:** `/products/<module>` opens **Market Outlook**. Every section keeps its own address. The Read Me moves from `/products/<module>` to `/products/<module>/readme`, and `/products/<module>/market-outlook` redirects to `/products/<module>`.
- **AC4:** `CLAUDE.md` and story `MVP1-E0-10` are updated to describe the new order.
- **AC5:** **Two entry pages, one per audience (Nikhil's decision on PR #111).** `/products/<module>` (Market Outlook) is for market-facing visitors and is what the menu, the Products page, the vision page and the flow link to; it opens with one line for technical readers: "Building with this? Start with the Read Me →". The **Read Me** is the technical entry page: it opens with **At a glance**, a link to every Product section with one line each, and closes with **Go deeper**, a link to every Design, Interfaces and Data section. A section not written yet is still listed, marked "Coming soon". The Read Me links to these sections and never repeats their content.
- **AC6:** Technical entry points link to the Read Me (`/products/<module>/readme`): each service's README on GitHub now, and the API catalogue and the "Built on" panel (`MVP1-E0-24`) when they link to a module. Both link blocks are built from the one list of sections in `app/products/tabs.ts`, so a new section appears in them without extra work. `docs/process/DESIGN-RULES.md` and the `design-readme` skill say so.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E0-22 · Platform menu and Platform Core section — M
As a platform engineer or developer landing on any service, I want to see the shared components I have at my disposal, so I never rebuild what the platform already gives me.
- **AC1:** The site keeps four navigation items: **Home, Products, Platform, How It's Built**. Architecture is renamed **Platform** (`/architecture` redirects), with three items: **Platform Core**, **Platform Architecture** and **Apps Architecture** (`MVP1-E0-23`). Platform Core is not on the home page (Nikhil's decision on PR #87).
- **AC2:** **Platform Core** opens a catalogue of the shared components, each a submenu item: Gateway, Service template, Design system, API standards, Data standards, Agent access, Audit log, Monitoring, CI & deployment, Eval harness, Security baseline, and Site & docs template.
- **AC3:** Each card and page shows: its purpose, **what a service gets without rebuilding it**, how to use it (one short snippet), its version, its status, and the stories that build it. A component not designed yet shows "Coming Soon...".
- **AC4:** **API standards** and **Data standards** hold only the shared rules and tooling (error format, paging, idempotency, versioning, the generated OpenAPI contract and catalogue; one Neon project with a schema and role per service, the grants that stop cross-schema access, migrations, the PGlite test helper, ID, money and time conventions). They never list a service's own endpoints or tables; they link to them.
- **AC5:** Platform Core components have no Market Outlook, Monetization, GTM or Support sections: they are internal to the platform.
- **AC6:** Content is kept in a design source per component and generated with `npm run site:data`, like the module pages. `CLAUDE.md` (workflow item 5) and story `MVP1-E0-10` are updated to describe the new menu.
- **AC7:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-23 · Platform Architecture and Apps Architecture pages — S
As a hiring manager or an engineer, I want the architecture split into the platform and the apps built on it, so I can start from the whole and go down to any one service.
- **AC1:** **Platform Architecture** shows the overview from `docs/architecture/ARCHITECTURE.md`: the gateway, how services call each other, events, service identity and the key decisions. Below it, it links to the architecture of each Platform Core component and to each service's Architecture & System Design section (`/products/<service>/architecture`, `MVP1-E0-20`).
- **AC2:** **Apps Architecture** lists the apps built from the services. For DocFlow it shows the order in which it calls the services, its process record and the end-to-end sequence diagrams, and links to DocFlow's own architecture section. Later apps (for example Procure-to-Pay, Order-to-Cash) show "Coming Soon...".
- **AC3:** Diagrams are generated from text, as in `MVP1-E0-20`; nothing is drawn by hand.
- **AC4:** It works from 320 to 1920 pixels wide, in light and dark mode, and diagrams stay readable on a phone.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-24 · "Built on" panel on every service and app page — S
As a developer, I want each service's page to show which Platform Core components it uses, so I can see at a glance what it gets for free and what it built itself.
- **AC1:** Every service and app page shows a **Built on** panel listing the Platform Core components it uses, each with the version it pins and a link to that component's page.
- **AC2:** Before a service is built, the list comes from its design source; once built, from its package manifest, so the panel cannot drift from the code.
- **AC3:** Each Platform Core page shows the reverse list: which services and apps use it, and at which version.
- **AC4:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-25 · Monitoring — M
As the owner, I want to follow one request through every service and know when something is broken, so I can fix problems before a visitor reports them.
- **AC1:** The gateway gives every request an `X-Request-Id` (and a W3C `traceparent`); every service passes them on to each call and event it makes, and every log line carries them, so one request can be followed across services.
- **AC2:** Logs are structured JSON with a fixed set of fields. They never contain document contents, field values, tokens, secrets or personal data (CLAUDE.md, secure by default); a test fails the pipeline if a log call includes a field outside the allowed list.
- **AC3:** Each service reports, per endpoint: request count, error rate and p95 latency. Each service states its targets (SLOs) in its Architecture & System Design section.
- **AC4:** Nikhil is alerted when a service's `/api/health` fails, when its error rate or latency breaks its target, or when spending crosses a budget (`MVP1-E0-26`).
- **AC5:** Monitoring is part of `service-kit`, so a new service gets it without extra work. It uses **Vercel's built-in monitoring** (Observability, logs and Web Analytics), with no extra vendor (Nikhil's decision on PR #87).
- **Service:** Platform (`service-kit` and gateway)
- **API design:** No new endpoints; uses `GET /api/health` (`MVP1-E0-08`).
- **Database design:** No tables.

### MVP1-E0-26 · Security baseline, secrets and a safe live demo — M
As the owner of a public repository, I want visitors to use the real functionality while no one can see my secrets or run up my bills, and every service to meet the same security bar.
- **AC1:** A **Security baseline** page in Platform Core lists the OWASP ASVS checks every service meets, the user-data privacy rule, and the rate limits (`MVP1-E0-08`), with each service's status against them.
- **AC2:** **Secrets never touch the repository.** They live only in Vercel environment variables (marked Sensitive) and AWS. The repository has a `.env.example` per service with names only. GitHub secret scanning with push protection is on, and CI runs a secret scan on every pull request. Pull requests from forks get no secrets.
- **AC3:** **Secrets never reach a browser.** Only a service's server uses them, so visitors use the live site without seeing any key.
- **AC4:** **Environments:** local, preview and production each have their own keys. Outside providers run in test or sandbox mode for the demo (Stripe test mode, so no real money moves). Anyone who forks the repository runs it with their own keys.
- **AC5:** **Safe live demo:** per-user limits (`MVP1-E0-08`) plus a daily cap of **20 extractions per user**; the Claude API budget of **$5 a month on Opus 5.5, then $5 on Haiku 5.5, for each app** (`MVP1-E3-02` AC7; $20 a month in all with DocFlow and AutoRep, Nikhil's decision on 21 Nov 2026); bot protection on sign-up; files deleted after 30 days as decided. Nothing else costs more than Nikhil's existing subscriptions: Vercel Pro ($20 a month, with spend management set to pause rather than charge more), AWS within its $10 credit with a budget alert, Neon and Resend on free plans, Stripe in test mode (Nikhil's decisions on PR #87).
- **AC6:** The page says how each secret is rotated (client secret rotation: `MVP2-E8-12`).
- **Service:** Platform (all services) and Site (`apps/web`)
- **API design:** No new endpoints. Over a daily cap: `429 daily_limit_reached` with `Retry-After`.
- **Database design:** No new tables; daily caps are counted by the owning service.

### MVP1-E0-27 · Metrics section on every module page — M
As a hiring manager, I want to see how each module's success is measured, and how it is doing, so I can judge whether I think in outcomes.
- **AC1:** Every service and app page has a **Metrics** section in the Product group, after Requirement EPIC. It names one **north-star metric** and the few input metrics that drive it (for DocFlow, for example, the funnel: signed up → uploaded → extracted → reviewed → paid → delivered).
- **AC2:** It also shows service health (availability, error rate, p95 latency against the targets from `MVP1-E0-25`), LLM quality where it applies (from the evals, `docs/evals/EVALS.md`) and cost per unit (from Monetization).
- **AC3:** Each metric shows its target and, once the module is live, its actual value and the date. Numbers are aggregate counts only, never a user's data (Nikhil's rule; counts as decided on #81). Before launch, actual values show "Coming Soon...".
- **AC4:** The choice of metrics and targets is Nikhil's. Claude may draft them; they are marked as a proposal until he approves.
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No new endpoints in this story. Live numbers come from Monitoring (`MVP1-E0-25`) and Vercel Web Analytics; how they reach the page is an open question.
- **Database design:** No tables.

### MVP1-E0-28 · Monetization section on every module page — M
As a hiring manager, I want to see how each module would make money and what it costs to run, so I can judge the business thinking behind it.
- **AC1:** Every service and app page has a **Monetization** section, after Metrics. It shows the **pricing model** (for example per document, per API call, per seat, with or without a free tier) and the price.
- **AC2:** It shows the **unit cost**, broken down (Claude tokens, AWS, Stripe fees, Vercel), and the margin. Measured costs come from the token ledger and provider bills; anything else is marked as an estimate with its assumption.
- **AC3:** It compares the price with the public pricing of the market players named in Market Outlook, each with a source link and the date it was checked.
- **AC4:** It says plainly that the demo runs in Stripe test mode, so no real money moves.
- **AC5:** Prices are Nikhil's decision. Claude may draft a proposal; it is marked as such until he approves. A price already decided in a story (Payment) is shown, not changed.
- **AC6:** A platform service used directly, not through an app, charges on its own. For LLM Extraction, the free tier is the daily quota of jobs a person starts themselves (`MVP1-E3-09`: 3 a day); the section shows it, and the paid plan beyond it once Nikhil sets its price. Jobs an app starts are paid for through the app (DocFlow: $5.00 a document). (Added 23 Nov 2026, Nikhil.)
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-29 · GTM section on every module page — M
As a hiring manager, I want to see how each module would reach its customers, so I can judge the go-to-market thinking, not only the build.
- **AC1:** Every service and app page has a **GTM** section, after Monetization. It covers: the **target customer** (who buys and who uses it), the **positioning** against the players in Market Outlook, how developers and agents **find and adopt** it (docs, the API catalogue, MCP registries, marketplaces), and the **launch plan** and channels.
- **AC2:** It links its adoption steps to the Metrics funnel, so each GTM step has a number to watch.
- **AC3:** The positioning and launch plan are Nikhil's, written in the first person. Claude may draft research parts but never invents claims; until Nikhil writes them, they show "Coming Soon...".
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-30 · Support section on every module page — S
As a user or a developer of a module, I want to know how to get help and fix common problems myself.
- **AC1:** Every service and app page has a **Support** section, the last in the Product group. It has: an FAQ; an **error guide** listing every error code in the module's API spec with what it means and how to fix it, generated from the design source so it never drifts; a link to live status (`GET /api/health`); and how to contact the owner.
- **AC2:** It states the support level honestly: a demo, best effort, no SLA.
- **AC3:** It states the API versioning and deprecation policy (`docs/architecture/API-DESIGN.md`) and how a user asks for their data to be deleted (account deletion, `MVP1-E1`).
- **AC4:** The contact address is **support@demystifysystems.com** (Nikhil's decision on PR #87); no personal address is shown. A support request never asks for document contents in a public channel (Nikhil's privacy rule).
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

**Design skill for the four Product sections:** a skill (`design-product-business`) states how to write Metrics, Monetization, GTM and Support: sources to prefer, how to cite, what is an estimate, and what never to invent.


### MVP1-E0-31 · Costs tab on How It's Built — S
As a hiring manager, I want to see what the platform cost to build, what it costs to run, and the limits that keep it cheap, so I can judge its cost discipline.
- **AC1:** How It's Built has a fourth tab, **Costs**, the last in its menu (after Agents), at `/how-its-built/costs` (Nikhil's decision on PR #87).
- **AC2:** **Development cost:** the total from the token ledger at API rates, linking to Token Costs for the detail, and what is actually paid: Nikhil's subscriptions (Claude Pro, Vercel Pro, AWS credit). It says plainly that the ledger figure is what the tokens would cost at API rates, not what was paid.
- **AC3:** **Usage cost:** for each provider, what it bills for, what covers it and the monthly ceiling; and the cost of one extraction per model. Estimates are labelled as estimates until measured (`MVP1-E3-05`).
- **AC4:** **Constraints:** every limit that keeps the demo safe and cheap (rate limits, 20 extractions a day per user, the Claude budget and its fallback to Haiku, Stripe test mode, 30-day file retention), each with its reason and the story that sets it.
- **AC5:** The numbers live in one data file; when a decision changes in a story, the page changes in the same PR. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E0-32 · Products menu: apps and services — M
As a visitor, I want the Products menu to list the apps and the services by name, so I can open any product in one tap and find its versions on its page.
- **AC1:** The header stays Home, Products, Platform, How It's Built, and the Platform menu is unchanged. The Products menu has two lists: **Apps** (DocFlow, AutoRep, P2PFlow) and **Services** (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery). Two columns on wide screens; one list on a phone, Apps first (Nikhil's decision on PR #117, which replaced the menu by version).
- **AC2:** The menu shows no versions. An app's versions and a service's versions are independent: a V2 app can use a V1 service. Versions appear only on each app's and service's page (`MVP1-E0-33`, `E0-34`).
- **AC3:** An app or service not designed yet stays in the menu, marked "Coming soon" (P2PFlow today).
- **AC4:** Each name is defined once in code (`app/products/apps.ts`), so a rename is one edit. Phases (MVP1, MVP2) stay as they are in story IDs, epics, labels and `CLAUDE.md`.
- **AC5:** Every module keeps its address, `/products/<module>`. The earlier addresses redirect: `/products/vision` and `/products/docflow-v1` to `/products/docflow`, `/products/docflow-v2` to `/products/docflow/v2`, and the same for AutoRep and P2PFlow.
- **AC6:** The menu opens on click or tap and works with the keyboard, from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-33 · A page for each app, with its versions — M
As a visitor, I want one page per app with a tab for each version, so I can see what each version does and which service versions it is built on.
- **AC1:** Each app has a page, `/products/<app>`, with a tab per version and its own address: `/products/docflow` (V1) and `/products/docflow/v2` (Nikhil's decision on PR #117: separate addresses, so a version can be linked directly).
- **AC2:** DocFlow V1 shows the product vision content. DocFlow V2 and AutoRep V1 show an introduction, the flow and the modules in it. AutoRep V2 and both P2PFlow versions show "Coming Soon..." with one line on what will appear.
- **AC3:** Each version tab has a **Built on** table: every service it uses and **which version** of that service, each linking to that service's page at that version. The service versions are set per app version in `apps.ts`, so a V2 app can use a V1 service. A service version not decided yet shows **TBD**, the default; it is never assumed (Nikhil's decision on PR #118). DocFlow V1 and AutoRep V1 are built on V1 services; DocFlow V2's versions are TBD.
- **AC4:** The Products page (`/products`) lists the same apps and services as the menu.
- **AC5:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-34 · A page for each service, with its versions — M
As a developer, I want one page per platform service with its versions, so I can see what each version offers, which apps use it, and how it evolves.
- **AC1:** Each of the six services has a page, `/products/services/<service>`, with a tab per version that has modules: `/products/services/identity` (V1) and `/products/services/identity/v2`. A service with no V2 module yet (Upload) has only V1. A service's version is its modules' phase: MVP1 is V1, MVP2 is V2.
- **AC2:** Each version tab lists its modules, each linking to its module page, and **Used by**: the app versions that use this version of the service.
- **AC3:** The page shows the service's evolution path from ARCHITECTURE.md §8, and says in one line that a new product version keeps the same API contract (for example Identity V2 still answers on `/api/identity/v1`). The steps of the path are numbered as steps, not versions, so they are not confused with the V1 and V2 tabs.
- **AC4:** Services and Platform Core stay separate and link to each other: Services are the products a developer or an app uses; Platform Core is what they are built on.
- **AC5:** Module pages show their service and version in the header ("Identity V1"), linking to that service page.
- **AC6:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-35 · A flow for each app, highlighted on every module that takes part — M
As a visitor on a module page, I want to see every app that uses this module and where, so reuse across apps is visible.
- **AC1:** `app/products/flow.tsx` holds a flow per app, not only DocFlow's: each app's steps and which modules belong to each step. AutoRep's flow follows its PRD; P2PFlow has none until it is designed.
- **AC2:** A module page shows the flow of every app that uses the module, with the module's step highlighted in each. For example Human Review is highlighted in DocFlow and in AutoRep.
- **AC3:** A module that no app is built on yet (for example every V2 module today) shows **Used by: TBD** in place of a flow band, and so does a service version's **Used by** on its service page (Nikhil's decision on PR #118).
- **AC4:** `CLAUDE.md` (workflow item 5) says a new module must be added to a step in the flow of every app that uses it.
- **AC5:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Note (23 Nov 2026):** the bands are hidden on module pages for now (`MVP1-E0-53`); the flows stay in `app/products/flow.tsx`.

### MVP1-E0-36 · Home page cover, order and snapshot — S
As a hiring manager landing on 01scale, I want one picture of what Nikhil built across his career, then who he is and what the site is, so I understand his strengths before opening any product.
- **AC1:** The home page opens with a name strip, "Nikhil Shrivastava · Platform & AI Product Leader", and the cover titled "Apps & platforms I launched, enabled and scaled", from Nikhil's own summary graphic: **Embedded Products Platform**, **Integration Platform (iPaaS)** and **Data & AI APIs** (Nikhil's decisions on PR #119).
- **AC2:** Each area shows its apps (the app layer), the platform capabilities under them (the platform layer) and Nikhil's functional expertise, with a legend and arcs that link the expertise across areas. The areas' figures are in the numbers section (`MVP1-E0-37`), not on the cover.
- **AC3:** The order is: name strip and cover, hero headline, snapshot (three cards in one row: Who I am, Who this site is for, What this site is; wording approved by Nikhil on 22 Nov 2026), then `E0-37` to `E0-42`: numbers, brands, responsibilities, academics, recommendations, LinkedIn, contact.
- **AC4:** The cover is part of the page, not an image: readable from 320 to 1920 pixels wide, in light and dark mode. On a phone the areas stack and the arcs are hidden.
- **AC5:** All home page words and figures live in one data file, `app/home/profile.ts`. Where Nikhil's résumés differ, his answers on PR #119 decide.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-37 · In numbers — S
- **AC1:** Eight figures with a label and a source: $100M+ GTV in 18 months, $4M+ platform ARR, 300K+ partners self-integrating, +20–40% quote-to-bind, 1B+ regulated transactions a year, 6 months → 2–4 weeks product launches, 50+ engineers led, 17+ years.
- **AC2:** Four columns on a desktop, two on a phone. No count-up animation.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-38 · Companies worked for — S
- **AC1:** Three companies only: GovOS (now Neumo), TraceLink and Chubb, as logo tiles under the title "Companies worked for" (Nikhil's decisions on PR #119). Logos are the files Nikhil supplied, kept in the repository (`public/logos/`), not loaded from another site.
- **AC2:** Tapping a company shows the role and dates, then what Nikhil owned there (`MVP1-E0-39`), in the same section. No list of results: the figures are in the numbers section.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-39 · What I owned, per company — M
- **AC1:** Shown inside the open company of `MVP1-E0-38` (the two sections were merged on PR #119) as cards: **Products I owned and enabled**, **Product areas I owned**, **Commercial**, **Technical & delivery**, **Delivery mode** and **Domain knowledge**; GovOS also has **Customer management**.
- **AC2:** Each company's products are split into **Enterprise SaaS** and **Platform** (Nikhil's wording on PR #120 follow-up). GovOS: Enterprise SaaS is Tax, Search, Records, Submit Online, No Code Builder (his fictional names for BLT, CS, CR, eSub and Studio), Payments and ID Verification; Platform is Authentication, Gateway, Tenant, Notification, Audit, LLM, Reporting, Provisioning, Playground. TraceLink: Enterprise SaaS is XTT, Integrations, Network Administration, MINT, Compliance (US DSCSA and global equivalents) and EDI; Platform is B2B Messaging, Canonical Data Models, Transformations and Network Objects. Chubb: Enterprise SaaS is Instant Quote, Underwriter AI Assistant, Embeddable Insurance and Chubb Studio; Platform is APIs and MLOps. GovOS's product areas include 0→1, monetization and pricing (take rates, seat rates, subscriptions, annual billing). Commercial enablement covers the CRO, CFO, COO and CCO functions.
- **AC3:** A part that 01scale rebuilds links to its page here, marked ↗.
- **AC4:** It works with touch and keyboard, from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-40 · Academics — S
- **AC1:** Four cards with no years, each with the university's logo (files supplied by Nikhil, in `public/logos/`): New York University (M.S., Management), The George Washington University (D.Eng, Systems Engineering/AI (ABD), Nikhil's wording on PR #119), MIT (Building AI Products & Services, MIT Professional Education) and RGPV (RGTU, its English name) (B.S., Computer Science & Engineering). Certifications as chips.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-41 · What leaders say (recommendations) — S
- **AC1:** Six recommendations from LinkedIn, as on Nikhil's other site: the quote, the recommender's role and company, and "via LinkedIn". No names and no photos.
- **AC2:** Cards, all visible (three columns on a desktop, one on a phone), not an auto-scrolling carousel.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-42 · LinkedIn and contact — S
- **AC1:** A LinkedIn card with Nikhil's headline, his published articles, and links to his profile and articles. No embedded feed, so no LinkedIn scripts or cookies on the site.
- **AC2:** Contact is a LinkedIn message: a "Message me on LinkedIn" button that opens his profile. No form and no phone number.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E0-43 · Platform Architecture diagram: apps in one row, and what the services run on — S
As a visitor on Platform Architecture, I want the diagram to show every business app at a glance and what the platform runs on, so the whole stack is visible in one picture.
- **AC1:** The business apps (DocFlow, AutoRep, P2PFlow, Order-to-Cash) sit in one row, as smaller cards, from tablet width up; two per row on a phone. The label reads "Business apps / Enterprise SaaS" (Nikhil's request, 22 Nov 2026).
- **AC2:** Below the platform services, one card, **IaaS & PaaS**, shows what they run on: Vercel (hosting and functions), AWS (S3 storage, Lambda, Cognito) and Neon (Postgres), from the decisions in ARCHITECTURE.md.
- **AC3:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E0-44 · Product names and versions in folders, documents and story IDs — L
As the owner, I want every product's documents and stories named by product and version, in the same structure as the website, so anyone can tell which product and version a file or story belongs to (Nikhil's decisions, 22 and 28 Nov 2026). This story applies the naming conventions of `MVP1-E0-55` to the repository and to GitHub; the rules themselves live there.
- **AC1:** Documents follow `MVP1-E0-55` AC5: one folder per product version, with `PRD.md`, `EPICS.md`, `DECISIONS.md` and the product's design documents. DocFlow's design documents move up to `docs/apps/docflow/v1/` (specific to DocFlow); the gateway and service-kit design documents move down to `docs/platform/core/<component>/v1/` (generic); every service's design documents move to `docs/services/<service>/v1/`.
- **AC2:** Today's documents are moved into that structure, by product as decided by Nikhil on 28 Nov 2026:
  - `MVP1-PRD.md` and `MVP2-PRD.md` are DocFlow's PRDs (V1 and V2) and move whole; `AUTOREP-PRD.md` and `AUTOREP-EPICS.md` move to `docs/apps/autorep/v1/`.
  - The 01scale, Core and Services PRDs are new. Claude drafts them only from what already exists (`ARCHITECTURE.md`, `scripts/site/platform_core.py`, the stories, CLAUDE.md), invents nothing, marks them as drafts, and Nikhil reviews them in the PR. PRDs refer downward only (`MVP1-E0-55` AC6).
  - `MVP1-EPICS.md` and `MVP2-EPICS.md` are split by each story's product: the site's own stories to 01scale; the foundation, repository structure, naming, design skills and cost tooling to Core (E0-12, E0-13, E0-44, E0-55, E8-02 to E8-09, E8-12 to E8-18); the pages that show them to 01scale (E0-17, E0-31, E0-45 to E0-47, E0-54, E8-01, E8-10, E8-11); the eval harness (E0-04) to the Extraction service; route protection (E1-06) to Core; the services' stories to Services; DocFlow's to DocFlow.
  - The decision logs move by entry: MVP1-E0's gateway and events entries to Core, its Products-menu entries to 01scale; MVP1-E1 and MVP1-E5 to Services; MVP1-E8 to Core; AUTOREP-E1 to AutoRep.
  - Content is not changed, only moved, except where this story says otherwise.
- **AC3:** Story IDs follow `MVP1-E0-55` AC4, keeping the epic and story numbers. The full old → new mapping is written once, by the rename script, to `docs/process/id-map.json`. Every story issue is retitled, its body gains "Previously `MVP1-E1-02`", and its labels move from `mvp1`/`epic:E#` to the product, version and epic (`MVP1-E0-55` AC7). Merged pull requests, commit messages, dated reviews and frozen roadmap versions keep the old IDs: history is not rewritten. Short references such as "E8-02" in current documents are written out in full under the new IDs, so they cannot be confused with the V2 epics that reuse the numbers E8 to E16.
- **AC4:** Every rename is a move (`git mv`), so history follows the file. Website addresses do not change (`/products/docflow`, `/products/docflow/v2`; decided on PR #118); any repository link that changes is updated in the same PR, and a check finds no broken link.
- **AC5:** Everything that names a path or an ID is updated in the same PR:
  - `CLAUDE.md`: "Where things live", "Issue IDs" (an epic issue first, then its stories as sub-issues), the workflow steps that name paths (4, 6, 8) and "Current status";
  - `docs/process/DESIGN-RULES.md`, `docs/process/STATUS.md` and the skills in `.claude/skills/`;
  - the generators and checks: `scripts/site/build_products.py`, `render.py`, the `*_design.py` files, `platform_core.py`, `review_architecture.py` and `check_schema.mjs`;
  - token costs: the story keys in `docs/process/token-ledger.json`, `docs/process/token-classes.json`, `docs/process/cost-model.json`, `scripts/costs/` and `TOKEN-COSTS.md`; the scripts that read frozen roadmap data translate it through `docs/process/id-map.json`;
  - the site's links to GitHub documents (`app/products/sections.tsx`, `apps.ts`, the app pages), its Requirement EPIC section and `app/apis/endpoints.ts`;
  - story references in `ARCHITECTURE.md`, `API-DESIGN.md`, `DATABASE-DESIGN.md`, `EVALS.md`, the PRDs, decision logs and `README.md`.
- **AC6:** `npm run site:data`, `npm run schema:check`, `npm run costs` and the build pass, and the site shows the same content as before, except: the eval harness moves from the Platform Core page to the Extraction service page (Nikhil, 28 Nov 2026), and the Token Costs table has a row per new epic. Roadmap v1 to v6 stay frozen with the old IDs (v6 frozen in its own commit first); roadmap v7 (`MVP1-E8-18`) uses the new IDs.
- **AC7 · Two-level GitHub issues (Nikhil, 28 Nov 2026):** every epic has one issue under the new naming (for example `[DOCFLOW-V1-E5] <epic title>`) with the epic's goal and scope, and each of its story issues is attached as a GitHub sub-issue. The 16 existing epic issues (#5 to #12, #194, #209 to #214, #241) are retitled and reused; new epic issues are created only where an epic is split between products. An epic issue is closed when all its stories are closed. V2 and AutoRep get no epic issues while their stories have none (AutoRep's stories stay in the file only, per CLAUDE.md, unless Nikhil says otherwise).
- **AC8 · Go-live and business epics (Nikhil, 28 Nov 2026):** every customer-facing product (DocFlow, AutoRep, SVC for developers) has its own go-live, operations and business-readiness epics; CORE and 01scale have none. Today's E9 to E16 were written for the DocFlow launch and move unchanged to `DOCFLOW-V1-E9` to `E16`. Writing those epics for SVC and AutoRep is `MVP1-E9-15` (#261), which becomes `SVC-V1-E9-01` under a new `SVC-V1-E9` epic issue and is added to the epics file; it is not written in this story.
- **AC9 · Agent access split (Nikhil, 28 Nov 2026):** `MVP1-E0-06` holds two layers. The API keys (created, listed and revoked in Identity, stored as hashes in `identity.api_keys`, endpoints `/api/identity/v1/api-keys`) become a new Identity story, `SVC-V1-E1-10`; `CORE-V1-E0-06` keeps the gateway accepting keys with scopes, the audit entries and the MCP server in every service.
- **Estimate (28 Nov 2026, recounted before the work):** about 40M tokens, mostly re-read context, about **$25–45** at Claude Opus 5.5 API prices ($4/$20 per million in and out, $0.20 cache reads). Basis: 3,010 full ID references in 202 current files plus 305 short references in 35 files (about 5,300 more in frozen roadmap versions and the dated review stay unchanged; about 850 in generated files are regenerated), 258 document path references in 103 files and 92 files moved, all changed by script (about $8–15); 180 GitHub issues (164 stories, 16 epics): each story issue read, updated and attached as a sub-issue, 16 epic issues retitled, 9 epic issues and 2 story issues (`MVP1-E0-55`, `SVC-V1-E1-10`) created, about 530 calls batched about 20 a step (about $10–18); checks and fixes (about $6–12). The 22 Nov estimate (2,359 references in 174 files, 148 paths, 85 issues, $12–25) is replaced. Measured afterwards with `npm run costs`.
- **Service:** Platform Core (repository structure and naming); docs, design tooling, the site's data and GitHub issues
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-45 · Total tokens so far on the Token Costs tab — S
As a hiring manager, I want to see how many tokens 01scale has used so far beside what they cost, so I can judge the scale of the work, not only its price (Nikhil's request, 22 Nov 2026).
- **AC1:** The row of totals on the Token Costs tab reads Total so far (the cost) first, then **Total tokens so far**, then Build, Rework, Scaffolding and Token yield across stories (order set by Nikhil on PR #138).
- **AC2:** The figure is every token of every recorded request, scaffolding included and cache re-reads included, the same total as `TOKEN-COSTS.md`. It comes from `app/how-its-built/costs.ts` (`totals.tokens`, generated by `npm run costs`), never typed into the page, and is shown in millions (for example 555.6M).
- **AC3:** The row works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-46 · Expensive Mistakes tab: lessons with their measured cost — M
As a hiring manager, I want to read the mistakes Nikhil paid for, what each cost and what he does differently now, so I can judge how he learns, not only what he built (Nikhil's request, 22 Nov 2026).
- **AC1:** How It's Built has a sixth tab, **Expensive Mistakes**, at `/how-its-built/expensive-mistakes`, in the tab bar and the header menu. The name was chosen over "Lessons Learned" for being catchy and honest.
- **AC2:** The tab has two sections: **In this project**, with a card per mistake (title, cost, one line, link), and **From my career**, showing "Coming Soon..." until Nikhil writes them. Career lessons are never drafted without him.
- **AC3:** Each mistake has its own article at `/how-its-built/expensive-mistakes/<slug>`, no longer than one A4 page, with four parts: What happened, What it cost, Why it happened, What I do now, plus links to the evidence.
- **AC4:** The first four articles, from this project's ledger: *Designed before the split* (redoing every story's API and database design for separate services), *Built before the words were final* (home page wording settled on the live page), *The cold-cache tax* (requests after a break of more than an hour) and *Merged too soon* (#119 and #120 merged before their last commits).
- **AC5:** Every cost in an article comes from `app/how-its-built/costs.ts` (`mistakes`, worked out by `npm run costs` from `docs/process/token-ledger.json`), never typed into the page.
- **AC6:** The tab and articles work from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-47 · Payments lessons on the Expensive Mistakes tab — S
As a hiring manager, I want to read what Nikhil learned the hard way in the domains he led, in his own published words, so I can judge his judgement from real work before 01scale (Nikhil's request, 22 Nov 2026).
- **AC1:** The Expensive Mistakes tab has a third section, **Payments**, after **From my career**. Everything about payments goes under that one heading, with no "Lessons Learned" layer above it (Nikhil, PR #142); a later domain gets its own heading the same way.
- **AC2:** Under Payments, one card for the LinkedIn article *Beyond the Happy Path: 10 Lessons from Building Embedded Payments in Vertical SaaS* (title, "LinkedIn · 3 Nov 2026", link) opens `/how-its-built/expensive-mistakes/beyond-the-happy-path`.
- **AC3:** The page shows the article verbatim from one Markdown file, `content/articles/beyond-the-happy-path.md`, rendered at build time; the text is Nikhil's and is never edited, summarized or drafted. Until the file has text, the page shows "Coming Soon...". Only formatting is added: the section and lesson titles become headings, bullets become lists, "What to do:" is bold and each source's title links to it; the LinkedIn byline is left out because the page shows the title and source. Three wording fixes were approved by Nikhil on PR #142: NACHA in capitals throughout, "Stripe Connect and Worldpay for Platforms," for the hashtags in Lesson 1, and "day one" for "day-1".
- **AC4:** The page says "Originally published on LinkedIn, 3 Nov 2026" with a link to the original post, defined once with the article in `app/how-its-built/articles.ts`.
- **AC5:** The section and page work from 320 to 1920 pixels wide, in light and dark mode.
- **AC6:** Each section of the article (every `##` heading in the Markdown) folds under its heading and starts closed; the introduction always shows (Nikhil, PR #142).
- **AC7:** Text on every page of the site runs the full width of the screen on every device, like grids and tables: no reading-width caps on paragraphs, notes, lists or lead text (Nikhil, PR #142).
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-48 · App pages with the module side menu — M
As a visitor, I want an app's page to have the same side menu as a module page, so I can find its overview, design, interfaces and data in the same places everywhere (Nikhil's decisions, 22 Nov 2026: Option A).
- **AC1:** DocFlow V1 and AutoRep V1 show the module page's side menu: the same four groups (Product, Design, Interfaces, Data) and fifteen sections, plus two sections only apps have: **Overview**, first under Product, and **Built On**, second under Design.
- **AC2:** Overview is the landing page. Today's app content moves into the menu, unchanged: Overview holds what the app is and why (DocFlow: what the product is, why I am building it, the end product, what each step adds over time; AutoRep: its diagram, summary and documents); User Journey holds the flow; Built On holds why platform components (DocFlow), the modules in the flow and the service versions it is built on.
- **AC3:** PRD Reference and Requirement EPIC link to the app's PRD and stories (DocFlow: the MVP1 PRD and the stories DocFlow owns; AutoRep: its PRD and epics). Every other section shows "Coming Soon..." until it is designed; no content is invented.
- **AC4:** Addresses: `/products/<app>` is V1's Overview, `/products/<app>/<section>` a V1 section, `/products/<app>/v2` V2. Every current address still works. The version tabs stay above the menu.
- **AC5:** DocFlow V2, AutoRep V2 and the apps not designed yet (P2PFlow) stay as one "Coming Soon..." page with their Built On table, until they are designed. Service pages are out of scope.
- **AC6:** The pages work from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-49 · Section menu on phones, and Previous / Next — S
As a visitor on a phone, I want to reach any section of a module or app page without swiping along a long row, and to read on to the next section, so the pages are as easy to use as on a desktop (Nikhil's decision, 22 Nov 2026: Option A with Previous / Next).
- **AC1:** Below desktop width, module and app pages show one **Sections** button instead of the row of sections. It shows the current group and section, stays in view under the header, and opens the whole list grouped under its four headings, so any section is two taps away with no sideways swiping. It closes on the page it opens.
- **AC2:** It works without JavaScript (an HTML `details` element), by keyboard, with a visible focus, and the list scrolls inside itself when it is taller than the screen.
- **AC3:** At desktop width the side menu is unchanged.
- **AC4:** Every section ends with **Previous** and **Next** links to the sections before and after it, in menu order; the first has no Previous and the last no Next.
- **AC5:** Module and app pages share one menu component, so they cannot drift apart. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-50 · One Overview for every app — M
As a visitor, I want every app's Overview to answer the same questions in the same order and look the same, so I can compare DocFlow, AutoRep and the apps that follow without learning a new page each time (Nikhil's request, 23 Nov 2026).
- **AC1:** Every designed app version's Overview (`/products/<app>`) is built from one shared component and shows these sections, in this order and with these headings:
  1. **The problem**: what goes wrong today and for whom, in two or three sentences.
  2. **Who it is for**: the primary persona and, if there is one, the secondary persona, each on its own card (name, role, what they need, what they distrust).
  3. **What the product is**: what the app does, in plain words, end to end.
  4. **High-level design**: the app's design diagram inside a card that can be opened and closed, **closed by default** (an HTML `details` element, so it works without JavaScript and by keyboard). Closed, it shows its title and one line on what it contains.
  5. **What each step adds over time**: every step of the app's flow, with what it does in V1 and what it adds in V2.
  6. **What the end product will be**: one card for V1 and one for V2, about this app only. Nothing about the platform, other apps or later versions (the DocFlow "Later" card goes; platform reuse stays in Built On and on the Platform pages). The V1 card ends with one **Not in V1** line: the PRD's non-goals for this app (Nikhil's decision, 23 Nov 2026).
- **AC2:** "Why I am building this" is removed from DocFlow's Overview and is not part of the template.
- **AC3:** A **Try it** callout sits above section 1 on every app. With a clickable prototype it links to it (DocFlow today); without one it says "Coming Soon..." and what will be there (AutoRep until demo mode exists, `AUTOREP-E6-01`) (Nikhil's decision, 23 Nov 2026).
- **AC4:** Each app supplies only data (problem, personas, what it is, diagram, steps, V1 and V2 cards), in one file per app; the component decides layout and order. A section whose content is not written yet shows "Coming Soon..."; nothing is invented. Content comes from the app's PRD (Problem, Users, Scope, Release plan; for DocFlow `docs/prd/MVP1-PRD.md` and `MVP2-PRD.md`, for AutoRep `docs/prd/AUTOREP-PRD.md`), and Nikhil approves the wording before the page is built.
- **AC5:** DocFlow V1 and AutoRep V1 both move to the template. AutoRep's existing diagram (`AUTOREP-E6-03`) moves into section 4, closed by default. AutoRep's links to its PRD, stories and decisions move out of the Overview to PRD Reference and Requirement EPIC.
- **AC6:** Every future app uses the template; CLAUDE.md says so. A new app cannot get a side-menu Overview any other way.
- **AC7:** It works from 320 to 1920 pixels wide, in light and dark mode; on a phone the persona and version cards stack.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E0-51 · DocFlow high-level design diagram — S
As a visitor opening DocFlow, I want one picture of how it works, like AutoRep's, so I understand the steps, the services behind them and what it runs on before reading the details.
- **AC1:** DocFlow V1's Overview shows the diagram in the High-level design card (`MVP1-E0-50`, section 4), closed by default, laid out like AutoRep's (`AUTOREP-E6-03`): a title and the steps (the seven steps of its flow in `app/products/flow.tsx`: Sign in → Upload → Extract → Review → Results → Pay → Deliver); **Inputs**, **DocFlow's orchestration** and **Outputs** side by side; then **Data & infrastructure**, **Platform services used** and the **End-to-end flow**.
- **AC2:** Its content follows `docs/prd/MVP1-PRD.md` and `docs/architecture/ARCHITECTURE.md`: inputs are the user's invoice (PDF or image) and the test account; DocFlow holds only the order of the steps and its process record; low-confidence fields go to Human Review; payment is Stripe Checkout in test mode; outputs are JSON and CSV by download and email; it runs on Vercel with Neon Postgres (a schema per service), private S3 and the Claude API inside Extraction. Each platform service names its version and links to its page.
- **AC3:** The orchestration shows both branches after extraction: every field confident, straight to the locked preview; some fields low-confidence, to Human Review first.
- **AC4:** It is part of the page, not an image, and shares its building blocks with AutoRep's diagram, so the two look the same. It is readable from 320 to 1920 pixels wide, in light and dark mode; on a phone the columns stack.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

---

### MVP1-E0-52 · Design system page shows the components — S
As a hiring manager, I want the Design system page under Platform Core to show the components, not only describe them, so I can see the shared design at a glance and reach every service's components from one place.
- **AC1:** Platform › Platform Core › Design system (`/platform/core/design-system`) shows `@01scale/ui-core`'s base components live, in their states (button variants and loading, input with hint and error, select, checkbox, card, badges in each tone, alert in each tone, progress bar, skeleton, spinner, tabs, a dialog opened by a button, a toast shown by a button), from the package itself, in light and dark mode, with the package's version.
- **AC2:** A **Service components** list has a card per service package (`ui-identity`, `ui-upload`, `ui-extraction`, `ui-review`, `ui-payment`, `ui-delivery`) and DocFlow's page sections, each with its version, its number of components and a link to its module's UI Components gallery (`/products/<module>/ui-components`). The service galleries are not copied onto this page: each component keeps one gallery.
- **AC3:** Versions and component counts are read from the packages and the design data, never typed by hand, so the page cannot go stale.
- **AC4:** Works from 320 to 1920 pixels wide, in light and dark mode; keyboard reachable; nothing opens by itself.
- **Service:** Site (`apps/web`); Platform Core content in `scripts/site/platform_core.py`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#182). The page shows `@01scale/ui-core`'s base components live with a Light / Dark / My system switch (ui-core 0.1.2 lets `data-theme` theme one part of a page), then a card per service package and DocFlow's page sections with version, component count and gallery links, read from `package.json` and the design data.**

### MVP1-E0-53 · Hide the app flow bands on module pages — S
As a visitor on a module page, I want to reach the module's content straight away, not scroll past a flow band per app, because where the module sits is already clear from its name and the app pages (Nikhil's request, 23 Nov 2026).
- **AC1:** No module page (`/products/<module>`, every service, V1 and V2) shows the "Where this component sits in the flow" bands from `MVP1-E0-35`, nor the "Used by: TBD" band, on any screen size (phone, tablet, laptop, desktop).
- **AC2:** The bands are hidden, not deleted: one switch in the module page turns them back on, and `appsUsing` and `Flow` stay in `app/products/flow.tsx`. App pages keep their flow, and each service page (`/products/services/<service>`) keeps its **Used by** list, "TBD" included (Nikhil, 23 Nov 2026).
- **AC3:** Nothing else on module pages changes: hero, section menu and sections render as before, from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#186). `SHOW_FLOW_BANDS = false` in the module page hides both bands; app pages keep their flow.**

### MVP1-E0-54 · Roadmap tab on How It's Built — M
As a hiring manager, I want to see what is left to build and in what order, with the reasons, so I can judge how the work is planned by dependency, size and value, not only what is done.
- **AC1:** How It's Built has a **Roadmap** tab (`/how-its-built/roadmap`), in the menu and tabs in `app/how-its-built/tabs.ts`, after Total Cost. CLAUDE.md (step 5) and the README name seven tabs in the same PR.
- **AC2:** It shows the waves of the main path (Foundation, Identity and app shell, Upload, Extraction, Review, Outputs and payment, Delivery), then the side tracks and Later, each with its stories in order, their size, person-days, value and why it is there, as in `docs/process/ROADMAP.md`. Each story links to its GitHub issue.
- **AC3:** The page is generated from `docs/process/ROADMAP.md` and the sizes and status in the epics files by a script, never typed by hand: a story marked built shows as done, and the totals (stories, person-days, per wave and overall) are worked out, so the page cannot drift from the docs.
- **AC4:** It names the critical path (E0-07, then the waves in order) and the biggest risks, and says the dependencies come from the stories and the build order in CLAUDE.md.
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode; on a phone the waves stack as cards; keyboard reachable.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#188). `npm run roadmap` (`scripts/site/roadmap.py`, now `roadmap:v1` and `scripts/site/roadmap_v1.py`) reads ROADMAP.md (now `docs/process/roadmap/v1/`), the epics files and the done list in `docs/process/cost-model.json` into `app/how-its-built/roadmap.ts`, and stops if a day count typed in ROADMAP.md does not match the sizes. Issue numbers come from GitHub when online and are kept from the last run when offline.**

### MVP1-E0-55 · Naming conventions: products, versions, IDs, documents and issues — S
As the owner, I want one written set of naming rules for every product, version, story, document and GitHub issue, so everything else in 01scale is built on the same names and anyone can tell where a file or story belongs (Nikhil, 28 Nov 2026). This is a platform requirement: it lives in Platform Core, and every other product follows it.
- **AC1 · Products.** Each product has one prefix, in capitals: `01SCALE` (the portfolio site, 01scale.com), `CORE` (Platform Core: what the services are built on), `SVC` (the platform services, as one release), `DOCFLOW` and `AUTOREP` (the apps). A new app gets its own prefix when its PRD is written.
- **AC2 · Layers: generic goes down, specific goes up.** Work that more than one product could use belongs to the lowest layer it is generic for (CORE, then SVC); work specific to one app or to the site belongs to that product. Repository structure, naming conventions, design skills and cost tooling are generic and belong to CORE; the pages that show them on 01scale.com belong to 01SCALE. A capability stays with the product that needs it (for example the eval harness with Extraction) until a second product needs it, and only then moves down.
- **AC3 · Versions.** Each product has its own versions, `V1`, `V2`, …. The phases MVP1 and MVP2 are no longer part of any ID: MVP1 work is V1 of its product and MVP2 work is V2. An app version names the service and core versions it is built on.
- **AC4 · IDs.** An epic is `<PRODUCT>-V<N>-E<epic>` and a story is `<PRODUCT>-V<N>-E<epic>-<NN>`, for example `CORE-V1-E0-07`, `SVC-V1-E1-02`, `DOCFLOW-V1-E5-01`, `AUTOREP-V1-E2-03`, `01SCALE-V1-E0-14`. Epic and story numbers are kept when work moves between products and are never reused. Story number `00` in every epic is reserved for that epic's product-only "PRD and epic" story (MVP1-E8-18). Every story keeps one ID and one issue; phases (product, engineering) are never in the ID.
- **AC5 · Documents.** Each product version has one folder holding fixed file names: `PRD.md`, `EPICS.md`, `DECISIONS.md`, and the product's design documents beside them.
  ```
  docs/01scale/v1/                  the portfolio site
  docs/platform/core/v1/            Platform Core (+ gateway/, service-kit/ design documents)
  docs/services/v1/                 all platform services, one release
  docs/services/<service>/v1/       each service's design documents (versioned per service)
  docs/apps/docflow/v1/  …/v2/      DocFlow (+ its design documents)
  docs/apps/autorep/v1/             AutoRep
  ```
  Architecture, process, evals and infrastructure documents belong to no single product and stay where they are.
- **AC6 · PRDs refer downward only.** There are five PRDs: 01scale, Core, Services, DocFlow and AutoRep. The Services PRD may refer to the Core PRD; the DocFlow and AutoRep PRDs may refer to the Services or Core PRD; no PRD repeats what a lower one says, and none refers upward.
- **AC7 · GitHub issues, two levels.** Every epic has one issue, titled `[<EPIC-ID>] <epic title>`, holding the epic's goal and scope; each of its stories has one issue, titled `[<STORY-ID>] <story title>`, attached as a GitHub sub-issue of the epic issue. The epic issue is created first. It is closed when all its stories are closed. Labels: `product:<01scale|core|svc|docflow|autorep>`, the version (`v1`), `epic:<EPIC-ID>`, plus `service:<name>` and `llm` where they apply; epic issues also carry `epic`. AutoRep keeps its stories in its file only, with no issues, unless Nikhil says otherwise.
- **AC8 · History is not rewritten.** Merged pull requests, commit messages, dated reviews and frozen roadmap versions keep the IDs they were written with. One map file, `docs/process/id-map.json` (old ID → new ID), links them to today's IDs, and the scripts that read frozen data use it.
- **AC9 · Where the rules live.** These rules are written once, in the Core PRD, and CLAUDE.md ("Issue IDs", "Where things live") points to them; skills and scripts follow them. A change to a rule is a change to this story first.
- **Service:** Platform Core (docs and process); applied to the repository by `MVP1-E0-44`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: written 28 Nov 2026, for Nikhil's review before `MVP1-E0-44` applies it.**

## E1 · Accounts with AWS Cognito (MVP1 "a")
**Goal:** users can create and manage an account securely, through OIDC so the provider can be swapped in MVP2.

### MVP1-E1-01 · Cognito user pool setup — S
- **AC1:** The user pool uses email as the username, requires a verified email and has a password policy of at least 12 characters with a mix of character types.
- **AC2:** Managed login is enabled and branded with the 01scale name, using an app client with the authorization code flow + PKCE and callback/logout URLs for production and localhost.
- **AC3:** The configuration is documented in `docs/infra/cognito.md`, with screenshots or CLI commands, so it can be rebuilt.
- **Service:** Identity
- **API design:** No endpoints; infrastructure only.
- **Database design:** No schema change.

### MVP1-E1-02 · Sign up with email verification — M
As a new user, I want to sign up with my email and password so I can use DocFlow.
- **AC1:** Given I'm signed out, when I choose "Sign up", then I'm taken to Cognito managed login's sign-up screen.
- **AC2:** Given I submit a valid email and password, when Cognito sends a verification code and I enter it, then I land on `/documents` signed in.
- **AC3:** Given I haven't verified my email, then I can't reach any protected page.
- **AC4:** On the first sign-in, a `users` row is created with `cognito_sub` and email, and `auth.signup` is audited.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/login` (public) — Start sign-in or sign-up: redirects to the identity provider (OIDC + PKCE). Query `mode=signin|signup`, `return_to` (same-origin path only) → `302` to Cognito managed login. Stores `state`, `nonce` and the PKCE verifier in a short-lived HttpOnly cookie.
  - Sign-up shares the callback in E1-03.
- **Database design:** `identity.users` (id, cognito_sub unique, email unique (case-insensitive), email_verified_at, is_admin boolean default false, created_at).

### MVP1-E1-03 · Sign in and sign out — M
- **AC1:** Sign-in uses the OIDC authorization code flow with PKCE and `state`/`nonce` checks via `openid-client`; a mismatch is rejected.
- **AC2:** After sign-in, the app creates its own session cookie (HttpOnly, Secure, SameSite=Lax). Cognito tokens stay on the server and never reach browser JavaScript.
- **AC3:** Sign-out clears the app session and calls Cognito's logout endpoint, so the next sign-in shows the login form.
- **AC4:** `auth.signin` and `auth.signout` are audited.
- **AC5:** A registered service or app can sign in as itself with a client secret, and a service allowed to act for users can exchange its token for a 5-minute token for one user, carrying `act` (decision on #24, `docs/decisions/MVP1-E1.md`). Delegated tokens never carry Identity scopes.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/callback` (public) — OIDC redirect target: exchanges the code and creates the session. Query `code`, `state` → `302` to `return_to` with the session cookie set. Errors: `400` on `state`/`nonce` mismatch or unverified email.
  - `POST /api/identity/v1/auth/logout` (signed in) — End the current session and sign out of the identity provider. → `200 {logout_url}` (the client follows it to clear the provider session).
  - `GET /api/identity/v1/session` (signed in) — Who am I: the current session and user, or 401. → `200 {user: {id, email}, session: {expires_at}, auth: "session"|"api_key", scopes[]}`. Errors: `401`.
  - `POST /api/identity/v1/token` (service) — Exchange a session cookie or API key for a short-lived access token (called by the gateway). → `200 {access_token, expires_in: 300}`. The token is a signed JWT with `sub`, `scopes`, `is_admin`, `aud` and `auth` (`session`, `api_key`, `service` or `delegated`). Also: `grant_type: client_credentials` (`client_id`, `client_secret`) → a service token with `app`; and `grant_type: urn:ietf:params:oauth:grant-type:token-exchange` with a service token and `on_behalf_of` → a delegated token with `act`. Errors: `401`, `403 delegation_not_allowed`, `404 user_not_found`.
  - `GET /api/identity/v1/jwks` (public) — The public keys services use to verify access tokens. → `200` JWKS. Cacheable; keys rotate with overlap so old tokens stay valid until they expire.
- **Database design:** `identity.sessions` (id, user_id → users, token_hash unique, created_at, expires_at, revoked_at). `identity.signing_keys` (kid, public_jwk, private_key_encrypted, created_at, retired_at) for access tokens. The cookie holds a random token; only its SHA-256 hash is stored. Cognito tokens are not stored. `identity.service_clients` (id, secret_hash unique, scopes, act_scopes, created_at, rotated_at, revoked_at): registered services and apps, added only by migrations.

### MVP1-E1-04 · Forgot and reset password — S
- **AC1:** Given I choose "Forgot password", when I enter my email, then Cognito sends a reset code. The page says the same thing whether or not the account exists.
- **AC2:** Given a valid code and a new password that meets the policy, then I can sign in with the new password, and my old app sessions are invalidated.
- **Service:** Identity
- **API design:** No endpoint of ours: Cognito managed login hosts the forgot-password screens. On the next `GET /api/identity/v1/auth/callback`, sessions created before the token's `auth_time` are revoked.
- **Database design:** No schema change; sets `identity.sessions.revoked_at`.

### MVP1-E1-05 · Account page — M
As a user, I want to see and manage my account.
- **AC1:** `/account` shows my email, when I joined, how many documents I've processed and my orders.
- **AC2:** "Change password" goes through Cognito's flow, and I come back to `/account` with a success message.
- **AC3:** "Delete account" requires typing `DELETE`. It then deletes the Cognito user, my S3 objects and my database rows (orders are kept, anonymized, for records) and signs me out. `auth.account_deleted` is audited.
- **Service:** Identity; the account page is composed by the DocFlow app
- **API design:**
  - `GET /api/identity/v1/me` (signed in) — My account: email and joined date. → `200 {id, email, created_at}`.
  - `POST /api/identity/v1/me/password-change` (signed in) — Start a password change through the identity provider. → `200 {redirect_url}`; the provider returns the user to `/account?password_changed=1`. Session only.
  - `DELETE /api/identity/v1/me` (signed in) — Delete my account. Every service then deletes that user's data. Body `{confirm: "DELETE"}` → `202`, session cleared. Emits `identity.user.deleted`; each service deletes or anonymizes its own rows. Session only. Errors: `422`.
  - `GET /api/identity/v1/users/{userId}` (service only, scope `identity:users.read`) — A user's verified email, for a service that writes to them (Delivery, `MVP1-E7-03`). → `200 {id, email}`. Errors: `404 user_not_found`, including for a deleted user. Added on PR #70.
  - `GET /api/docflow/v1/stats` (signed in) — My DocFlow totals for the account page. → `200 {documents_processed}`.
  - The account page is composed by the app: it reads `GET /api/identity/v1/me`, `GET /api/docflow/v1/stats` and `GET /api/payment/v1/orders`.
- **Database design:** No new tables. Identity deletes the user's rows and emits `identity.user.deleted`; each service deletes its rows for that `owner_id`. Payment keeps orders with `owner_id` set to null.

### MVP1-E1-06 · Route protection — S
- **AC1:** Middleware redirects signed-out users from `/documents`, `/review`, `/pay`, `/success` and `/account` to sign-in, and returns them to the page they asked for afterwards.
- **AC2:** The gateway returns 401 without a valid session or API key. Each service verifies the access token itself and returns 404 (not 403) for other users' resources, so IDs can't be probed.
- **Service:** Gateway and service template
- **API design:** No new endpoints. The gateway turns a session cookie or API key into an access token (`POST /api/identity/v1/token`) and forwards it. Every service verifies the token itself against `GET /api/identity/v1/jwks`, returns `401` without one and `404` for other users' resources.
- **Database design:** No schema change. Every query on a user-owned table filters by `owner_id` in the data-access layer, not in the route.

### MVP1-E1-07 · Branded sign-in page and address — S
**Status: pending.** Not needed for the first working login; build after `MVP1-E1-03`.
As a visitor, I want the sign-in page to look like 01scale and live on a 01scale address, so I trust it with my password.
- **AC1:** The Cognito managed login pages show the 01scale name, logo and brand blue `#0b00bf`, in light and dark mode, on phone and desktop.
- **AC2:** The sign-in page is served from `https://auth.01scale.com` with a valid certificate (AWS Certificate Manager in `us-east-1`, plus the DNS records for 01scale.com). The `amazoncognito.com` address is no longer shown to users.
- **AC3:** Verification and password-reset emails come from a 01scale sender address through Amazon SES, with 01scale wording, and pass SPF and DKIM. The 50-emails-a-day limit of the default sender no longer applies.
- **AC4:** The change is configuration only: `COGNITO_DOMAIN` is updated and no Identity code or API contract changes. Sign-in, sign-out and password reset are re-tested end to end.
- **AC5:** `docs/infra/cognito.md` is updated with the steps so the setup can be rebuilt.
- **Service:** Identity
- **API design:** No new endpoints and no contract change. The `Location` returned by `GET /api/identity/v1/auth/login` and the `logout_url` from `POST /api/identity/v1/auth/logout` now point at `auth.01scale.com`.
- **Database design:** No schema change.

### MVP1-E1-08 · Sign in with Google — M
**Status: pending.** Not in the first version of login; build after `MVP1-E1-03`.
As a user, I want to sign in with my Google account so I don't need another password.
- **AC1:** The sign-in page shows "Continue with Google". Choosing it signs me in through Google and returns me to the page I asked for.
- **AC2:** Google is added as an identity provider on the Cognito user pool, using an OAuth client from a Google Cloud project with the scopes `openid`, `email` and `profile`. Google's client secret is stored only in AWS.
- **AC3:** One person is one user: when Google reports a verified email that matches an existing 01scale user, I am signed in to that same user and keep my documents. An unverified Google email is refused.
- **AC4:** A first-time Google user gets a new 01scale user without a separate email verification step, because Google has already verified the email.
- **AC5:** `auth.signup` and `auth.signin` audit events record `provider: google`.
- **AC6:** No other service or app changes: sessions, access tokens and `GET /session` are identical whichever way the user signed in.
- **AC7:** The Google Cloud and Cognito steps are added to `docs/infra/cognito.md`.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/login` (public) — gains an optional query parameter `provider=google`, which sends the browser straight to Google instead of showing the sign-in page first. Any other value returns `422 invalid_provider`. Omitted means the sign-in page, as today.
  - `GET /api/identity/v1/auth/callback` is unchanged for callers. Internally it now accepts ID tokens for federated users and applies the linking rule in AC3.
- **Database design:** `identity.user_logins` (id, user_id → users on delete cascade, provider `cognito|google`, subject, created_at; unique (`provider`, `subject`)). Cognito gives a federated user a different ID from the same person's password account, so one user can now have several logins. Sign-in looks up `user_logins` by provider and subject; if none matches, it links by verified email or creates a user. `identity.users.cognito_sub` is migrated into `user_logins` and dropped.

---

### MVP1-E1-09 · Account screens as UI components (`ui-identity`) — S
As the owner, I want the account page's screens built as Identity's UI components, so any app can offer account management without building it again.
- **AC1:** `AccountDetails`, `PasswordChangeButton`, `DeleteAccountDialog` and `ApiKeysManager` are built as designed in `docs/services/identity/account/UI-COMPONENTS.md`. `ApiKeysManager` shows a new key's secret once, with Copy, and never again. `DeleteAccountDialog` asks the person to type DELETE.
- **AC2:** Each component is built in `packages/ui-identity` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (MVP1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** Identity (`packages/ui-identity`); parent stories `MVP1-E1-05` (account page) and `MVP1-E0-06` (API keys)
- **API design:** No new endpoints. Uses those of `MVP1-E1-05` and `MVP1-E0-06`.
- **Database design:** No tables.

**Status: built (#164), 23 Nov 2026,** in `ui-identity` 0.3.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when MVP1-E0-19 AC5 marked these components "Designed, not built yet".

## E2 · Document upload to S3 (MVP1 "b")
**Goal:** files go from the browser straight to a private S3 bucket, safely.

### MVP1-E2-01 · S3 bucket and IAM — S
- **AC1:** The bucket has Block Public Access on, encryption on (SSE-S3), versioning off and a lifecycle rule that deletes objects after 30 days.
- **AC2:** CORS allows PUT and GET only from `https://01scale.com` and localhost.
- **AC3:** The app's IAM credentials allow only `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` and `s3:HeadObject` on this bucket, documented in `docs/infra/s3.md`.
- **Service:** Upload
- **API design:** No endpoints; infrastructure only.
- **Database design:** No schema change.

### MVP1-E2-02 · Presigned upload URL — M
- **AC1:** `POST /api/upload/v1/files` with `{file_name, mime, size}` returns a presigned PUT URL valid for 5 minutes, with key `users/{userId}/{fileId}/original.{ext}`.
- **AC2:** Requests for file types other than PDF/PNG/JPG, or over 10 MB, are rejected with a clear message before any URL is issued.
- **AC3:** A file record is created with status `pending_upload`.
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files` (signed in) — Create a file record and get a presigned upload URL. Body `{file_name, mime, size, accept?: {mimes[], max_bytes, max_pages}}` → `201 {file, upload: {url, method: "PUT", headers, expires_at}}`. Supports `Idempotency-Key`. Errors: `415` wrong type, `413` too large, `422`.
  - `GET /api/upload/v1/files/{fileId}` (signed in) — Get one file's details and status. → `200 {file: {id, file_name, mime, size_bytes, pages, status}}`. Errors: `404` (also for other users' files).
  - `DELETE /api/upload/v1/files/{fileId}` (signed in) — Delete a file and its stored object. → `204`.
  - `POST /api/docflow/v1/documents` (signed in) — Start the DocFlow process for one invoice: creates the document and its upload. Body `{file_name, mime, size}` → `201 {document, upload}`. Calls Upload `POST /files` with DocFlow's limits (PDF/PNG/JPG, 10 MB, 10 pages). Supports `Idempotency-Key`.
- **Database design:** `upload.files` (id, owner_id, s3_key, file_name, mime, size_bytes, pages, accept jsonb, status `pending_upload|ready|rejected|deleted`, rejection_reason, created_at). DocFlow: inserts `docflow.documents` with `file_id`.

### MVP1-E2-03 · Upload confirmation and checks — S
- **AC1:** `POST /api/upload/v1/files/{fileId}/complete` confirms the object exists (HeadObject) and its size matches.
- **AC2:** The file's first bytes are checked to confirm the real type. A mismatch, or a PDF over 10 pages, marks the file `rejected` and deletes the object.
- **AC3:** If it passes, the file's status becomes `ready` and `file.uploaded` is audited. In DocFlow, the app then queues extraction (E3).
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files/{fileId}/complete` (signed in) — Confirm the upload; the service verifies the stored file. → `200 {file}` with status `ready` or `rejected` (+ `rejection_reason`). Idempotent. Errors: `404`, `409` if the object is missing or the size differs.
  - `GET /api/upload/v1/files/{fileId}/download-url` (signed in) — A short-lived link to read the file. Query `filename?`, `disposition=inline|attachment` → `200 {url, expires_at}` (presigned GET, 5 minutes).
  - `POST /api/docflow/v1/documents/{documentId}/upload-complete` (signed in) — Confirm the upload and start extraction. → `200 {document}`. Calls Upload `complete`, then Extraction `POST /jobs`. Idempotent. Errors: `409` if the file was rejected.
- **Database design:** No new tables; sets `upload.files.status`, `pages`, `rejection_reason` and `docflow.documents.status`, `job_id`.

### MVP1-E2-04 · Upload page UI — M
As Priya, I want to drag and drop or pick a file on my phone and see progress.
- **AC1:** Drag and drop on desktop and the file picker on mobile both work, including the camera option on phones.
- **AC2:** A progress bar shows upload percentage. On failure I see a retry button and a plain-language error.
- **AC3:** Once the file is uploaded and checked, the upload screen shows its preview (Upload's `FilePreview` component) while extraction starts in the background; "Continue" takes me to the document's extraction page, which shows the same preview beside the fields (Nikhil's decision on PR #65).
- **Note:** Uploaded files are deleted after 30 days. The person is not told beforehand (Nikhil's decision on #64).
- **Note:** Each upload is its own file. Pages of one invoice uploaded separately, for example several photos, are separate files and separate documents (Nikhil's decision on #64).
- **Service:** Upload (UI component), used by the DocFlow app
- **API design:** No new endpoints. The Upload UI component calls `POST /files`, PUTs the file to S3 and calls `complete`. Inside DocFlow it is pointed at DocFlow's `POST /documents` and `upload-complete` instead.
- **Database design:** No schema change.

### MVP1-E2-05 · Documents list — S
- **AC1:** `/documents` lists my documents with name, date, status chip (Uploaded / Extracting / Needs review / Ready to pay / Paid) and a link to the next action.
- **AC2:** Empty state: "Upload your first invoice", with a sample invoice a hiring manager can use.
- **Service:** DocFlow app, plus Upload
- **API design:**
  - `GET /api/upload/v1/files` (signed in) — List my files. Query `status`, `cursor`, `limit` → `200 {data: [File], next_cursor}`.
  - `GET /api/docflow/v1/documents` (signed in) — List my DocFlow documents with status and the next action. Query `status`, `cursor`, `limit` → `200 {data: [Document], next_cursor}`. `Document = {id, file_name, status, next_action: extract|review|results|pay|download, file_id, job_id?, review_task_id?, order_id?}`.
  - `GET /api/docflow/v1/documents/{documentId}` (signed in) — Get one DocFlow document and the IDs of its parts in each service. → `200 {document}`. Errors: `404`.
- **Database design:** No schema change; indexes `docflow.documents(owner_id, created_at desc)` and `upload.files(owner_id, created_at desc)` for cursor pagination.

---

## E3 · Extraction with Claude (MVP1 "c") — `llm`
**Goal:** accurate structured data, with confidence and evidence for every field.

### MVP1-E3-01 · Extraction job lifecycle — M
- **AC1:** A job moves through `queued → processing → extracted | failed`. Each change is stored and visible through `GET /api/extraction/v1/jobs/{jobId}`.
- **AC2:** Temporary failures (rate limit, timeout, overload) retry up to 2 times with backoff; after that the job is `failed` with a user-friendly message and a "Retry" button.
- **AC3:** Jobs are idempotent: calling extract twice for the same document doesn't create two jobs or bill twice.
- **Service:** LLM Extraction; composed by the DocFlow app
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — Start an extraction job for a file. Safe to call twice. Body `{file_id, schema: "invoice-v1", reference?}` → `202 {job}`; returns the existing job if one is active for that file and schema. Emits `extraction.job.completed|failed`. Errors: `404` unknown file, `422` unknown schema.
  - `GET /api/extraction/v1/jobs/{jobId}` (signed in) — Extraction job status, for polling. → `200 {job: {id, status: queued|processing|extracted|failed, steps[], error_message?, retryable}}`. Sends `Retry-After: 2` while running.
  - `POST /api/docflow/v1/documents/{documentId}/retry-extraction` (signed in) — Retry a failed extraction for a document. → `202 {document}`. Errors: `409` unless the last job failed.
- **Database design:** `extraction.jobs` (id, owner_id, file_id, schema, reference, status `queued|processing|extracted|failed`, attempt, error_code, error_message, started_at, finished_at, created_at). Partial unique index on `(file_id, schema)` where status in (`queued`, `processing`) makes a second active job impossible.

### MVP1-E3-02 · Claude extraction call — L
- **AC1:** The document (PDF or image) is sent to Claude as a document or image input along with the versioned prompt `prompts/extract-invoice/v1.md`.
- **AC2:** The output is forced into the invoice v1 schema (PRD §9) with a tool/JSON schema. Every field includes `value`, `confidence`, `source_page` and `source_quote`.
- **AC3:** The model ID and prompt version are read from configuration and saved on the job.
- **AC4:** The response is validated with zod. A schema failure triggers one repair attempt and then fails the job; invalid JSON is never stored.
- **AC5:** Scanned PDFs and photos are in scope. Before extraction, the job reads each page's text: the PDF's text layer, or OCR by Claude when there is none or the file is an image. If no text is found, the job fails with `no_text_found` and the person sees "No text found" (Nikhil's decision on #34).
- **AC6:** The default model is `claude-opus-5-5` (Nikhil's decision on #34).
- **AC7:** **Demo budget (Nikhil's decision on PR #87):** each calendar month (UTC), jobs use `claude-opus-5-5` until $5 of Opus cost is used, then `claude-haiku-5-5` until $5 of Haiku cost is used. When both are used, a new job is refused with `503 demo_budget_reached` and `Retry-After` set to the start of next month. Spend is the sum of `cost_usd` on the month's jobs, per model and **per app**, found from each job's `reference` prefix: every app has its own budget of this size (Nikhil's decision, 21 Nov 2026), and AutoRep counts its own (`AUTOREP-E6-02`). The hard backstop is outside the code: prepaid API credit with auto-reload off and a $20 monthly spend limit on the Anthropic workspace (DocFlow's $10 and AutoRep's $10), so the bill can never exceed $20. Moving the budget into one platform component is `MVP2-E15-02`.
- **AC8:** The eval report covers both models. If Haiku scores below a threshold, it still runs: confidence routing sends more fields to human review, and the Costs page says so.
- **Evals:** EXT-1 schema validity, EXT-2 header field accuracy, EXT-3 line item F1, EXT-4 hallucination rate, EXT-7 latency, EXT-8 cost (see `EVALS.md`).
- **Service:** LLM Extraction
- **API design:**
  - `GET /api/extraction/v1/jobs/{jobId}/fields` (signed in) — The extracted fields with value, confidence and evidence. Query `flagged=true` → `200 {data: [Field]}`; `Field = {id, name, line_index?, value, confidence, model_confidence, source_page, source_quote, flagged, flag_reasons[]}`.
  - Extraction itself has no endpoint: it runs inside the job started in E3-01. The job reads the file through Upload `GET /files/{fileId}/download-url` with a delegated token for the owner (decision on #24).
- **Database design:** `extraction.jobs` adds model, prompt_version. `extraction.fields` (id, job_id → jobs, name, line_index null, value jsonb, model_confidence numeric(3,2), source_page, source_quote, created_at); unique `(job_id, name, line_index)`. These rows are the model's output and are never edited; human changes live in Review.

### MVP1-E3-03 · Rule checks and final confidence — M
- **AC1:** The arithmetic, date, currency, required-field and source-quote checks (PRD §10) run on every extraction.
- **AC2:** Final confidence = the lower of model confidence and rule result (a failed check sets 0.3). Fields under the threshold (default 0.85) or failing a check are marked `flagged`.
- **AC3:** Each flagged field stores the reason ("Total ≠ subtotal + tax", "Quote not found in document").
- **AC4:** Unit tests cover every rule check, including rounding and missing-tax cases.
- **AC5:** The source-quote check runs for scans and photos too, against the OCR text (decision on #35).
- **Evals:** EXT-5 routing recall, EXT-6 flag rate.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/validations` (signed in) — Run the rule checks for a schema on a set of values. Body `{schema, values, job_id?}` → `200 {passed, checks: [{name, passed, fields[], message}]}`. Used after extraction and again on corrected data.
- **Database design:** `extraction.fields` adds confidence numeric(3,2), flagged boolean, flag_reasons text[]. Index `extraction.fields(job_id) where flagged`. `extraction.page_texts` (job_id → jobs, page, source `text_layer|ocr`, text, created_at): each page's text, for the quote check; deleted with the job.

### MVP1-E3-04 · Extraction page — M
- **AC1:** While processing, the page shows status steps and polls every 2 seconds, without a full-page reload.
- **AC2:** When done, the document preview (rendered PDF page or image, Upload's `FilePreview` component, decided on #36) is on the left and the fields on the right, with confidence badges (green ≥ 0.85, amber 0.6–0.85, red < 0.6) and flagged fields highlighted.
- **AC3:** Tapping a field shows its source quote and page. On desktop, the preview jumps to that page.
- **AC4:** A "Review N flagged fields" button goes to E4. If nothing is flagged, "Continue to results" goes to E5.
- **AC5:** The page says which model read the document. When it was Claude Haiku 5.5, it shows: "This month's demo budget for Claude Opus 5.5 is used, so this document was read by Claude Haiku 5.5, a faster, lower-cost model. More fields may be flagged for your review." When both budgets are used, the upload step shows: "Demo capacity for this month is used up. Extraction is back on <date>." (Nikhil's decision on PR #87).
- **Service:** LLM Extraction (UI component), used by the DocFlow app
- **API design:** No new endpoints. The component polls `GET /jobs/{jobId}`, reads `GET /jobs/{jobId}/fields`, and shows the file through Upload `download-url`.
- **Database design:** No schema change.

### MVP1-E3-05 · Cost and latency logging — S
- **AC1:** Each job stores tokens in and out, estimated cost in USD and duration.
- **AC2:** An admin-only page `/admin/jobs` shows the last 100 jobs with these numbers and the failure rate.
- **Service:** LLM Extraction
- **API design:**
  - `GET /api/extraction/v1/admin/jobs` (admin) — Last 100 jobs with tokens, cost, duration and failure rate. → `200 {data: [Job], summary: {failure_rate, avg_cost_usd, p95_duration_ms}}`. Errors: `404` for non-admins.
- **AC3:** The admin page also shows this month's spend per model against its $5 budget (`MVP1-E3-02` AC7).
- **Database design:** `extraction.jobs` adds tokens_in, tokens_out, cost_usd numeric(10,6), duration_ms.

### MVP1-E3-06 · Ask questions about my documents (RAG) — L
As a user, I want to ask a question in plain language across my processed invoices, such as "How much did I pay Acme Supplies in October?", and get an answer that shows the invoices it came from.
- **AC1:** When an extraction finishes, the document's page text (`extraction.page_texts`) is split into passages, turned into embeddings and added to the owner's own index. Deleting a document or the account deletes its passages.
- **AC2:** A question retrieves the most relevant passages **only from the caller's own documents** (the owner filter is part of the search itself, never applied afterwards), and Claude answers using only those passages.
- **AC3:** Every statement in the answer cites its document, page and quote. Each quote is checked against the retrieved text, as the extraction quote check does; a statement whose quote is not found is removed. If nothing relevant is found, the answer says so instead of guessing.
- **AC4:** The question box can be limited to chosen documents. The answer shows its citations as links that open the document at the cited page, using Upload's `FilePreview`.
- **AC5:** Evals RAG-1 to RAG-4 (`docs/evals/EVALS.md`) meet their thresholds on the synthetic dataset before release. Model, prompt version, tokens, cost and time are recorded per question, like extraction jobs.
- **AC6:** Asking counts towards the limit of 10 requests a minute that change something; agents can ask through the MCP tool `extraction.askDocuments`, within the same limits.
- **Evals:** RAG-1 retrieval recall, RAG-2 faithfulness, RAG-3 refusal on unanswerable questions, RAG-4 latency and cost (see `EVALS.md`).
- **Service:** LLM Extraction (index and answers); DocFlow composes the "Ask" box on `/documents`
- **API design:**
  - `POST /api/extraction/v1/questions` (signed in) — Answer a question from my documents, with citations. Body `{question, file_ids?}` → `200 {answer, citations: [{file_id, page, quote}], found: boolean, model, prompt_version}`. Errors: `422 validation_failed`, `429 rate_limited`.
- **Database design:** `extraction.passages` (id, job_id → jobs on delete cascade, owner_id, page, text, embedding `vector`, created_at); an approximate-nearest-neighbour index on `embedding` (pgvector, HNSW) and an index on `owner_id`. `extraction.questions` (id, owner_id, model, prompt_version, tokens_in, tokens_out, cost_usd, duration_ms, found, created_at): no question or answer text is stored.
- **Open questions:** Claude has no embeddings model, so a second provider is needed: Voyage AI (the embeddings provider Anthropic recommends) is my suggestion, against OpenAI or an open-source model run by the service. Neon supports pgvector, and PGlite has it for tests.

---

### MVP1-E3-07 · Jobs table for the admin as a UI component (`ui-extraction`) — S
As the owner, I want the admin's jobs table built as Extraction's UI component, so I can watch cost, speed and failures in any app.
- **AC1:** `JobsTable` is built as designed in `docs/services/extraction/UI-COMPONENTS.md`: the last jobs with model, prompt version, pages, tokens, cost, time and outcome, with the failure rate, average cost and slowest time on top. To anyone who is not an admin it shows "Not found", as the API answers.
- **AC2:** Each component is built in `packages/ui-extraction` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (MVP1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** LLM Extraction (`packages/ui-extraction`); parent story `MVP1-E3-05`
- **API design:** No new endpoints. Uses `GET /api/extraction/v1/admin/jobs` (`MVP1-E3-05`).
- **Database design:** No tables.

**Status: built (#165), 23 Nov 2026,** in `ui-extraction` 0.3.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when MVP1-E0-19 AC5 marked this component "Designed, not built yet".

### MVP1-E3-08 · Hold a job's fields for the app that started it — S
As an app (DocFlow), I want to hold an extraction's results until my own condition is met, so a person cannot read them around my paywall, while Extraction stays app-agnostic.
- **AC1:** `POST /api/extraction/v1/jobs` accepts `hold: true` only with a delegated token; the acting app in its `act` claim becomes the job's `held_by`. With a person's own token or an API key it answers `422 hold_requires_app`.
- **AC2:** While a job is held, `GET /jobs/{jobId}/fields` with the owner's own token or API key returns only the flagged fields, whatever `flagged` says, with `held: true` and `fields_hidden`; the holding app, with a delegated token naming it in `act`, gets every field. `GET /jobs/{jobId}` shows `held_by` and `released_at`.
- **AC3:** `POST /jobs/{jobId}/release` lets only the holder release the job (`403 not_holder` for anyone else, `409 not_held` for a job never held); it is safe to repeat, and records `job.released` in the audit log. After release, the owner reads every field.
- **AC4:** Extraction never learns why a job is held. Tests cover owner, holder, other app and released reads.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — adds body `hold?: boolean` (delegated token only). Errors add `422 hold_requires_app`.
  - `GET /api/extraction/v1/jobs/{jobId}/fields` (signed in) — while held, flagged fields only for the owner, with `held`, `fields_hidden`.
  - `POST /api/extraction/v1/jobs/{jobId}/release` (service: delegated token of the holder) — Release held results. → `200 {job}`. Errors: `403 not_holder`, `404 job_not_found`, `409 not_held`. No MCP tool: no agent releases for a person.
- **Database design:** `extraction.jobs` adds `held_by` text null (like `service:docflow`, set only at creation) and `released_at` timestamptz null (only when `held_by` is set).

**Status: designed (#177), 23 Nov 2026 (Nikhil's decision; `docs/decisions/MVP1-E5.md`).**

### MVP1-E3-09 · A free daily quota for jobs a person starts — S
As the owner, I want a person who calls Extraction directly, not through an app, to get a small free allowance, so the hold on an app's results (`MVP1-E3-08`) cannot be sidestepped for free by running their own job, and our Claude spend stays capped, while Extraction stays usable by people and their agents.
- **AC1:** A job started with a person's own token or API key counts toward their free daily quota: 3 a day by default (`EXTRACTION_DIRECT_DAILY_QUOTA`), reset at 00:00 UTC. A job an app starts with a delegated token counts toward the app, not the person. Returning a job that is already running, and a job that fails for a temporary reason, do not count.
- **AC2:** Past the quota, `POST /jobs` answers `429 quota_exceeded`, with `Retry-After` until 00:00 UTC and a message saying how many were used and when more open. The gateway's rate limit (10 changes a minute) still applies on top.
- **AC3:** `GET /api/extraction/v1/usage` shows today's `direct_jobs_used`, `direct_jobs_limit`, `resets_at` and `plan` (`free`), and is an MCP tool (`getUsage`), so an agent can check before it starts a job.
- **AC4:** The quota is counted from `started_by` and `created_at` when a job is created, so retrying or reconnecting cannot dodge it. Tests cover a person's own jobs, an app's jobs for them, a temporary failure, and the reset.
- **AC5:** Until Extraction has a paid plan (`MVP1-E0-28` AC6), the quota is the limit.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — counts toward the quota when started by the person. Errors add `429 quota_exceeded`.
  - `GET /api/extraction/v1/usage` (signed in) — Today's free jobs. → `200 {date, direct_jobs_used, direct_jobs_limit, resets_at, plan}`. MCP tool `getUsage`.
- **Database design:** `extraction.jobs` adds `started_by` text not null default `'person'` (`person`, or the app from the delegated token's `act` claim, like `service:docflow`). The existing index on (`owner_id`, `created_at`) serves the count.

**Status: designed (#181), 23 Nov 2026 (Nikhil's decision; `docs/decisions/MVP1-E5.md`).**

### MVP1-E3-10 · Spike: LLM extraction options (AWS, Claude, Microsoft) — M
As the owner, I want to compare the ways to extract structured data from invoices before building on one, so the choice of Claude for Extraction is measured, not assumed (Nikhil, PR #189).
- **AC1:** A timeboxed spike (8 days at most) runs the same synthetic invoice set (`evals/datasets/invoices/dev`, no real user documents) through three options: **AWS** (Textract AnalyzeExpense, and a Claude model on Bedrock), **Claude** through the Anthropic API with the structured output planned in `MVP1-E3-02`, and **Microsoft** (Azure AI Document Intelligence, prebuilt invoice model).
- **AC2:** It compares field accuracy against ground truth, per-field confidence, cost per document, latency, data-handling terms (retention, training, region) and how each fits the Extraction contract, using the metrics in `docs/evals/EVALS.md`.
- **AC3:** The result is a decision record in `docs/decisions/MVP1-E3.md`: options, measurements, recommendation and what would change it. Nikhil makes the decision; `MVP1-E3-02` is built on it.
- **AC4:** Spike code stays out of the services (a `spikes/` folder or a branch), and no keys or documents are committed.
- **Service:** Extraction (spike)
- **API design:** No endpoints. The spike checks the options against the Extraction API already designed; any change to it is proposed in `MVP1-E3-02`.
- **Database design:** No tables.

## E4 · Human review of low-confidence fields (MVP1 "d")
**Goal:** a person checks only what the system is unsure about, quickly, with evidence beside each field.

### MVP1-E4-01 · Review queue — M
- **AC1:** `/documents/{id}/review` lists flagged fields first, ordered by lowest confidence, each with its reason, current value and source quote.
- **AC2:** A counter shows "N of M resolved". Unflagged fields are available under "Show all fields".
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — Create a review task from a set of fields. Body `{reference, fields: [{name, line_index?, value, confidence, source_page, source_quote, flagged, flag_reasons[]}]}` → `201 {task}`. Supports `Idempotency-Key`.
  - `GET /api/review/v1/tasks/{taskId}` (signed in) — The review queue: flagged fields first, lowest confidence first. Query `all=true` → `200 {task: {id, status, resolved, total, can_complete}, fields: [Field]}`.
- **Database design:** `review.tasks` (id, owner_id, reference, status `open|completed`, checks_overridden boolean, completed_at, completed_by, created_at). `review.fields` (id, task_id → tasks, kind `extracted`, name, line_index null, original_value jsonb, value jsonb, confidence, source_page, source_quote, flagged, flag_reasons text[], status `pending|accepted|edited|not_present`, updated_by, updated_at). Review holds its own copy of the fields, so it never reads Extraction's tables.

### MVP1-E4-02 · Accept, edit or mark not present — M
- **AC1:** Per field, I can accept, edit (with input checks: dates, numbers, currency code) or mark "Not on document".
- **AC2:** Every change stores the original value, the new value, who changed it and when, and audits `review.field_updated`.
- **AC3:** On desktop: Enter accepts, E edits, ↓ moves to the next field. On mobile: large tap targets.
- **AC4:** Fields can still be corrected after the review is completed, including after payment; each change is recorded the same way, and the latest values are the final document (Nikhil's decision on #45).
- **Service:** Human Review
- **API design:**
  - `PATCH /api/review/v1/tasks/{taskId}/fields/{fieldId}` (signed in) — Accept, edit or mark a field as not on the document. Body `{action: accept|edit|not_present, value?}` → `200 {field}`. Errors: `422` invalid date, number or currency. Allowed after completion (decision on #45).
- **Database design:** `review.field_changes` (id, field_id → fields, old_value jsonb, new_value jsonb, action, source `review|chat`, changed_by, created_at) keeps the full history so any change can be traced or undone.

### MVP1-E4-03 · Complete review — S
- **AC1:** "Complete review" stays disabled until every flagged field is resolved.
- **AC2:** On completion, the rule checks run again on the corrected data. If any still fail, I see which ones and can either fix them or confirm "Values are correct as on the document".
- **AC3:** The document status becomes `reviewed`, and I'm taken to results (E5).
- **Service:** Human Review; composed by the DocFlow app
- **API design:**
  - `POST /api/review/v1/tasks/{taskId}/complete` (signed in) — Complete the task once every flagged field is resolved. Body `{checks_overridden?: boolean}` → `200 {task, final_values}`. Emits `review.task.completed`. Errors: `409` with `unresolved_fields[]`.
  - `POST /api/docflow/v1/documents/{documentId}/complete-review` (signed in) — Finish review for a document: re-checks the corrected data and completes the Review task; results are built on demand afterwards (ARCHITECTURE.md §12.8). Body `{confirm_failed_checks?: boolean}` → `200 {document}`. Calls Extraction `POST /validations`, then Review `complete`. Errors: `409` with `unresolved_fields[]` or `failed_checks[]`.
- **Database design:** Sets `review.tasks.status`, `completed_at`, `completed_by`, `checks_overridden` and `docflow.documents.status`.

### MVP1-E4-04 · Corrections feed the eval set — S
- **AC1:** Each human correction is saved as a candidate eval case (document reference, field, model value, human value) in `eval_candidates`.
- **AC2:** Approved corrections stay in Review's database; they are never exported to files or to the repository (Nikhil's decision on #41: the repository is public and one user's data must never be seen by another). Reports built from them show aggregates only, never values. Evals that test new prompts use only the synthetic and licensed datasets in `evals/`.
- **Service:** Human Review
- **API design:**
  - `GET /api/review/v1/admin/eval-candidates` (admin) — Human corrections waiting for approval as eval cases. Query `status`, `cursor` → `200 {data: [EvalCandidate], next_cursor}`.
  - `GET /api/review/v1/admin/accuracy` (admin) — How often people correct each field, as counts and rates only, seen by the admin alone (every count shown as it is, decided on #81). Query `since`, `source` → `200 {since, totals, fields[]}`. Replaces the export of corrections (decision on #41).
- **Database design:** `review.eval_candidates` (id, task_id, reference, field_name, model_value jsonb, human_value jsonb, status `candidate|approved|rejected`, created_at). `task_id` references `review.tasks` with delete cascade, so candidates are deleted with the task and the account (decision on #41).

---

### MVP1-E4-05 · Eval candidates and accuracy for the admin as UI components (`ui-review`) — S
As the owner, I want the admin's eval-candidate and accuracy screens built as Review's UI components, so I can approve real model mistakes as eval cases and see how accurate the fields are, inside the app.
- **AC1:** `EvalCandidatesTable` (corrections with both values, Approve and Reject) and `AccuracyReport` (per field, how often people corrected it and how well flagging caught it, as numbers only) are built as designed in `docs/services/review/UI-COMPONENTS.md`. Neither exports or copies user data (Nikhil's privacy rule; decision on #41).
- **AC2:** Each component is built in `packages/ui-review` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (MVP1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** Human Review (`packages/ui-review`); parent story `MVP1-E4-04`
- **API design:** No new endpoints. Uses `GET` and `PATCH /api/review/v1/admin/eval-candidates` and `GET /api/review/v1/admin/accuracy` (`MVP1-E4-04`).
- **Database design:** No tables.

**Status: built (#166), 23 Nov 2026,** in `ui-review` 0.2.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when MVP1-E0-19 AC5 marked these components "Designed, not built yet".

### MVP1-E4-06 · Hold a review task's fields for the app that started it — S
As an app (DocFlow), I want the person to review only the flagged fields until my own condition is met, so the values read with high confidence cannot be read around my paywall.
- **AC1:** `POST /api/review/v1/tasks` accepts `hold: true` only with a delegated token; the acting app in `act` becomes `held_by`. Otherwise `422 hold_requires_app`.
- **AC2:** While a task is held, `GET /tasks/{taskId}` with the owner's own token or API key returns only the flagged fields, even with `all=true`, with `held: true` and `fields_hidden`; the holder gets every field. The owner may decide only flagged fields: an unflagged one answers `404 field_not_found`.
- **AC3:** `POST /tasks/{taskId}/release` lets only the holder release the task (`403 not_holder`, `409 not_held`); safe to repeat; records `review.task_released`. After release, the owner sees and corrects every field (Nikhil's decision on #45 still holds).
- **AC4:** Review never learns why a task is held. Review's UI components work unchanged: `ReviewQueue` shows what the API returns, and an app may also hide its "Show all fields" toggle with `allowShowAll`.
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — adds body `hold?: boolean` (delegated token only). Errors add `422 hold_requires_app`.
  - `GET /api/review/v1/tasks/{taskId}` and `PATCH …/fields/{fieldId}` (signed in) — while held, flagged fields only for the owner.
  - `POST /api/review/v1/tasks/{taskId}/release` (service: delegated token of the holder) — Release held fields. → `200 {task}`. Errors: `403 not_holder`, `404 task_not_found`, `409 not_held`. No MCP tool.
- **Database design:** `review.tasks` adds `held_by` text null and `released_at` timestamptz null (only when `held_by` is set).

**Status: designed (#178), 23 Nov 2026 (Nikhil's decision; `docs/decisions/MVP1-E5.md`).**

## E5 · JSON review, metadata and CSV (MVP1 "e")
**Goal:** clean, trustworthy outputs the user can preview before paying.

### MVP1-E5-01 · Final JSON with metadata — M
- **AC1:** The JSON has `data` (the invoice v1 schema with final values) and `metadata`: `document_id`, `file_name`, `pages`, `model`, `prompt_version`, `extracted_at`, `reviewed_at`, `reviewed_by`, `fields_flagged`, `fields_corrected`, and per-field `confidence` and `corrected` flags.
- **AC2:** The output is validated against a published JSON Schema in `schemas/invoice-v1.json`.
- **AC3:** The JSON preview has syntax highlighting and folding, and works on mobile.
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/documents/{documentId}/outputs` (signed in) — Results status: whether download is unlocked and whether the current values pass every check. → `200 {locked, formats: ["json", "csv"], checks: {passed, failed[]}, last_changed_at}`.
  - `GET /api/docflow/v1/documents/{documentId}/outputs/{format}/preview` (signed in) — Preview the JSON or CSV on screen. `format = json|csv` → `200` with `application/json` (`{data, metadata}`) or `text/csv`, sent `Content-Disposition: inline`. Before payment, four fields only, with `preview: {limited, fields_hidden, line_items_hidden}` (`MVP1-E5-03`).
- **Database design:** No new tables; the JSON is built from the review task's final values and the job's metadata, both read through their APIs.

### MVP1-E5-02 · CSV export — S
- **AC1:** One row per line item, with invoice-level columns repeated on each row; the header order is documented.
- **AC2:** Quoting follows RFC 4180, with UTF-8 encoding and a BOM so Excel opens it correctly.
- **AC3:** Cells starting with `=`, `+`, `-`, `@`, tab or carriage return are prefixed with `'` (CSV injection protection), with a unit test.
- **AC4:** An invoice with no line items gives one row with empty line columns.
- **Service:** DocFlow app
- **API design:** Served by `GET …/outputs/csv/preview` and `…/download` (E5-01, E5-03).
- **Database design:** No schema change.

### MVP1-E5-03 · Locked preview — S
- **AC1:** Before payment, I can see a short preview of both outputs on screen: four fields (vendor, invoice number, date and total) and how many more fields and line items unlock after payment. Download buttons show "Pay to download". After payment I see everything. (Changed 22 Nov 2026, Nikhil: a full preview gave the results away before payment.)
- **AC3:** The preview limit is enforced on the server, like the download lock, so the full results cannot be read through the API before payment.
- **AC4:** Before payment, DocFlow's screens list only the flagged fields: after extraction, in the review and in the results page's Edit values. The fields read with high confidence stay hidden, with a line saying how many unlock after payment (Nikhil, 22 Nov 2026). The services enforce it too, through the hold in `MVP1-E5-05`.
- **AC2:** The download endpoints return 402 until the order is paid, enforced on the server.
- **Service:** DocFlow app
- **API design:**
  - `GET /api/docflow/v1/documents/{documentId}/outputs/{format}/download` (signed in) — Download an output, built from Review's latest values. Locked until the order is paid. → `200` with the file as an attachment (`{document}-result.{format}`, `Cache-Control: no-store`). Errors: `402 payment_required`, `409 outputs_not_ready`.
- **Database design:** No schema change; entitlement = the Payment order referenced by `docflow.documents.order_id` has status `paid`.

### MVP1-E5-04 · Build outputs on demand — S
- **AC1:** `result.json` and `result.csv` are never stored. Every preview and download builds them from Review's latest values and Extraction's metadata, so they always reflect the final document (Nikhil's decision on #45, ARCHITECTURE.md §12.8).
- **AC2:** The person can correct values on the results page, before or after paying. Corrections are saved in Review with their history, the checks re-run, and the next preview or download shows them. No new payment is asked for.
- **Service:** DocFlow app (values from Human Review, metadata from LLM Extraction)
- **API design:** No new endpoints. Uses `GET …/outputs`, `…/preview` and `…/download` (E5-01, E5-03), which read Review `GET /tasks/{taskId}?all=true` and Extraction `GET /jobs/{jobId}`; corrections use Review `PATCH /tasks/{taskId}/fields/{fieldId}` through Review's component.
- **Database design:** No tables: nothing is stored. The final values stay in `review.fields`, kept until the user deletes their account.

---

### MVP1-E5-05 · DocFlow holds results until payment — S
As the owner, I want the full results unreadable through any API until the person has paid, so the preview is the only thing given away (API first: preview, then payment, then full data).
- **AC1:** DocFlow starts every extraction job and review task with `hold: true` and a delegated token for the owner (`act: service:docflow`), so DocFlow is the holder (`MVP1-E3-08`, `MVP1-E4-06`).
- **AC2:** DocFlow reads results as the holder, with a delegated token, for the preview, the checks and the downloads; before payment its own API still returns only the four-field preview (`MVP1-E5-03` AC3).
- **AC3:** On `payment.order.paid`, DocFlow releases the job and the task (each safe to repeat), then sets the document `paid` and asks Delivery for the email. If a release fails, the event is retried; the person is not blocked, because downloads are built by DocFlow as the holder.
- **AC4:** A test shows that, before payment, the owner's own token gets only the flagged fields from Extraction and Review, and four fields from DocFlow; after payment, every field everywhere.
- **Service:** DocFlow app
- **API design:** No new endpoints. Uses Extraction `POST /jobs` with `hold`, `POST /jobs/{jobId}/release`, Review `POST /tasks` with `hold` and `POST /tasks/{taskId}/release`. Changes which token each step uses (see `docs/services/docflow/README.md`).
- **Database design:** No tables. The hold lives in Extraction and Review.

**Status: designed (#179), 23 Nov 2026 (Nikhil's decision; `docs/decisions/MVP1-E5.md`).**

## E6 · Payment (MVP1 "f")
**Goal:** a reliable, secure one-time payment per document.

### MVP1-E6-01 · Checkout session — M
- **AC1:** "Pay $5.00" creates a Stripe Checkout session in test mode with `metadata.order_id`, and success/cancel URLs back to the app.
- **AC2:** An `orders` row is created with status `pending`. Clicking twice reuses the open session instead of creating a duplicate order.
- **AC3:** A banner says "Test mode — use card 4242 4242 4242 4242, any future date, any CVC".
- **Service:** Payment; composed by the DocFlow app
- **API design:**
  - `POST /api/payment/v1/orders` (service) — Create an order and a Stripe Checkout session. Called by an app's server with a delegated token for the user who pays, never by the browser (decision on #24). Body `{reference, description, amount, currency, success_url, cancel_url}` → `201 {order, checkout_url}`; `200` with the open order for the same `reference`. Emits `payment.order.paid|expired|failed`.
  - `POST /api/docflow/v1/documents/{documentId}/checkout` (signed in) — Start payment for a document. → `201 {order_id, checkout_url}`. DocFlow sets the price and calls Payment `POST /orders`. Errors: `409` if already paid or not reviewed.
- **Database design:** `payment.orders` (id, owner_id null, app, reference, description, stripe_session_id unique, amount, currency, status `pending|paid|expired|failed`, paid_at, created_at). Partial unique index on `(app, reference)` where status = `pending` prevents duplicate open orders. DocFlow stores the returned ID in `docflow.documents.order_id`.

### MVP1-E6-02 · Webhook — M
- **AC1:** `POST /api/payment/v1/webhooks/stripe` verifies the Stripe signature and rejects invalid ones with 400.
- **AC2:** On `checkout.session.completed`, the order becomes `paid`, and `order.paid` is audited.
- **AC3:** The handler is idempotent: an event ID already processed returns 200 without changing anything again.
- **AC4:** Also handles `checkout.session.expired` (order becomes `expired`) and async payment failure (order becomes `failed`).
- **Service:** Payment
- **API design:**
  - `POST /api/payment/v1/webhooks/stripe` (service) — Stripe webhook: marks orders paid, expired or failed. Verifies `Stripe-Signature` → `200`. Already-processed event IDs return `200` with no change. Errors: `400 invalid_stripe_signature`.
- **Database design:** `payment.stripe_events` (event_id primary key, type, processed_at) gives idempotency: insert first, skip if it already exists.

### MVP1-E6-03 · Payment page and states — S
- **AC1:** `/documents/{id}/pay` shows an order summary: document name, number of fields, price.
- **AC2:** Cancel returns here with "Payment cancelled — you haven't been charged" and a retry button.
- **AC3:** A document that's already paid skips straight to success (E7).
- **Service:** Payment (UI component), used by the DocFlow app
- **API design:**
  - `GET /api/payment/v1/orders` (signed in) — List my orders. Query `reference`, `status`, `cursor` → `200 {data: [Order], next_cursor}`.
  - `GET /api/payment/v1/orders/{orderId}` (signed in) — Get one order, for payment and success pages to poll. → `200 {order: {id, reference, description, amount, currency, status: pending|paid|expired|failed}}`.
  - The page also calls DocFlow `POST …/checkout` (E6-01).
- **Database design:** No schema change.

### MVP1-E6-04 · Refunds — S
**Status: pending.** Decided on PR #67: refunds are not in the first version of Payment; this story adds them.
As the owner, I want to refund a paid order in full, so a demo user who was charged by mistake (in test mode) can be put right, and the platform shows how a refund flows through every service.
- **AC1:** An admin can refund a paid order in full from the admin page, with a reason. A person always does this: it is session only and never available to API keys or agents.
- **AC2:** Payment creates the refund in Stripe with the order's ID as the idempotency key, so a repeated request never refunds twice. The order becomes `refunded` when Stripe's webhook confirms it (`charge.refunded`), not when the request is sent.
- **AC3:** Payment announces `payment.order.refunded` to the app that created the order (routed by reference, decision on #13). In DocFlow, the document's downloads lock again and its status shows "Refunded"; the reviewed data stays.
- **AC4:** The person who paid is emailed through Delivery that the refund was made, with the amount; Stripe's own refund receipt still applies.
- **AC5:** A refund is audited (`order.refunded`) with the admin, the reason and the amount. Partial refunds are not in this version.
- **AC6:** Refunding an order that is not paid answers `409 not_paid`; refunding it again answers `409 already_refunded`.
- **Service:** Payment; DocFlow reacts to the event; Delivery sends the email
- **API design:**
  - `POST /api/payment/v1/orders/{orderId}/refund` (admin, session only) — Refund a paid order in full. Body `{reason}` + `Idempotency-Key` → `202 {order}` with status `refund_pending`. Errors: `409 not_paid`, `409 already_refunded`, `503 stripe_unavailable`.
  - The Stripe webhook (`MVP1-E6-02`) also handles `charge.refunded`.
  - DocFlow's webhook handles `payment.order.refunded`.
- **Database design:** `payment.orders.status` adds `refund_pending` and `refunded`; the order adds `refund_reason`, `stripe_refund_id` (unique) and `refunded_at`. `docflow.documents.status` adds `refunded`.

### MVP1-E6-05 · Spike: Stripe Billing APIs — S
As the owner, I want to know how Stripe Billing would carry a paid plan beyond the free quota, before Monetization (`MVP1-E0-28`) and the quota (`MVP1-E3-09`) commit to one, so pricing is built on what Stripe supports (Nikhil, PR #189).
- **AC1:** A timeboxed spike (3 days at most), in Stripe test mode, tries the Billing pieces a paid plan would need: Products and Prices, Subscriptions, usage-based (metered) billing with meter events, the Customer Portal, and the webhooks they send.
- **AC2:** It states how each fits the Payment service's contract (Checkout today, `MVP1-E6-01` and `E6-02`), what would change in Payment's API and tables, and the fees.
- **AC3:** The result is a decision record in `docs/decisions/MVP1-E6.md` with a recommendation for MVP1 and MVP2 (saved payment methods are MVP2). No keys are committed.
- **Service:** Payment (spike)
- **API design:** No endpoints. Proposed changes go to the Payment stories that would build them.
- **Database design:** No tables.

---

## E7 · Success, download and email (MVP1 "g")
**Goal:** the user gets their files immediately and has a record by email.

### MVP1-E7-01 · Success page — M
- **AC1:** On return from Stripe, the page polls the order status (up to 30 seconds) and shows "Confirming payment…" until the webhook marks it paid.
- **AC2:** Once paid, the "Download JSON" and "Download CSV" buttons work.
- **AC3:** If confirmation takes over 30 seconds, it says "We'll email you when it's ready", and the email still arrives.
- **Service:** DocFlow app
- **API design:** No new endpoints. The page polls `GET /api/payment/v1/orders/{orderId}` and then uses the DocFlow download endpoints.
- **Database design:** No schema change.

### MVP1-E7-02 · Secure downloads — S
- **AC1:** Each download checks on the server that the user owns the document and the order is paid, then returns the file built from Review's latest values, with the right filename and `Cache-Control: no-store`. A generated result is a few kilobytes and never stored, so it is returned directly; stored files such as uploads still move only by short-lived presigned links.
- **AC2:** `delivery.downloaded` is audited.
- **Service:** DocFlow app
- **API design:** Uses DocFlow `GET …/outputs/{format}/download` (E5-03), which checks the Payment order and returns the file.
- **Database design:** No schema change.

### MVP1-E7-03 · Email delivery — M
- **AC1:** When the order is paid (triggered by the webhook, not the browser), an email is sent via Resend within 60 seconds. It contains the document name, amount paid and a link to `/documents/{id}/success`, not a raw S3 link.
- **AC2:** A send failure retries 3 times with backoff and records the message's status. A permanent failure shows "Email couldn't be sent" on the success page.
- **AC3:** The email passes SPF/DKIM for the sending domain (Resend domain verification for 01scale.com), with plain-text and HTML versions.
- **Service:** Delivery; triggered by the DocFlow app
- **API design:**
  - `POST /api/delivery/v1/messages` (service) — Send a templated email to a user. Called by an app's server with a delegated token for the recipient (decision on #24). Body `{template, data, reference}` + `Idempotency-Key` → `202 {message}`. Retries 3 times with backoff. Emits `delivery.message.failed` on permanent failure.
  - `GET /api/delivery/v1/messages` (signed in) — My messages and their delivery status. Query `reference`, `cursor` → `200 {data: [{id, channel, template, status: queued|sent|failed, attempts, sent_at}], next_cursor}`.
  - DocFlow calls `POST /messages` when it receives `payment.order.paid` on its webhook (E0-09), so the email is triggered by the server, not the browser.
  - Delivery reads the recipient's verified address at send time with Identity `GET /api/identity/v1/users/{userId}` (service only, scope `identity:users.read`; designed with `MVP1-E1-05`). Decided by Nikhil on PR #68; the address is never passed in a request or an event.
- **Database design:** `delivery.messages` (id, owner_id, app, reference, channel `email`, template, status `queued|sent|failed`, attempts, provider_message_id, last_error, sent_at, created_at). The recipient address is read from Identity at send time, not stored.

---

## E8 · Total projected cost: a human team versus Claude Code
**Goal:** show, story by story, what the whole initiative would cost and how long it would take with a human team, what it costs built with Claude Code and one product manager, and the difference. Nikhil's request, 22 Nov 2026; his answers on PR #125 are in `docs/decisions/MVP1-E8.md`.

**Scope:** MVP1 only: Platform Core, the platform services, the DocFlow app (epics E0 to E7), E8 itself (Nikhil on PR #159: the cost work counts) and AutoRep V1, which is part of MVP1 (`docs/epics/AUTOREP-EPICS.md`, epics E1 to E6; Nikhil's correction on PR #125). MVP2 is out. Any value not calculated yet shows **TBD**.

### MVP1-E8-01 · Rename Costs to Total Projected Cost, and split out Constraints — S
- **AC1:** How It's Built's menu and tabs show **Total Projected Cost** at `/how-its-built/total-projected-cost`; `/how-its-built/costs` redirects there.
- **AC2:** **Constraints** is its own tab, last, at `/how-its-built/constraints`, so its list can grow.
- **AC3:** Until E8-02 to E8-07 are built, Total Projected Cost says "Coming Soon..." for the projection and keeps today's actual and running costs below it.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-02 · The cost model's assumptions — S
- **AC1:** One data file holds every assumption, each with its source and date:
  - the build team: 5 full-stack engineers, 2 product managers, 1 QA automation engineer, 1 program manager, 1 engineering manager and 1 head of product;
  - the go-to-market team: one person each in sales, marketing, support, customer success, finance, compliance and security, onboarded once development reaches 50%;
  - typical North American salaries per role in USD, loaded for benefits, taxes and overhead, plus working hours a week and working weeks a year.
- **AC2:** The page shows the assumptions in a table, so a reader can see and question every input.
- **AC3:** A decision log entry records each choice and its alternatives.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-03 · Effort for every story — M
- **AC1:** Every MVP1 story, including AutoRep V1's, gets an effort in person-days from its size, on the human scale (S ≈ 3, M ≈ 8, L ≈ 15, including tests, review and QA), split into engineering, QA and product time.
- **AC2:** The sizes come from the epics files; a story with no size is listed as a gap, not guessed.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-04 · A dependency-aware timeline — M
- **AC1:** The timeline respects the build order: Platform Core first, then the platform services, then the customer-facing apps. Work inside a layer runs in parallel across the 5 engineers; work that depends on another layer waits for it.
- **AC2:** The page shows the timeline by phase and epic, with the critical path and the total weeks, and states how the parallel work was assigned.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-05 · The human team's cost, per story and in total — M
- **AC1:** Each story shows its projected cost (its effort × the rates of the roles doing it); epics and phases show subtotals.
- **AC2:** The program manager, engineering manager and head of product are costed over the whole timeline; the seven go-to-market roles from the point development reaches 50%. Both are shown separately from the story costs.
- **AC3:** The total is the sum of both, with the timeline from E8-04.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-06 · The cost of building it with Claude Code and one product manager — M
- **AC1:** Each story shows its projected token cost at Claude API prices, from the token ledger: measured where the story is done, and projected from the measured design cost per story size, times a stated multiplier for writing code and tests, where it is not.
- **AC2:** The total adds one human product manager, full-time over Claude's projected timeline.
- **AC3:** Projections are labelled as projections, measured costs as measured.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-07 · The difference — S
- **AC1:** The page compares the two, per story and in total: cost, timeline and the difference in both, at the top of Total Projected Cost.
- **AC2:** It states the caveats: what the human estimate includes that Claude's does not (go-to-market, leadership), and that the Claude figures are API prices, not a subscription.
- **AC3:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.


### MVP1-E8-08 · Token estimate for every V1 story, and a story for every document — L
As the owner, I want each V1 story's token cost estimated separately for its product work and its development work, and every document in the repository tied to a story, so the Claude Code projection (`MVP1-E8-06`) is complete and nothing written goes uncounted (Nikhil's request, 22 Nov 2026).
- **AC1:** **Every document has a story.** An inventory lists every document in the repository (PRDs, epics, architecture and design documents, decision logs, reviews, skills, process documents, evals) and the story that produced it. A document with no story gets one, written and sized like any other, marked "backfilled" with the date the document was first written.
- **AC2:** **Every V1 story gets two estimates,** in tokens and in dollars at Claude API prices:
  - **product work:** discovery, PRD and story writing, design documents, reviews and decisions;
  - **development work:** code, tests, the build, and fixing what review finds.
- **AC3:** **Measured beats estimated.** Where the token ledger has measured a story, the measured figure is used and labelled "measured". Otherwise the estimate comes from the measured cost of comparable stories of the same size and kind, with the comparison named. A story that cannot be estimated yet shows TBD.
- **AC4:** **Scope** is every V1 story: Platform Core, the platform services, DocFlow V1, AutoRep V1 and the 01scale site, matching E8's scope.
- **AC5:** The estimates live in one data file next to the token ledger, and feed `MVP1-E8-06` (Claude Code cost per story) and `MVP1-E8-07` (the difference). The page lists them per story, with product and development shown separately and subtotals per epic and product.
- **AC6:** `npm run costs` keeps working; the estimates never overwrite a measured cost.
- **Service:** Site (`apps/web`), `scripts/costs/` and docs
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-09 · Human cost script and skill — M
**Status:** Done (22 Nov 2026).
As the owner, I want the human team's cost worked out by one script from the stories, so the site, the issues and the projections all use the same numbers and none is typed by hand (Nikhil's request, 22 Nov 2026).
- **AC1:** `docs/process/cost-model.json` holds the cost model: person-days per size (S 3, M 8, L 15, from `docs/decisions/MVP1-E8.md`) and a loaded rate per role. Until MVP1-E8-02 sets the other roles, it has one: engineer, $1,000 per person-day (Nikhil, 22 Nov 2026).
- **AC2:** `npm run human-costs` (`scripts/costs/human_costs.py`) reads every story's ID, title and size from the epics files (MVP1 and AutoRep V1), and which stories are done from closed GitHub issues (`gh api search/issues`), saved into the cost model file so the site build needs no network. It writes `app/how-its-built/human-costs.ts` with, per story and in total: size, person-days, estimated human cost, and the measured token cost from the ledger where there is one.
- **AC3:** Two totals: **estimated human cost so far** (done stories) and **projected human cost** (every MVP1 story, AutoRep V1 included). A story without a size is listed as TBD, not guessed.
- **AC4:** A skill, `estimate-human-cost`, says when to run it (when an issue is closed, when stories are added or resized) and the rules: sizes only from the epics files, the rate always shown as an assumption until E8-02, nothing entered by hand. CLAUDE.md step 8 points to it for the cost on a closed issue.
- **AC5:** Tested with Vitest or a Python test on a small sample epics file: sizes parsed, a missing size reported as TBD, the totals add up.
- **Service:** Repository tooling (`scripts/costs/`) and Site data
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E8-10 · Total Projected Cost page: four tabs, so far and projected — M
**Status:** Done (22 Nov 2026). Each tab has its own address: `/how-its-built/total-projected-cost` (Actual Token Cost So Far) and `/how-its-built/total-projected-cost/<estimated-human-cost|projected-token-cost|projected-human-cost>`.
As a hiring manager, I want to compare what 01scale cost with Claude Code against what a human team would cost, so far and projected, so I can judge the claim with numbers (Nikhil's decisions, 22 Nov 2026).
- **AC1:** The Total Projected Cost tab has four tabs on one row: **Actual Token Cost So Far**, **Estimated Human Cost So Far**, **Projected Token Cost** and **Projected Human Cost**. On a phone they follow the site's phone pattern for many tabs (MVP1-E0-49).
- **AC2:** **Actual Token Cost So Far:** the ledger total and the cost of each done story, from `costs.ts`. Today's content (what is actually paid, usage cost by provider, the cost of reading one document) moves here, unchanged.
- **AC3:** **Estimated Human Cost So Far:** each done story's size, person-days and cost, and the total, from `human-costs.ts` (MVP1-E8-09), with the rate shown as an assumption.
- **AC4:** **Projected Human Cost:** every MVP1 story, AutoRep V1 included, from `human-costs.ts`. **Projected Token Cost** shows "Coming Soon..." until MVP1-E8-06 projects it; no figure is invented.
- **AC5:** Every figure comes from generated data, never typed into the page. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

---


### MVP1-E8-11 · Name the navigation item "Total Cost" — S
As a visitor, I want the How It's Built item to be called "Total Cost", because it shows the cost so far as well as the projection.
- **AC1:** The header's How It's Built menu, the How It's Built tab bar and the section's heading say **Total Cost** instead of "Total Projected Cost", on every screen size and in both themes. The page title follows the label.
- **AC2:** The address stays `/how-its-built/total-projected-cost`, with its four sub-tab addresses, so no link breaks. The four sub-tabs keep their names.
- **AC3:** Text that names the navigation item is updated to match (CLAUDE.md, STATUS.md, the Skills tab). The titles of done stories (E8-01, E8-10) keep their names as a record of what was built.
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#171), 23 Nov 2026, at Nikhil's request.**
### MVP1-E8-12 · Four estimates per story, and the plan without and with Claude Code — M
As a product manager, I want every story estimated four ways (product and development work, each without and with Claude Code) and the roadmap planned both ways, so I can see what Claude Code changes and pull reports by story (Nikhil, PR #189).
- **AC1:** Every story on the roadmap has four estimates in person-days: **product work without Claude Code**, **product work with Claude Code**, **development work without Claude Code** and **development work with Claude Code**. Without Claude Code they come from the story's size (stories the product manager owns are all product work; on an engineering story a stated share is product work); with Claude Code they are scaled by stated factors. The share and the factors live in `docs/process/cost-model.json` (`estimates`), each marked as an assumption until Nikhil decides it.
- **AC2:** `npm run roadmap` (now `roadmap:v1`) plans the team (3 engineers and 1 product manager) twice, without and with Claude Code, and writes `docs/process/estimates.csv` (now `docs/process/roadmap/v1/estimates.csv`): one row per story with its four estimates, owner and planned months, for reports.
- **AC3:** The Roadmap tab compares the two: each milestone's month and day both ways, a team chart for each on the same scale, a month board that switches between them, the four estimates per story and per wave, the assumptions in words, and the product manager's load in each plan.
- **AC4:** When an engineer has nothing ready, the plan gives them a spike (`MVP1-E3-10`, `MVP1-E6-05`), so spare time in month 2 goes to research on external services (Nikhil, PR #189).
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode; the switch works without JavaScript and by keyboard.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#192, PR #193; issue closed 26 Nov 2026). Grew in review into roadmap versions v1 to v4. It delivers part of `MVP1-E8-03` (effort split into product and development) and of `MVP1-E8-04` (a dependency-aware timeline, here for 3 engineers and a product manager rather than 5 engineers); those stories stay open for their other criteria.**

### MVP1-E8-13 · Roadmap v5: a second product manager, and the cost of each plan — M
As a product leader, I want the roadmap to show what a second product manager changes and what each plan costs, without and with Claude Code, so staffing and tools are decided on numbers (Nikhil, 26 Nov 2026).
- **AC1:** Roadmap v5 (`docs/process/roadmap/v5/`, `npm run roadmap:v5`, How It's Built › Roadmap › v5) plans 3 engineers and 2 product managers, and includes the product manager stories added on 26 Nov 2026 (`MVP1-E10-06`, `E11-04`, `E12-07`, `E13-06`, `E14-05`, `E14-06`, `E15-04`, `E16-01`) and the joint marketing AI agent (`MVP1-E11-03`).
- **AC2:** Each plan's cost: product days at the product manager rate and development days at the engineer rate (both $1,000 a day, `docs/process/cost-model.json`), counting the sprint product work and the joint sessions; shown without and with Claude Code, as the cost of the work and the cost of the team over the plan's length.
- **AC3:** v4 is frozen with the gaps its review found, and v5's page opens with what it adds.
- **AC4:** Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#242, PR #251; issue closed 27 Nov 2026). Roadmap v5: two product managers and the cost of each plan; v4 frozen with its gaps.**

### MVP1-E8-14 · Roadmap v6: product work two sprints ahead, environments early, and tokens in the cost — M
As a product leader, I want the roadmap to act on my review of v5, so that no one sits idle for months, engineers never wait for product work, and the cost includes Claude Code's tokens (Nikhil, 27 Nov 2026).
- **AC1:** Roadmap v6 (`docs/process/roadmap/v6/`, `npm run roadmap:v6`, How It's Built › Roadmap › v6) opens with Nikhil's observations on v5 and the decision for each.
- **AC2:** The environments, staging and backups (`MVP1-E9-02` to `E9-04`) are planned with the foundation; the sales demo and the support and configuration trainings need staging and the steps they show, not the whole journey.
- **AC3:** Product manager work runs in sprints and is ready ten working days before the engineering work that needs it; product manager stories can roll over without a limit in the forecast.
- **AC4:** Each plan's cost is the team for its length plus, with Claude Code, the projected token cost of the remaining stories (measured cost per person-day, three times for engineering stories, plus 25% for questions and process).
- **AC5:** v5 is frozen with Nikhil's observations as its gaps. Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built. Roadmap v6.**

### MVP1-E8-15 · Total Cost from the latest roadmap: so far and projected — M
As a product leader, I want Total Cost to show what has been spent and what the rest will cost, priced the way the roadmap plans the work, so the cost of building with and without Claude Code is one consistent story (Nikhil, 27 Nov 2026).
- **AC1:** Total Cost has two tabs, **So Far** and **Projected** (they replace the four tabs of `MVP1-E8-10`; the four earlier addresses open the tab that replaced them).
- **AC2:** So Far shows the tokens spent and what a human team would have cost for the stories built, priced like the roadmap: product days at the product manager rate, development days at the engineer rate; a built story the roadmap does not plan is engineering work plus the product manager's sprint share. Each story is listed in a folded table; the existing token detail stays below.
- **AC3:** Projected reads **the latest roadmap version** and shows, without and with Claude Code, the team for the plan's length, the projected tokens and the total, the days the stories take, and when DocFlow goes live. Stories in scope that the roadmap does not plan are listed with their size, not priced.
- **AC4:** The figures are generated by `npm run total-cost` (`scripts/costs/total_cost.py`) into `app/how-its-built/total-cost.ts`; none is typed by hand.
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built.**

### MVP1-E8-16 · Token Costs: Product and Engineering, so far and projected — M
As a product leader, I want token spend shown as Product versus Engineering, each spent so far and projected for the rest, so I can read it the way I read a team's budget, with nothing Claude did left out (Nikhil, 27 Nov 2026).
- **AC1:** The Token Costs tab keeps its cost baselines, its row of totals (order of `MVP1-E0-45`) and the token yield formula, then shows one table, **one row per epic** (Nikhil's layout, 27 Nov 2026), then a **Pre-requisites** row and a **Total** row. Columns: **Product** and **Engineering**, each with **Actuals** and **Projected**, each of those with **Tokens, Build cost, Rework cost and Total**; then a **Grand total** of Actuals, Projected and Total. No story-level view. It replaces the story and scaffolding tables of `MVP1-E0-13` AC3.
- **AC2:** Every ledger row is classified by Nikhil's rules (recorded in `docs/decisions/MVP1-E8.md`): Product for PRDs, epics and stories, business functions, cost and roadmap work, non-technical documents and UX design; Engineering for code, architecture and sequence diagrams; API spec, data model and schema 75% Product, 25% Engineering; pre-requisites split by subject. Each story area goes to the first epic its ID names, or to the epic given for it. The classification and the epic of each area are one data file, `docs/process/token-classes.json`; `npm run costs` stops on a row or area it does not cover.
- **AC3:** Projected comes from the latest roadmap version (its cost by story, through `app/how-its-built/total-cost.ts`): each remaining story on the side of its owner there (product manager → Product, engineer → Engineering), priced by the roadmap's token rule. The roadmap gives one figure per story, so projected Tokens, Build and Rework show "—". Any cell with no data shows "—". Pre-requisites are one row with no build/rework split and no projection (turning them into an epic is `MVP1-E8-17`); tool overhead is in that row.
- **AC4:** The Total row equals the tab's total so far; its projected equals the token cost on Total Cost's Projected tab. No figure is typed by hand.
- **AC5:** The table is for wide screens (1280 pixels and up), in light and dark mode. Below that it is replaced by a short message: "Open on a laptop or desktop to see this report." The rest of the tab works from 320 pixels.
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built.**

### MVP1-E8-17 · Pre-requisite work as an epic with stories and a projection — M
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

### MVP1-E8-18 · Stories in two phases: product, then engineering — L
As a product leader, I want every story estimated and costed the way the work really happens, so the plan, the human cost and the token cost all tell the same story (Nikhil, 27 Nov 2026). A story starts as an empty shell. The product manager takes it to **ready to develop**, which is the product phase and product token cost. Engineers then build it, which is the engineering phase and engineering token cost. Some stories are product only (pricing, GTM strategy), some engineering only (sandbox set-up).
- **AC1:** Every MVP1 and AutoRep story has **two sizes**, a product size and an engineering size (S, M, L or none), on one line in the epics file: `- **Sizes:** product M · engineering S`. Each size is that phase's full effort, joint time included (the PM in acceptance, engineers in refinement); the flat 10% and 25% add-ons of the roadmap are retired.
- **AC2:** The **product phase** covers everything up to ready to develop: requirements and acceptance criteria, UX (user journeys, UI flows) and the technical design (API spec, data model, schema, architecture, sequence diagrams). Nikhil is a technical platform PM, and design is done with PM and UX before development starts. The **engineering phase** covers the build, tests and release. This replaces the 75% / 25% rule for API spec, data model and schema.
- **AC3:** Each epic gets a product-only story for its PRD and epic (for example `MVP1-E3-00 · PRD and epic`).
- **AC4:** Claude Code proposes the two sizes for every story in a CSV, done stories included; Nikhil reviews them before they go into the epics files.
- **AC5:** A new roadmap version, v7 (v6 frozen first, in its own commit), schedules each story's product phase before its engineering phase; `npm run human-costs` and Total Cost price product days at the product manager rate and engineering days at the engineer rate.
- **AC6:** Every token ledger request carries a **phase** (product or engineering), tagged when it is recorded; past requests are re-tagged from their summaries, with a mixed request split evenly and noted. Rework counts to the phase that does it (an engineer redoing work after a requirement change is engineering rework), with the cause in the summary. The Token Costs table reads the phase instead of the per-story shares in `docs/process/token-classes.json`; pre-requisites keep their classification by subject. The `record-token-costs` skill says how to tag.
- **AC7:** Projected tokens are worked out per phase: each remaining story's product size at the measured product rate and its engineering size at the measured engineering rate.
- **Service:** Site (`apps/web`), `scripts/costs/` and `scripts/site/`
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #259. **Status: not started.** It may be split when it is picked up (sizes and roadmap v7; ledger phases).

---

## E9 · Go-live and operations
**Goal:** take DocFlow and its services from "works end to end" to live in production, and run them well once they are: the work before production (strategy, environments, release pipeline, security, testing) and after it (testing in production, hypercare, support). Nikhil asked for these on PR #193 (26 Nov 2026): go-live strategy, release documentation, support documentation, post-production testing, post-production and handling support issues; the other stories are pre- and post-production work a launch also needs.

**Scope:** MVP1. Payments stay in Stripe test mode; every user document in tests is synthetic. Nothing here changes a service's API or tables.

### MVP1-E9-01 · Go-live strategy and go/no-go checklist — M
As the product manager, I want a written plan for taking DocFlow live, so the launch is a decision against criteria, not a date.
- **AC1:** A go-live document in `docs/launch/` states the launch stages (private beta with invited users, then public), who is invited, and what each stage must show before the next.
- **AC2:** A **go/no-go checklist** lists the entry criteria: every main-path story done, the pre-production stories in this epic done, evals at their thresholds (`docs/evals/EVALS.md`), no open severity-1 or severity-2 bugs, the spend cap tested.
- **AC3:** It states the **rollback plan** (which version each service returns to and how), the communication plan (who hears what, where) and who decides go or no-go (Nikhil).
- **AC4:** It names the launch metrics, taken from each module's Metrics section (`MVP1-E0-27`), and the targets for the first two weeks.
- **Service:** Product (DocFlow and its services)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-02 · Production environments, domains and secrets — M
As an engineer, I want production set up the same way for every service, so the first deployment to production is routine.
- **AC1:** Each service and app has a production Vercel project, its own Neon role and schema on the production branch, and production settings separate from preview.
- **AC2:** AWS (S3 bucket, IAM roles), Cognito (production user pool and app client), Resend (sending domain with SPF, DKIM and DMARC) and Stripe (test mode, its own webhook endpoint) are set up for production by documented steps in `docs/infra/`.
- **AC3:** Secrets exist only in Vercel and AWS, marked sensitive, with names in each service's `.env.example` (`MVP1-E0-26`); nothing secret is in the repository.
- **AC4:** Budgets and spend alerts are set on AWS, Anthropic and Vercel.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-03 · Staging, release pipeline and rollback — M
As an engineer, I want every change to pass through staging and reach production the same way, so a release is predictable and can be undone.
- **AC1:** A staging environment mirrors production (its own database branch, bucket and keys); every merge to `main` deploys a service to staging, and promotion to production is one step.
- **AC2:** Database migrations run in staging first and are rehearsed against a copy of production's schema; a migration that cannot be undone needs a written plan in its PR.
- **AC3:** Rolling back a service to its previous version takes one step and does not redeploy the others (`MVP1-E0-07` AC4).
- **AC4:** Risky changes can ship behind a flag that is off in production until turned on.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-04 · Backups and a restore drill — S
As the owner, I want to know I can get the data back, so a mistake or an outage does not lose users' work.
- **AC1:** Neon point-in-time restore is on for the production branch, with the retention window stated; the S3 bucket has versioning and a lifecycle rule.
- **AC2:** A restore drill brings one service's schema back to a past point into a scratch branch and checks it; the steps and the time it took are written down.
- **AC3:** The drill is repeated before go-live and then every quarter.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-05 · Launch security and privacy review — M
As the owner, I want the whole platform checked against the security bar before it is public, so the first users are not the first testers.
- **AC1:** Every service is checked against the OWASP ASVS list in the Security baseline (`MVP1-E0-26`); each gap is fixed or recorded with a decision.
- **AC2:** Dependencies are audited, secret scanning shows nothing, and a short abuse test covers rate limits, ownership checks (other users' IDs return 404) and webhook signatures.
- **AC3:** A privacy check confirms no document contents or personal data reach logs, events, issues or the repository, and that deleting an account deletes its data in every service.
- **AC4:** Findings and decisions are recorded in `docs/decisions/MVP1-E9.md`.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-06 · Privacy policy, terms and cookie notice — S
As a visitor, I want to know what happens to my data and what I agree to before I sign up, upload or pay.
- **AC1:** 01scale.com has a privacy policy (what is collected, why, where it is stored, for how long, who processes it: AWS, Neon, Vercel, Anthropic, Stripe, Resend), terms of use for the demo, and a cookie notice if non-essential cookies are used.
- **AC2:** Sign-up links to them, and the pages are versioned with their date.
- **AC3:** They say plainly that this is a demo, payments are in test mode, and documents are deleted after the retention period.
- **Service:** Product and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-07 · Load, spend-cap and failure testing — M
As the owner, I want to see the platform under load and under failure before users do, so limits and fallbacks are proven.
- **AC1:** A load test against staging runs the whole journey at the expected peak and twice it; p95 latencies are compared with the targets in Monitoring (`MVP1-E0-25`).
- **AC2:** The spend cap and rate limits are tested: past the cap, extraction stops with the documented error, and no further Claude calls are made.
- **AC3:** Failure drills: each service taken down in turn returns the documented `503` problem response to its callers, retries are safe, and nothing is left half-done (`MVP1-E0-07` AC7).
- **AC4:** Results and fixes are written up; open issues go on the go/no-go checklist.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-08 · User acceptance testing with beta users — S
As the product manager, I want a few real people to use DocFlow before launch, so problems in the journey are found by users, not by me.
- **AC1:** Five to ten invited users go through the journey with synthetic invoices on staging, following a short script, and then on their own.
- **AC2:** Their feedback and every issue found are collected in one place; severity-1 and severity-2 issues block go-live.
- **AC3:** The journey is checked for accessibility (keyboard, screen reader basics, contrast) on phone and desktop.
- **Service:** Product (DocFlow)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-09 · Release documentation — S
As a user or a developer, I want to know what each release changed, so I can trust and plan around it.
- **AC1:** Each service and app keeps a changelog by version; each release has release notes: what changed, what was fixed, known issues, and any action a user or an API client must take.
- **AC2:** The site shows the latest release notes for each module, from the changelogs, never typed twice.
- **AC3:** API changes follow the versioning rules (`docs/architecture/API-DESIGN.md`): a breaking change is a new version with a deprecation date.
- **Service:** Product and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-10 · Support documentation: playbook and runbooks — S
As whoever is on support, I want written steps for the common problems, so issues are handled the same way every time and quickly.
- **AC1:** A support playbook says how issues arrive, how they are triaged by severity, the response targets (best effort; it is a demo), and when to escalate to an engineer.
- **AC2:** Runbooks cover the likely incidents: a service down, extraction failing or slow, Stripe webhooks not arriving, emails not delivered, spend cap reached, a user locked out.
- **AC3:** Each runbook says how to investigate without seeing a user's document or personal data (request IDs, statuses, aggregate logs), building on each module's Support section (`MVP1-E0-30`).
- **Service:** Product and Platform (operations)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-11 · Post-production testing — M
As the owner, I want production checked after every release and all the time, so a broken journey is found by a test, not a user.
- **AC1:** After every production deploy, smoke tests run against production with a test account: health of every service, sign in, upload a synthetic invoice, extraction completes, test-mode checkout, download.
- **AC2:** A synthetic journey runs on a schedule (for example hourly) and alerts when it fails or is slow.
- **AC3:** Test data is clearly marked and cleaned up; it never mixes with users' data or counts in their metrics.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-12 · Hypercare and incident response — M
As the owner, I want the first weeks after launch watched closely, and a clear way to handle incidents, so problems are fixed fast and learned from.
- **AC1:** Two weeks of hypercare after go-live: a daily check of errors, latency, extraction quality, spend and support issues, with a short daily note.
- **AC2:** Alerts from Monitoring (`MVP1-E0-25`) and the synthetic journey go to whoever is on call; an incident process sets severity, owner, updates and a status message for users.
- **AC3:** Every severity-1 or severity-2 incident gets a blameless post-incident review with actions, linked to stories.
- **AC4:** A hotfix path goes through staging and the post-production tests, like any release.
- **Service:** Platform (operations) and Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-13 · Handling support issues — S
As a user, I want to report a problem and hear back, and as the product manager I want issues to become fixes and better documents.
- **AC1:** Users can report a problem from the site (a form or an email address); each report gets an acknowledgement and an ID.
- **AC2:** Issues are triaged by the playbook (`MVP1-E9-10`); a bug becomes a GitHub issue that holds no user data, only the request ID and a description.
- **AC3:** Repeated questions update the FAQ and Support sections; the number of issues, response times and their causes are reviewed weekly during hypercare.
- **Service:** Product and Platform (operations)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E9-14 · Post-launch review — S
As the product manager, I want to look back after launch with data, so the next steps come from what happened.
- **AC1:** After hypercare, a review compares the launch metrics with their targets (`MVP1-E9-01`), and covers cost per document, extraction quality, incidents and support issues.
- **AC2:** It lists what to keep, change and build next, as stories or changes to the roadmap's next version.
- **AC3:** It is written up in `docs/launch/` and linked from STATUS.md.
- **Service:** Product (DocFlow and its services)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E10 · CRO function enablement: sales
**Goal:** give sales what it needs to demo, sell, price and package the platform services and apps before launch.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E10-01 · Sales demo — M
As a seller, I want a demo I can run in ten minutes, so a buyer sees the value of DocFlow and the services behind it.
- **AC1:** A demo script tells the story in three lengths (two, ten and thirty minutes), for a business buyer and for a developer or agent builder.
- **AC2:** A demo environment runs on staging with synthetic invoices and a demo account, reset to a known state before each demo.
- **AC3:** The demo shows the human review step, the API and the MCP tools, so both audiences see what is different.
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E10-02 · Sales training — M
As a seller, I want to be trained on the product, so I can qualify, pitch and answer questions without an engineer.
- **AC1:** Training covers the problem, the personas, the value of each service and app, how to qualify a lead, and the pitch, from the PRD and each module's Market Outlook and GTM sections.
- **AC2:** Objection handling and a competitor comparison (battlecards) for each module, from Market Outlook.
- **AC3:** A short assessment checks that a seller can run the demo (`MVP1-E10-01`) and answer the ten most likely questions.
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E10-03 · SKU setup — S
As sales and finance, I want every product we sell to have a SKU, so quotes, billing and reports name the same thing.
- **AC1:** Each sellable item has a SKU: each platform service (by API use), each app (DocFlow by document), each plan and each add-on.
- **AC2:** SKUs follow one naming scheme, carry their unit (per document, per call, per seat, per month) and map to a Stripe Product and Price.
- **AC3:** The SKU list lives in one place that pricing, CPQ (`MVP1-E10-04`) and finance read.
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E10-04 · CPQ setup — M
As a seller, I want to configure, price and quote a deal in one place, so quotes are right and approved.
- **AC1:** Configure: a quote is built from SKUs (`MVP1-E10-03`) and bundles (`MVP1-E10-05`), with rules for what can be combined.
- **AC2:** Price: list prices from Monetization (`MVP1-E0-28`), volume tiers, and discount bands with who may approve each band.
- **AC3:** Quote: a quote document with terms and validity; an approved quote becomes a Stripe subscription or invoice (test mode), using the Stripe Billing spike's findings (`MVP1-E6-05`).
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E10-05 · Packaging of multiple products: bundles — M
As a buyer, I want to buy services together as a package, so I get a solution, not parts.
- **AC1:** Bundles combine services and apps (for example DocFlow with the Extraction and Review APIs for an agent builder) with their price and what each includes.
- **AC2:** Good, better, best packages for DocFlow, and a developer package for the platform services, each with clear limits.
- **AC3:** Every bundle maps to SKUs and to CPQ rules, and its margin is checked with finance (`MVP1-E13-03`).
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E10-06 · Partner programme terms — M
As the sales lead, I want clear commercial terms for partners, so partners know what they earn and what they commit to.
- **AC1:** Partner tiers (referral, reseller, integration and marketplace) with what each gets: referral fees or margin, discounts, co-marketing and support.
- **AC2:** How deals are registered and credited, including leads from the joint marketing AI agent (`MVP1-E11-03`), and how conflicts are settled.
- **AC3:** A partner agreement template reviewed with legal (`MVP1-E16-01`), and the terms reflected in CPQ (`MVP1-E10-04`).
- **Service:** Business (CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E11 · CMO function enablement: marketing
**Goal:** position the platform and DocFlow in the market and agree with sales how to take them there.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E11-01 · GTM strategy with sales — M
As the marketing and sales leads, we want one go-to-market plan we both own, so marketing creates the demand sales can close.
- **AC1:** A joint plan, built on each module's GTM section (`MVP1-E0-29`): target segments, ideal customer profile, channels (self-serve for developers, sales-led for business buyers) and the launch sequence.
- **AC2:** A funnel with targets from visit to paid, and who owns each stage, tied to the Metrics sections (`MVP1-E0-27`).
- **AC3:** Sales and marketing sign off on the plan; it feeds the go-live strategy (`MVP1-E9-01`).
- **Service:** Business (CMO and CRO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E11-02 · Positioning document — M
As anyone telling the story, I want one positioning document, so the website, sales deck and launch say the same thing.
- **AC1:** For each persona: the problem, the category, the alternatives (from Market Outlook), what is different and the proof.
- **AC2:** Messaging: a one-line, a paragraph and a page, for the platform and for DocFlow, tested with a few target users.
- **AC3:** The website copy, the demo (`MVP1-E10-01`) and sales training (`MVP1-E10-02`) use it.
- **Service:** Business (CMO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E11-03 · Joint marketing AI agent with partners — M
As the marketing lead, I want an AI agent that markets the platform with our partners, so partners can sell it without us in every conversation (Nikhil, 26 Nov 2026: "agent" means an AI agent).
- **AC1:** A Claude-based agent that partners use and embed: it answers prospects' questions about the services and DocFlow from the positioning (`MVP1-E11-02`) and each module's documents, shows the demo flow, and drafts co-branded content for the partner to review.
- **AC2:** It qualifies interested prospects and passes them to sales with the partner credited, following the joint marketing plan for each partner (partner types, first two or three partners, shared content, events and listings).
- **AC3:** It uses only public product information, never a customer's data; every reply it gives is grounded in a cited document, and anything it cannot answer goes to a person.
- **AC4:** Partners get a kit: positioning, demo, the agent, and how their own agents can use the services through MCP.
- **Service:** Business (CMO), built on the platform's MCP tools
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E11-04 · Launch communications — M
As the marketing lead, I want the launch announced well, so the right people hear about DocFlow and the platform when it goes live.
- **AC1:** A launch plan by stage (pilot, phase 1, GA; `MVP1-E12-06`): website updates, launch post, email to the waiting list, posts for developers and for business buyers, and a short video of the demo.
- **AC2:** Messages come from the positioning document (`MVP1-E11-02`); every claim has its proof.
- **AC3:** Launch metrics (visits, sign-ups, activations) are set with their targets and tracked by product analytics (`MVP1-E12-07`).
- **Service:** Business (CMO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E12 · COO function enablement: operations and support
**Goal:** run support and releases as an operation: who does what, by when, and how issues and releases move.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E12-01 · Support SOP — S
As a support agent, I want a standard operating procedure, so every issue is handled the same way.
- **AC1:** The SOP takes an issue from intake to closure: log, categorize (`MVP1-E12-02`), set severity, respond, escalate (`MVP1-E12-03`), resolve, confirm with the user and close.
- **AC2:** It builds on the support playbook and runbooks (`MVP1-E9-10`, which is the support documentation) and says which runbook applies to which category.
- **AC3:** It names the tools and the records kept, without user data in them.
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-02 · Issue categorization — S
As support and product, we want issues sorted the same way, so we can see what goes wrong and fix the causes.
- **AC1:** Categories by module (Identity, Upload, Extraction, Review, Payment, Delivery, DocFlow) and by type (bug, question, billing, access, extraction quality, feature request).
- **AC2:** Severity levels 1 to 4 with examples for each.
- **AC3:** Every issue carries one category and one severity, so weekly reports (`MVP1-E9-13`) can count them.
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-03 · Issue escalation paths — S
As a support agent, I want to know who to escalate to and when, so nothing waits on the wrong desk.
- **AC1:** An escalation matrix by category and severity: first line (support), second line (the owning service's engineer), product manager, and the decision maker for incidents.
- **AC2:** Triggers for escalation: severity, time open, a customer who is waiting, a security or privacy concern (straight to security, `MVP1-E15-02`).
- **AC3:** Contact routes and an on-call rota that matches hypercare (`MVP1-E9-12`).
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-04 · Issue resolution timelines — S
As a customer and as the support lead, I want stated response and resolution times, so expectations are clear and met.
- **AC1:** Response and resolution targets for each severity, stated honestly for a demo (best effort) and as they would be for paying customers.
- **AC2:** How time is measured, when the clock stops, and what happens when a target is missed.
- **AC3:** The targets appear in the support documentation, the SOP and the weekly report.
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-05 · Support staff training — M
As a support agent, I want training on the product and the procedures, so I can solve most issues without an engineer.
- **AC1:** Training covers each module, the journey, the common issues and their runbooks, the SOP, categories, escalation and timelines.
- **AC2:** Hands-on exercises on staging with synthetic data, including investigating by request ID without seeing a user's document.
- **AC3:** An assessment, and a refresher with every release (`MVP1-E12-06`).
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-06 · Release management: test, pilot, phase 1 and GA — M
As the operations lead, I want every release to move through the same stages, so we widen access only when the evidence says so.
- **AC1:** Four stages with entry and exit criteria: **Test** (staging, internal), **Pilot** (invited users), **Phase 1** (limited public, with caps) and **GA** (general availability).
- **AC2:** For each stage: who is in, what is measured, who approves the move to the next, and how to roll back (`MVP1-E9-03`).
- **AC3:** A release calendar and a release checklist that includes release notes (`MVP1-E9-09`) and support training (`MVP1-E12-05`). The go-live strategy (`MVP1-E9-01`) uses these stages.
- **Service:** Business (COO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E12-07 · Product analytics — M
As the product manager, I want to measure how people use the product, so the Metrics sections and decisions rest on data.
- **AC1:** An instrumentation plan: the events for each step of the journey and each service (sign-up, upload, extraction finished, review done, paid, delivered, API and MCP calls), their properties, and what is never recorded (document contents, personal data).
- **AC2:** A tool and dashboards for the north-star metric and the funnel in each Metrics section (`MVP1-E0-27`), with consent handled as the privacy policy says (`MVP1-E9-06`).
- **AC3:** Engineers add the events with the stories that build each step; this story owns the plan and checks it is complete before go-live.
- **Service:** Business (COO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E13 · CFO function enablement: finance
**Goal:** own the platform's numbers: the P&L, profitability, unit economics and margins, now and as the services mature.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E13-01 · P&L ownership and explanation — M
As the product owner, I want a P&L for the platform and each product, and to explain it, so decisions are made on the numbers.
- **AC1:** A P&L model: revenue by SKU, cost of goods (Claude tokens, AWS, Vercel, Neon, Stripe and Resend fees), operating costs (people, tools) and contribution by product.
- **AC2:** Assumptions are stated with their source; measured costs come from the token ledger and provider bills.
- **AC3:** A one-page explanation of what drives the P&L and what would change it.
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E13-02 · Profitability tracking — M
As the product owner, I want to track profitability as we go, so problems show up early.
- **AC1:** Monthly profitability by product and by customer segment, from billing and cost data.
- **AC2:** Alerts when a product or a large customer goes below its target margin.
- **AC3:** A view finance and product both use, tied to the Metrics sections (`MVP1-E0-27`).
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E13-03 · Unit economics — M
As the product owner, I want the unit economics of each product, so pricing and growth are sustainable.
- **AC1:** Cost per document, per API call and per active customer, built on each module's Monetization section (`MVP1-E0-28`).
- **AC2:** Customer acquisition cost, lifetime value and payback for self-serve and sales-led customers.
- **AC3:** Sensitivity: how the numbers move with the Claude model chosen, extraction volume and the review rate.
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E13-04 · Margin: current versus future — S
As the product owner, I want to see today's margin against the margin as the services mature, so the path to profit is explicit.
- **AC1:** Gross margin per product today (consuming external services) and as each service evolves to provide the capability itself (`docs/architecture/ARCHITECTURE.md`).
- **AC2:** What changes the margin at each step: volume discounts, caching, smaller models, fewer reviews, own infrastructure.
- **AC3:** A chart of margin over the roadmap's versions of each service.
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E13-05 · Margin improvement strategies — S
As the product owner, I want a list of ways to improve margin with their size and cost, so we pick the best first.
- **AC1:** Each strategy with its expected effect on margin, its effort and its risk: prompt caching, batch calls, model choice, confidence thresholds that cut reviews, pricing and packaging changes.
- **AC2:** A ranked list, with the first two planned as stories.
- **AC3:** Reviewed again after the post-launch review (`MVP1-E9-14`).
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E13-06 · Pricing page and billing operations — M
As a buyer and as finance, I want clear public prices and billing that runs smoothly, so buying is easy and money is collected and refunded correctly.
- **AC1:** A public pricing page for the platform services and DocFlow, from Monetization (`MVP1-E0-28`), SKUs (`MVP1-E10-03`) and bundles (`MVP1-E10-05`), with the free quota and what test mode means.
- **AC2:** Billing operations: invoices and receipts, failed payments and retries, refunds policy (`MVP1-E6-04`), tax handling, and month-end reconciliation with Stripe (test mode).
- **AC3:** Who owns each step, and the monthly billing report that feeds profitability tracking (`MVP1-E13-02`).
- **Service:** Business (CFO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E14 · Chief Customer Officer function enablement: customer success
**Goal:** prepare the teams that set customers up and keep them successful, with documents they and customers can use.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E14-01 · Configuration team training — M
As someone who sets customers up, I want training on configuring the platform, so every customer is set up correctly.
- **AC1:** Training on each service's settings, API keys and scopes, MCP access, extraction schemas, review thresholds, payment and delivery settings.
- **AC2:** A configuration checklist for a new customer and for a developer integration, practised on staging.
- **AC3:** An assessment, and a refresher with every release (`MVP1-E12-06`).
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E14-02 · Customer success team training — M
As a customer success manager, I want training on the product and the customer journey, so I can help customers get value.
- **AC1:** Training on the personas, the journey, success metrics per customer, health signals and the common reasons customers struggle.
- **AC2:** Playbooks for onboarding, the first 30 days, a quarterly review and a customer at risk.
- **AC3:** Hand-offs with sales (`MVP1-E10-02`) and support (`MVP1-E12-01`).
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E14-03 · Customer success documentation: internal and shareable — M
As customer success, I want documents for us and documents we can share with customers, kept apart, so nothing internal reaches a customer.
- **AC1:** Internal: account plans, health scoring, escalation notes and playbooks.
- **AC2:** Shareable with customers: onboarding guide, admin guide, best practices, FAQ and an API and MCP quick start, consistent with each module's Read Me and Support sections.
- **AC3:** Each document is marked internal or shareable, and shareable ones are reviewed before release.
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E14-04 · Upsell opportunity training — S
As customer success and sales, we want to spot upsell opportunities and know what to offer, so customers grow with us.
- **AC1:** Signals of an upsell: usage near a plan's limit, a second team, API or agent use, new document types.
- **AC2:** What to offer for each signal, from the bundles (`MVP1-E10-05`), and when to bring in sales.
- **AC3:** Tracked as part of profitability (`MVP1-E13-02`).
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E14-05 · Customer onboarding and in-product help — M
As a new user, I want to be guided to my first result, so I get value from DocFlow in minutes.
- **AC1:** An onboarding flow from sign-up to the first delivered result: a sample synthetic invoice, a short checklist and clear empty states.
- **AC2:** In-product help: tips at each step, links to the shareable documents (`MVP1-E14-03`) and a way to ask for help (`MVP1-E9-13`).
- **AC3:** Activation is measured (time to first result, drop-off by step) with product analytics (`MVP1-E12-07`).
- **Service:** Business (CCO) and the DocFlow app
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E14-06 · Voice of the customer — S
As the product manager, I want customers' feedback gathered and acted on, so the roadmap follows what customers need.
- **AC1:** Feedback channels: in-product feedback, interviews with beta and early users (`MVP1-E9-08`), support issues (`MVP1-E9-13`) and customer success notes.
- **AC2:** Feedback is tagged by module and theme and reviewed monthly; the top themes become stories or changes to the next roadmap version.
- **AC3:** Customers who gave feedback hear what changed because of it.
- **Service:** Business (CCO)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## E15 · Chief Security Officer function: security requirements
**Goal:** set how security is tested, how vulnerabilities are found and fixed, and what compliance the platform meets.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Everything is written for 01scale's services and DocFlow; nothing here changes a service's API or tables.

### MVP1-E15-01 · Security testing strategy — M
As the security lead, I want a strategy for testing security, so every service is tested the same way and nothing is left to chance.
- **AC1:** What is tested and how: static analysis and dependency scanning in CI, secret scanning, dynamic testing of the APIs on staging, abuse tests (rate limits, ownership checks, webhook signatures), and a penetration test before GA.
- **AC2:** Who does each, how often, and what blocks a release.
- **AC3:** It builds on the security baseline (`MVP1-E0-26`); the launch review (`MVP1-E9-05`) follows it.
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E15-02 · Vulnerability identification and management — M
As the security lead, I want vulnerabilities found, rated and fixed on time, so risk is managed, not guessed.
- **AC1:** Sources: scanners, dependency alerts, tests, and a responsible disclosure page for outside reports.
- **AC2:** Each vulnerability is rated (CVSS) and has a fix deadline by severity; security issues are tracked privately, never in public issues.
- **AC3:** A monthly report of open vulnerabilities and their age.
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E15-03 · Compliance review — M
As the security lead, I want to know which compliance requirements apply and where we stand, so we can tell customers the truth.
- **AC1:** Which apply and why: data protection (GDPR, CCPA) for personal data, PCI DSS scope kept minimal through Stripe Checkout, SOC 2 readiness for business customers, and AI disclosures for extraction.
- **AC2:** A gap list against each, with what to fix before GA and what can follow.
- **AC3:** A data processing summary (what data, where, which processors) that matches the privacy policy (`MVP1-E9-06`).
- **Service:** Business (CSO)
- **API design:** No endpoints.
- **Database design:** No tables.

### MVP1-E15-04 · Responsible AI policy and AI disclosures — S
As a user and as the security lead, I want clear rules for how AI is used in the product, so people know what the AI does and can trust it.
- **AC1:** A responsible AI policy: what Claude does in each service, human review of low-confidence results, that customer documents are not used to train models, how model and prompt changes are evaluated (`docs/evals/EVALS.md`), and who is accountable.
- **AC2:** AI disclosures in the product and the documents: where AI extracts data, where a person reviews it, and how to report a wrong result.
- **AC3:** The policy covers the joint marketing AI agent (`MVP1-E11-03`) and is checked in the compliance review (`MVP1-E15-03`).
- **Service:** Business (CSO) and Platform
- **API design:** No endpoints.
- **Database design:** No tables.

---

---

## E16 · General Counsel function enablement: legal
**Goal:** have the contracts in place that customers and partners sign, before go-live.

**Owner:** the product manager, planned before go-live (Nikhil, 26 Nov 2026). Nothing here changes a service's API or tables.

### MVP1-E16-01 · Customer contracts: terms of service, data processing agreement and order form — M
As a customer, I want clear contracts, so I know what I am buying, how my data is handled and what happens if something goes wrong.
- **AC1:** Terms of service for self-serve customers and a master agreement for sales-led customers: service description, acceptable use, liability, termination and support levels (`MVP1-E12-04`).
- **AC2:** A data processing agreement listing the processors (AWS, Neon, Vercel, Anthropic, Stripe, Resend) and the data each handles, matching the privacy policy (`MVP1-E9-06`) and the compliance review (`MVP1-E15-03`).
- **AC3:** An order form that CPQ (`MVP1-E10-04`) fills in, and a review step with a lawyer before GA; until then the documents say they are drafts for a demo.
- **Service:** Business (General Counsel)
- **API design:** No endpoints.
- **Database design:** No tables.

---

## Definition of done for MVP1
- All stories pass their AC; E3 and E4 evals meet `EVALS.md` MVP1 thresholds on the holdout set.
- The demo script in PRD §15 runs end to end on a phone in under 3 minutes.
- README roadmap updated, release `mvp1` tagged, demo clip on the 01scale.com card.
