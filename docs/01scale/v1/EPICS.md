# 01scale V1 — Epics and stories

Source: `docs/01scale/v1/PRD.md`. Evals: `docs/services/extraction/v1/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/shared/v1/EPICS.md`). Moved here from the former `MVP1-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Each story becomes one GitHub issue: `[ID] Title`. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none (Nikhil's decision on PR #125; it replaced S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days).
Acceptance criteria (AC) use Given / When / Then. A story is done when all its AC pass, tests exist for its logic, and its evals (if any) meet thresholds.

**Architecture.** 01scale is a set of independent platform services (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery) behind one gateway, and DocFlow is the first app assembled from them. See `docs/platform/architecture/ARCHITECTURE.md`. Every story names the **Service** that owns it and carries an **API design** (endpoints, request, response, errors) and a **Database design** (tables in that service's own schema). They are the contract for the story: review them before code is written, and change the story first if the design needs to change. Shared rules are in `docs/platform/architecture/API-DESIGN.md` and `docs/platform/architecture/DATABASE-DESIGN.md`. Nothing here is built until its story is picked up.

---

## E0 · 01scale.com: the site, product pages and How It's Built
**Goal:** the portfolio site itself: home page, menus, product pages and How It's Built.

### 01SCALE-V1-E0-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "01scale.com: the site, product pages and How It's Built" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product M · engineering none

Issue #351. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### 01SCALE-V1-E0-10 · Site navigation and product page template
As a hiring manager, I want every module to have its own page laid out the same way, on any device, so I can judge the product thinking quickly.
- **AC1:** The site has four navigation items: Home, Products, Platform and How It's Built (Platform replaced Architecture in `01SCALE-V1-E0-22`).
- **AC2:** The Products menu is organized at two levels, MVP1 and MVP2, with the numbered modules under each. Every number is fully visible on a phone, including 10 to 15.
- **AC3:** Choosing a module opens its own page in the same tab, with a service introduction at the top and its sections, in the order and groups of `01SCALE-V1-E0-21` (originally seven: Read Me, Requirement EPIC, User Journey, UI Components, API Spec, Data Model and Schema). On a desktop the sections are a vertical list on the left; on a phone or tablet they are a bar that scrolls sideways and stays in view.
- **AC4:** Every module uses the same template. A section whose design is not finalized shows "Coming Soon..." and says what will appear there. Requirements, endpoints and data notes that already exist in the stories are shown.
- **AC5:** All seven sections are filled for Login using AWS (Identity, version 1).
- **AC6:** Pages use the full width of the screen and work at 320, 390, 768, 1024, 1440 and 1920 pixels wide, in light and dark mode, with no sideways scrolling of the page.
- **AC7:** Old addresses keep working: `/demos` opens Products and `/demos/login` opens Login using AWS.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints. The pages are static and read their content from `app/products/data.ts` (generated from the stories in `docs/<product>/v<N>/EPICS.md`) and `app/products/identity.ts` (generated with `docs/services/identity/v1/`).
- **Database design:** No tables.

### 01SCALE-V1-E0-11 · Product vision page and flow diagram
As a hiring manager, I want one page that explains the whole product and shows where each component fits, so I understand the parts in context.
- **AC1:** In the Products menu and on the Products page, the group headings read "DocFlow Platform MVP1" and "DocFlow Platform MVP2". Choosing a heading opens the product vision page.
- **AC2:** The product vision page explains: what the product is, the problem and who it is for, why I am building it, why it is built from platform components, and what the end product will be (MVP1, MVP2, later).
- **AC3:** The page shows the whole flow as a diagram: Sign in → Upload → Extract → Review → Results → Pay → Deliver, with the component behind each step and what the step does. Each step opens that component's page.
- **AC4:** Every component page shows the same flow under its introduction, on every tab, with that component's step highlighted and the other steps visibly greyed out. The heading above it links to the vision page.
- **AC5:** A module that spans steps (for example web enrichment and chat correction) highlights each step it belongs to. MVP2 modules highlight the step they extend.
- **AC6:** On a phone every step is visible at once, so the highlighted step is never off-screen.
- **AC7:** The product name is defined in one place on the site, so a rename is a single edit. DocFlow is the working name, the same as in the design documents and API addresses.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints. The flow and the mapping of modules to steps live in `app/products/flow.tsx`.
- **Database design:** No tables.

### 01SCALE-V1-E0-14 · Market Outlook section on every module page
As a hiring manager, I want to see why each platform component matters in the market, so I can judge the product thinking behind it, not only the build.
- **AC1:** Every module page has a **Market Outlook** section, the first in its navigation, before Read Me (Nikhil's decision on PR #87). It covers four things: **how big the market is**, **why I am building this component**, **where I have used it** in my own work, and **the key market players**.
- **AC2:** Market size gives a figure, the year it refers to, and its source with a link (an analyst report, a public filing or a company's own statement). A figure without a source is not shown. Where sources disagree, the range is shown with each source.
- **AC3:** Key market players are listed with one line each on how they approach the problem (for Identity, for example, a managed service such as AWS Cognito, an identity platform such as Okta or Auth0, and a developer-first product such as Clerk), and where this component sits against them.
- **AC4:** "Why I am building this" and "Where I have used it" are Nikhil's own words, written in the first person. Claude may draft the research parts but never invents personal experience; until Nikhil writes those two parts, they show "Coming Soon...".
- **AC5:** Each module's market content lives with its design (`scripts/site/<key>_design.py` or a file beside it) and is generated into the page with `npm run site:data`, like every other section. A skill (`design-market-outlook`) states how to research it: sources to prefer, how to cite, how recent a figure must be, and what never to invent.
- **AC6:** The section shows the date it was last researched. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-15 · PRD Reference section on every module page
As a hiring manager, I want to trace each module back to the product requirements, so I can see that what was designed is what the product needed.
- **AC1:** Every module page has a **PRD Reference** section in its navigation, after Read Me. It lists the PRD sections the module implements (for example MVP1 PRD §8 Functional requirements and §12 Non-functional requirements for Upload), each with a link to that section of `docs/apps/docflow/v1/PRD.md` or `docs/apps/docflow/v2/PRD.md`.
- **AC2:** Each referenced requirement shows the stories that deliver it, so the trace runs PRD → story → design on one screen.
- **AC3:** A requirement the module's stories do not cover yet is listed as a gap, not hidden.
- **AC4:** The mapping is kept in one place per module and generated into the page with `npm run site:data`. When a PRD section or a story changes, the page data changes in the same PR.
- **AC5:** A module whose mapping is not done yet shows "Coming Soon...". The section works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-16 · MCP section on every module page
As a developer or an AI agent, I want to see each module's MCP tools on its page, so I know what an agent can do with the component and how to connect.
- **AC1:** Every module page has an **MCP** section in its navigation, after API Spec. It lists the module's MCP tools, generated from its API spec: the tool name (`<service>.<operationId>`), what it does, its inputs, the scope it needs, and the endpoint it mirrors.
- **AC2:** Operations an agent cannot complete alone are marked and explained: session-only actions (API keys, password, deleting the account) and payment, where the agent gets a `checkout_url` for a person to open (`CORE-V1-E0-06` AC5).
- **AC3:** The section shows how to connect: the service's own server (`POST /api/{service}/mcp`), the combined server at the gateway (`POST /api/mcp`), and a copyable client configuration that uses an API key from an environment variable, never a real key.
- **AC4:** It also states the limits that apply to agents: 10 requests a minute in total with an API key, so no batch use yet (decision on PR #64).
- **AC5:** Until a module's MCP server is built, the section shows its designed tools marked "Designed, not live". Once built, it reads the tool list from the live server's contract, so the page and the server cannot drift apart.
- **AC6:** A module with no designed endpoints shows "Coming Soon...". The section works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`) and design tooling; tools come from each service's API spec (`SERVICEKIT-V1-E0-05`, `CORE-V1-E0-06`)
- **API design:** No new endpoints. Reads each service's API spec now, and its `GET /api/{service}/v1/openapi.json` once built.
- **Database design:** No tables.

**Order and grouping of sections on a module page:** see `01SCALE-V1-E0-21`.

### 01SCALE-V1-E0-17 · Explain how token yield is calculated on the Token Costs dashboard
As a hiring manager, I want the Token Costs dashboard to explain how token yield is worked out, so I can trust the number and understand what a low yield means.
- **AC1:** The Token Costs tab shows the formula on a single line, under the totals: **Token yield = build ÷ (build + rework)**, with "How is this calculated?". It stays on one line on every screen. Selecting it, by tap, click or keyboard, opens the explanation below; selecting it again closes it (Nikhil's design, 19 Nov 2026).
- **AC2:** The explanation says what 100% and 50% mean, and explains the three steps in plain words: **measure** (every token of every request is read from the Claude Code session record, nothing estimated or typed by hand), **classify** (each request is labelled build, rework or scaffolding against a story, with each label's meaning; scaffolding is left out of a story's yield) and **compute** (per story, then across stories).
- **AC3:** It shows a worked example taken from the live data: one story's build and rework tokens and the resulting yield, generated by `npm run costs` so it never goes stale.
- **AC4:** It explains the two totals: token yield across stories (build ÷ build + rework), and the share of all tokens that went into kept story work (scaffolding included).
- **AC5:** It states the caveats: yield is on tokens, not dollars, and most tokens are cheap cache re-reads (the cost-based yield is shown beside it for comparison); the build/rework/scaffolding labels are my judgement, listed row by row in the ledger with a link to it; a request after a break of more than an hour carries the cost of reloading the conversation; and a low yield means a decision changed after work was done, not that the work was poor.
- **AC6:** The panel works from 320 to 1920 pixels wide, in light and dark mode, and its numbers come from `app/how-its-built/costs.ts`, never typed into the page.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-18 · A working journey on every module page ("Try it")
As a hiring manager, I want to click through a module's journey with its real screens, not only read about it, so I can judge the product experience in a minute.
- **AC1:** The User Journey section has a **Try it** mode beside the written journey. Each step is the module's real UI component, which I can click and type into; the written step for where I am is highlighted beside it.
- **AC2:** Before a service is built, Try it runs against a **mock of the service's API**, generated from its API spec and sample responses, with synthetic data only. Once the service is live, the same journey runs against the real API with test data, and the page says which.
- **AC3:** Try it covers the main journey and at least one failure from the journey's "When something goes wrong" table (for example an unsupported file, or a payment that's declined).
- **AC4:** No sign-up is needed, nothing is stored between visits, a **Reset** button starts again, and no real user's data is ever used (Nikhil's privacy rule).
- **AC5:** It works with touch and keyboard, from 320 to 1920 pixels wide, in light and dark mode. Where a step happens on an outside page (Cognito sign-in, Stripe Checkout), Try it shows a clearly labelled stand-in.
- **Sizes:** product S · engineering L
- **Service:** Site (`apps/web`) and each service's UI package; uses the design system (`CORE-V1-E0-19`)
- **API design:** No new endpoints. The mock answers exactly as each service's API spec says, and once live the page calls the gateway like any client.
- **Database design:** No tables.

**Status: DocFlow V1 built as a whole-journey prototype (22 Nov 2026).** It sits in DocFlow's User Journey section (`/products/docflow/user-journey#try-it`), with a Try it link on the Overview and a full-screen copy at `/products/docflow/try` (Nikhil's decision, 22 Nov 2026). It runs the journey from sign-in to download against an in-browser mock of each service's designed API, with the written journey highlighted beside it, an API-call log, Reset and three failures (an unsupported file, a failed extraction, a declined card), plus a failed check at Complete review. Its screens come from the services' UI packages (`packages/ui-identity`, `ui-upload`, `ui-extraction`, `ui-review`, `ui-payment`, `ui-delivery`, `SERVICEKIT-V1-E0-07` AC6), each calling only its own API through a client the app supplies. The per-module Try it in each service's User Journey section is still to build; the mock moves to service-kit's generator (`SERVICEKIT-V1-E0-07` AC10).

### 01SCALE-V1-E0-20 · Architecture & System Design section for every service and app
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
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`) and design tooling (skills and `scripts/site/`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-21 · Module page: section order and grouped navigation
As a visitor, I want the fifteen sections of a module page in a logical order and grouped, so I can find what I care about quickly, including on a phone.
- **AC1:** The sections are in this order, under four headings (Nikhil's decision on PR #87, Market Outlook first):
  - **Product:** Market Outlook, Read Me, PRD Reference, Requirement EPIC, Metrics, Monetization, GTM, Support (the last four from `01SCALE-V1-E0-27` to `01SCALE-V1-E0-30`);
  - **Design:** Architecture & System Design, User Journey (with Try it), UI Components (live);
  - **Interfaces:** API Spec, MCP;
  - **Data:** Data Model, Schema.
- **AC2:** On a desktop the headings appear in the left menu. On a phone or tablet, the sideways-scrolling bar keeps the same order, with each group's first section marking where the group starts.
- **AC3:** `/products/<module>` opens **Market Outlook**. Every section keeps its own address. The Read Me moves from `/products/<module>` to `/products/<module>/readme`, and `/products/<module>/market-outlook` redirects to `/products/<module>`.
- **AC4:** `CLAUDE.md` and story `01SCALE-V1-E0-10` are updated to describe the new order.
- **AC5:** **Two entry pages, one per audience (Nikhil's decision on PR #111).** `/products/<module>` (Market Outlook) is for market-facing visitors and is what the menu, the Products page, the vision page and the flow link to; it opens with one line for technical readers: "Building with this? Start with the Read Me →". The **Read Me** is the technical entry page: it opens with **At a glance**, a link to every Product section with one line each, and closes with **Go deeper**, a link to every Design, Interfaces and Data section. A section not written yet is still listed, marked "Coming soon". The Read Me links to these sections and never repeats their content.
- **AC6:** Technical entry points link to the Read Me (`/products/<module>/readme`): each service's README on GitHub now, and the API catalogue and the "Built on" panel (`01SCALE-V1-E0-24`) when they link to a module. Both link blocks are built from the one list of sections in `app/products/tabs.ts`, so a new section appears in them without extra work. `docs/process/DESIGN-RULES.md` and the `design-readme` skill say so.
- **Sizes:** product S · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-22 · Platform menu and Platform Core section
As a platform engineer or developer landing on any service, I want to see the shared components I have at my disposal, so I never rebuild what the platform already gives me.
- **AC1:** The site keeps four navigation items: **Home, Products, Platform, How It's Built**. Architecture is renamed **Platform** (`/architecture` redirects), with three items: **Platform Core**, **Platform Architecture** and **Apps Architecture** (`01SCALE-V1-E0-23`). Platform Core is not on the home page (Nikhil's decision on PR #87).
- **AC2:** **Platform Core** opens a catalogue of the shared components, each a submenu item: Gateway, Service template, Design system, API standards, Data standards, Agent access, Audit log, Monitoring, CI & deployment, Eval harness, Security baseline, and Site & docs template.
- **AC3:** Each card and page shows: its purpose, **what a service gets without rebuilding it**, how to use it (one short snippet), its version, its status, and the stories that build it. A component not designed yet shows "Coming Soon...".
- **AC4:** **API standards** and **Data standards** hold only the shared rules and tooling (error format, paging, idempotency, versioning, the generated OpenAPI contract and catalogue; one Neon project with a schema and role per service, the grants that stop cross-schema access, migrations, the PGlite test helper, ID, money and time conventions). They never list a service's own endpoints or tables; they link to them.
- **AC5:** Platform Core components have no Market Outlook, Monetization, GTM or Support sections: they are internal to the platform.
- **AC6:** Content is kept in a design source per component and generated with `npm run site:data`, like the module pages. `CLAUDE.md` (workflow item 5) and story `01SCALE-V1-E0-10` are updated to describe the new menu.
- **AC7:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-23 · Platform Architecture and Apps Architecture pages
As a hiring manager or an engineer, I want the architecture split into the platform and the apps built on it, so I can start from the whole and go down to any one service.
- **AC1:** **Platform Architecture** shows the overview from `docs/platform/architecture/ARCHITECTURE.md`: the gateway, how services call each other, events, service identity and the key decisions. Below it, it links to the architecture of each Platform Core component and to each service's Architecture & System Design section (`/products/<service>/architecture`, `01SCALE-V1-E0-20`).
- **AC2:** **Apps Architecture** lists the apps built from the services. For DocFlow it shows the order in which it calls the services, its process record and the end-to-end sequence diagrams, and links to DocFlow's own architecture section. Later apps (for example Procure-to-Pay, Order-to-Cash) show "Coming Soon...".
- **AC3:** Diagrams are generated from text, as in `01SCALE-V1-E0-20`; nothing is drawn by hand.
- **AC4:** It works from 320 to 1920 pixels wide, in light and dark mode, and diagrams stay readable on a phone.
- **Sizes:** product S · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-24 · "Built on" panel on every service and app page
As a developer, I want each service's page to show which Platform Core components it uses, so I can see at a glance what it gets for free and what it built itself.
- **AC1:** Every service and app page shows a **Built on** panel listing the Platform Core components it uses, each with the version it pins and a link to that component's page.
- **AC2:** Before a service is built, the list comes from its design source; once built, from its package manifest, so the panel cannot drift from the code.
- **AC3:** Each Platform Core page shows the reverse list: which services and apps use it, and at which version.
- **AC4:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-27 · Metrics section on every module page
As a hiring manager, I want to see how each module's success is measured, and how it is doing, so I can judge whether I think in outcomes.
- **AC1:** Every service and app page has a **Metrics** section in the Product group, after Requirement EPIC. It names one **north-star metric** and the few input metrics that drive it (for DocFlow, for example, the funnel: signed up → uploaded → extracted → reviewed → paid → delivered).
- **AC2:** It also shows service health (availability, error rate, p95 latency against the targets from `CORE-V1-E0-25`), LLM quality where it applies (from the evals, `docs/services/extraction/v1/EVALS.md`) and cost per unit (from Monetization).
- **AC3:** Each metric shows its target and a place for its actual value, which shows "Coming Soon..." until live values arrive. Numbers are aggregate counts only, never a user's data (Nikhil's rule; counts as decided on #81). Live values and the date moved to `01SCALE-V1-E0-57` (Nikhil, 1 Dec 2026).
- **AC4:** The choice of metrics and targets is Nikhil's. Claude may draft them; they are marked as a proposal until he approves.
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No new endpoints. How live numbers reach the page is decided in `01SCALE-V1-E0-57`.
- **Database design:** No tables.

**Status: built (1 Dec 2026).** Metrics for DocFlow and the six V1 services are written once in `scripts/site/metrics.py` (`npm run site:data` writes each product's `METRICS.md` and `app/products/metrics.generated.ts`) and shown on the DocFlow, module and service pages; approved by Nikhil on 1 Dec 2026 (AC4). Each metric names its industry basis, where its target comes from and the story that builds it. V2 modules still show "Coming Soon...". Engineering size reduced from M to S when live values moved to `01SCALE-V1-E0-57` (Nikhil, 1 Dec 2026). New stories from it: `EXTRACTION-V1-E3-18`, `EXTRACTION-V1-E3-19`, `DOCFLOW-V1-E5-13`, `01SCALE-V1-E0-57`.

### 01SCALE-V1-E0-57 · Live values on the Metrics sections
As a hiring manager, I want each metric to show how the product is actually doing, so I can see the targets are met, not just set.
- **AC1:** The open question is answered and recorded in `docs/01scale/v1/DECISIONS.md`: how each metric's measured value reaches the site (for example, each service's admin aggregates read when the site builds, or a metrics endpoint per service), how often it refreshes, and what the site may read.
- **AC2:** Once a module is live, every metric in its Metrics section shows its actual value and the date it was measured, beside its target, with a clear sign of whether the target is met. Before launch, or while a value is missing, it shows "Coming Soon...".
- **AC3:** Values are aggregate counts and rates only, never a user's data (Nikhil's rule; counts as decided on #81). Nothing on the page can identify a user, a document or a value.
- **AC4:** A value that cannot be read leaves the page working and shows "Coming Soon..." with no error.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`), reading the services' published aggregates
- **Depends on:** the stories that measure each metric, named in its "Built by" line: `CORE-V1-E0-25`, `DOCFLOW-V1-E12-07`, `DOCFLOW-V1-E5-13`, `EXTRACTION-V1-E3-05`, `EXTRACTION-V1-E3-19`, `REVIEW-V1-E4-04`.
- **API design:** Decided in AC1, in this story's product phase, before any code: no endpoint is designed ahead of it.
- **Database design:** No tables expected; to be confirmed in AC1.

Issue #376. Split from `01SCALE-V1-E0-27` AC3 on 1 Dec 2026 (Nikhil). **Status: not started.**

### 01SCALE-V1-E0-28 · Monetization section on every module page
As a hiring manager, I want to see how each module would make money and what it costs to run, so I can judge the business thinking behind it.
- **AC1:** Every service and app page has a **Monetization** section, after Metrics. It shows the **pricing model** (for example per document, per API call, per seat, with or without a free tier) and the price.
- **AC2:** It shows the **unit cost**, broken down (Claude tokens, AWS, Stripe fees, Vercel), and the margin. Measured costs come from the token ledger and provider bills; anything else is marked as an estimate with its assumption.
- **AC3:** It compares the price with the public pricing of the market players named in Market Outlook, each with a source link and the date it was checked.
- **AC4:** It says plainly that the demo runs in Stripe test mode, so no real money moves.
- **AC5:** Prices are Nikhil's decision. Claude may draft a proposal; it is marked as such until he approves. A price already decided in a story (Payment) is shown, not changed.
- **AC6:** A platform service used directly, not through an app, charges on its own. For LLM Extraction, the free tier is the daily quota of jobs a person starts themselves (`EXTRACTION-V1-E3-09`: 3 a day); the section shows it, and the paid plan beyond it once Nikhil sets its price. Jobs an app starts are paid for through the app (DocFlow: $5.00 a document). (Added 23 Nov 2026, Nikhil.)
- **Sizes:** product M · engineering XS
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-29 · GTM section on every module page
As a hiring manager, I want to see how each module would reach its customers, so I can judge the go-to-market thinking, not only the build.
- **AC1:** Every service and app page has a **GTM** section, after Monetization. It covers: the **target customer** (who buys and who uses it), the **positioning** against the players in Market Outlook, how developers and agents **find and adopt** it (docs, the API catalogue, MCP registries, marketplaces), and the **launch plan** and channels.
- **AC2:** It links its adoption steps to the Metrics funnel, so each GTM step has a number to watch.
- **AC3:** The positioning and launch plan are Nikhil's, written in the first person. Claude may draft research parts but never invents claims; until Nikhil writes them, they show "Coming Soon...".
- **Sizes:** product M · engineering XS
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-30 · Support section on every module page
As a user or a developer of a module, I want to know how to get help and fix common problems myself.
- **AC1:** Every service and app page has a **Support** section, the last in the Product group. It has: an FAQ; an **error guide** listing every error code in the module's API spec with what it means and how to fix it, generated from the design source so it never drifts; a link to live status (`GET /api/health`); and how to contact the owner.
- **AC2:** It states the support level honestly: a demo, best effort, no SLA.
- **AC3:** It states the API versioning and deprecation policy (`docs/platform/architecture/API-DESIGN.md`) and how a user asks for their data to be deleted (account deletion, `IDENTITY-V1-E1`).
- **AC4:** The contact address is **support@demystifysystems.com** (Nikhil's decision on PR #87); no personal address is shown. A support request never asks for document contents in a public channel (Nikhil's privacy rule).
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`) and design tooling
- **API design:** No endpoints.
- **Database design:** No tables.

**Design skill for the four Product sections:** a skill (`design-product-business`) states how to write Metrics, Monetization, GTM and Support: sources to prefer, how to cite, what is an estimate, and what never to invent.

### 01SCALE-V1-E0-31 · Costs tab on How It's Built
As a hiring manager, I want to see what the platform cost to build, what it costs to run, and the limits that keep it cheap, so I can judge its cost discipline.
- **AC1:** How It's Built has a fourth tab, **Costs**, the last in its menu (after Agents), at `/how-its-built/costs` (Nikhil's decision on PR #87).
- **AC2:** **Development cost:** the total from the token ledger at API rates, linking to Token Costs for the detail, and what is actually paid: Nikhil's subscriptions (Claude Pro, Vercel Pro, AWS credit). It says plainly that the ledger figure is what the tokens would cost at API rates, not what was paid.
- **AC3:** **Usage cost:** for each provider, what it bills for, what covers it and the monthly ceiling; and the cost of one extraction per model. Estimates are labelled as estimates until measured (`EXTRACTION-V1-E3-05`).
- **AC4:** **Constraints:** every limit that keeps the demo safe and cheap (rate limits, 20 extractions a day per user, the Claude budget and its fallback to Haiku, Stripe test mode, 30-day file retention), each with its reason and the story that sets it.
- **AC5:** The numbers live in one data file; when a decision changes in a story, the page changes in the same PR. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-32 · Products menu: apps and services
As a visitor, I want the Products menu to list the apps and the services by name, so I can open any product in one tap and find its versions on its page.
- **AC1:** The header stays Home, Products, Platform, How It's Built, and the Platform menu is unchanged. The Products menu has two lists: **Apps** (DocFlow, AutoRep, P2PFlow) and **Services** (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery). Two columns on wide screens; one list on a phone, Apps first (Nikhil's decision on PR #117, which replaced the menu by version).
- **AC2:** The menu shows no versions. An app's versions and a service's versions are independent: a V2 app can use a V1 service. Versions appear only on each app's and service's page (`01SCALE-V1-E0-33`, `01SCALE-V1-E0-34`).
- **AC3:** An app or service not designed yet stays in the menu, marked "Coming soon" (P2PFlow today).
- **AC4:** Each name is defined once in code (`app/products/apps.ts`), so a rename is one edit. Phases (MVP1, MVP2) stay as they are in story IDs, epics, labels and `CLAUDE.md`.
- **AC5:** Every module keeps its address, `/products/<module>`. The earlier addresses redirect: `/products/vision` and `/products/docflow-v1` to `/products/docflow`, `/products/docflow-v2` to `/products/docflow/v2`, and the same for AutoRep and P2PFlow.
- **AC6:** The menu opens on click or tap and works with the keyboard, from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-33 · A page for each app, with its versions
As a visitor, I want one page per app with a tab for each version, so I can see what each version does and which service versions it is built on.
- **AC1:** Each app has a page, `/products/<app>`, with a tab per version and its own address: `/products/docflow` (V1) and `/products/docflow/v2` (Nikhil's decision on PR #117: separate addresses, so a version can be linked directly).
- **AC2:** DocFlow V1 shows the product vision content. DocFlow V2 and AutoRep V1 show an introduction, the flow and the modules in it. AutoRep V2 and both P2PFlow versions show "Coming Soon..." with one line on what will appear.
- **AC3:** Each version tab has a **Built on** table: every service it uses and **which version** of that service, each linking to that service's page at that version. The service versions are set per app version in `apps.ts`, so a V2 app can use a V1 service. A service version not decided yet shows **TBD**, the default; it is never assumed (Nikhil's decision on PR #118). DocFlow V1 and AutoRep V1 are built on V1 services; DocFlow V2's versions are TBD.
- **AC4:** The Products page (`/products`) lists the same apps and services as the menu.
- **AC5:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-34 · A page for each service, with its versions
As a developer, I want one page per platform service with its versions, so I can see what each version offers, which apps use it, and how it evolves.
- **AC1:** Each of the six services has a page, `/products/services/<service>`, with a tab per version that has modules: `/products/services/identity` (V1) and `/products/services/identity/v2`. A service with no V2 module yet (Upload) has only V1. A service's version is its modules' phase: MVP1 is V1, MVP2 is V2.
- **AC2:** Each version tab lists its modules, each linking to its module page, and **Used by**: the app versions that use this version of the service.
- **AC3:** The page shows the service's evolution path from ARCHITECTURE.md §8, and says in one line that a new product version keeps the same API contract (for example Identity V2 still answers on `/api/identity/v1`). The steps of the path are numbered as steps, not versions, so they are not confused with the V1 and V2 tabs.
- **AC4:** Services and Platform Core stay separate and link to each other: Services are the products a developer or an app uses; Platform Core is what they are built on.
- **AC5:** Module pages show their service and version in the header ("Identity V1"), linking to that service page.
- **AC6:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-35 · A flow for each app, highlighted on every module that takes part
As a visitor on a module page, I want to see every app that uses this module and where, so reuse across apps is visible.
- **AC1:** `app/products/flow.tsx` holds a flow per app, not only DocFlow's: each app's steps and which modules belong to each step. AutoRep's flow follows its PRD; P2PFlow has none until it is designed.
- **AC2:** A module page shows the flow of every app that uses the module, with the module's step highlighted in each. For example Human Review is highlighted in DocFlow and in AutoRep.
- **AC3:** A module that no app is built on yet (for example every V2 module today) shows **Used by: TBD** in place of a flow band, and so does a service version's **Used by** on its service page (Nikhil's decision on PR #118).
- **AC4:** `CLAUDE.md` (workflow item 5) says a new module must be added to a step in the flow of every app that uses it.
- **AC5:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Note (23 Nov 2026):** the bands are hidden on module pages for now (`01SCALE-V1-E0-53`); the flows stay in `app/products/flow.tsx`.

### 01SCALE-V1-E0-36 · Home page cover, order and snapshot
As a hiring manager landing on 01scale, I want one picture of what Nikhil built across his career, then who he is and what the site is, so I understand his strengths before opening any product.
- **AC1:** The home page opens with a name strip, "Nikhil Shrivastava · Platform & AI Product Leader", and the cover titled "Apps & platforms I launched, enabled and scaled", from Nikhil's own summary graphic: **Embedded Products Platform**, **Integration Platform (iPaaS)** and **Data & AI APIs** (Nikhil's decisions on PR #119).
- **AC2:** Each area shows its apps (the app layer), the platform capabilities under them (the platform layer) and Nikhil's functional expertise, with a legend and arcs that link the expertise across areas. The areas' figures are in the numbers section (`01SCALE-V1-E0-37`), not on the cover.
- **AC3:** The order is: name strip and cover, hero headline, snapshot (three cards in one row: Who I am, Who this site is for, What this site is; wording approved by Nikhil on 22 Nov 2026), then `01SCALE-V1-E0-37` to `01SCALE-V1-E0-42`: numbers, brands, responsibilities, academics, recommendations, LinkedIn, contact.
- **AC4:** The cover is part of the page, not an image: readable from 320 to 1920 pixels wide, in light and dark mode. On a phone the areas stack and the arcs are hidden.
- **AC5:** All home page words and figures live in one data file, `app/home/profile.ts`. Where Nikhil's résumés differ, his answers on PR #119 decide.
- **Sizes:** product S · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-37 · In numbers
- **AC1:** Eight figures with a label and a source: $100M+ GTV in 18 months, $4M+ platform ARR, 300K+ partners self-integrating, +20–40% quote-to-bind, 1B+ regulated transactions a year, 6 months → 2–4 weeks product launches, 50+ engineers led, 17+ years.
- **AC2:** Four columns on a desktop, two on a phone. No count-up animation.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-38 · Companies worked for
- **AC1:** Three companies only: GovOS (now Neumo), TraceLink and Chubb, as logo tiles under the title "Companies worked for" (Nikhil's decisions on PR #119). Logos are the files Nikhil supplied, kept in the repository (`public/logos/`), not loaded from another site.
- **AC2:** Tapping a company shows the role and dates, then what Nikhil owned there (`01SCALE-V1-E0-39`), in the same section. No list of results: the figures are in the numbers section.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-39 · What I owned, per company
- **AC1:** Shown inside the open company of `01SCALE-V1-E0-38` (the two sections were merged on PR #119) as cards: **Products I owned and enabled**, **Product areas I owned**, **Commercial**, **Technical & delivery**, **Delivery mode** and **Domain knowledge**; GovOS also has **Customer management**.
- **AC2:** Each company's products are split into **Enterprise SaaS** and **Platform** (Nikhil's wording on PR #120 follow-up). GovOS: Enterprise SaaS is Tax, Search, Records, Submit Online, No Code Builder (his fictional names for BLT, CS, CR, eSub and Studio), Payments and ID Verification; Platform is Authentication, Gateway, Tenant, Notification, Audit, LLM, Reporting, Provisioning, Playground. TraceLink: Enterprise SaaS is XTT, Integrations, Network Administration, MINT, Compliance (US DSCSA and global equivalents) and EDI; Platform is B2B Messaging, Canonical Data Models, Transformations and Network Objects. Chubb: Enterprise SaaS is Instant Quote, Underwriter AI Assistant, Embeddable Insurance and Chubb Studio; Platform is APIs and MLOps. GovOS's product areas include 0→1, monetization and pricing (take rates, seat rates, subscriptions, annual billing). Commercial enablement covers the CRO, CFO, COO and CCO functions.
- **AC3:** A part that 01scale rebuilds links to its page here, marked ↗.
- **AC4:** It works with touch and keyboard, from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-40 · Academics
- **AC1:** Four cards with no years, each with the university's logo (files supplied by Nikhil, in `public/logos/`): New York University (M.S., Management), The George Washington University (D.Eng, Systems Engineering/AI (ABD), Nikhil's wording on PR #119), MIT (Building AI Products & Services, MIT Professional Education) and RGPV (RGTU, its English name) (B.S., Computer Science & Engineering). Certifications as chips.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-41 · What leaders say (recommendations)
- **AC1:** Six recommendations from LinkedIn, as on Nikhil's other site: the quote, the recommender's role and company, and "via LinkedIn". No names and no photos.
- **AC2:** Cards, all visible (three columns on a desktop, one on a phone), not an auto-scrolling carousel.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-42 · LinkedIn and contact
- **AC1:** A LinkedIn card with Nikhil's headline, his published articles, and links to his profile and articles. No embedded feed, so no LinkedIn scripts or cookies on the site.
- **AC2:** Contact is a LinkedIn message: a "Message me on LinkedIn" button that opens his profile. No form and no phone number.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-43 · Platform Architecture diagram: apps in one row, and what the services run on
As a visitor on Platform Architecture, I want the diagram to show every business app at a glance and what the platform runs on, so the whole stack is visible in one picture.
- **AC1:** The business apps (DocFlow, AutoRep, P2PFlow, Order-to-Cash) sit in one row, as smaller cards, from tablet width up; two per row on a phone. The label reads "Business apps / Enterprise SaaS" (Nikhil's request, 22 Nov 2026).
- **AC2:** Below the platform services, one card, **IaaS & PaaS**, shows what they run on: Vercel (hosting and functions), AWS (S3 storage, Lambda, Cognito) and Neon (Postgres), from the decisions in ARCHITECTURE.md.
- **AC3:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-45 · Total tokens so far on the Token Costs tab
As a hiring manager, I want to see how many tokens 01scale has used so far beside what they cost, so I can judge the scale of the work, not only its price (Nikhil's request, 22 Nov 2026).
- **AC1:** The row of totals on the Token Costs tab reads Total so far (the cost) first, then **Total tokens so far**, then Build, Rework, Scaffolding and Token yield across stories (order set by Nikhil on PR #138).
- **AC2:** The figure is every token of every recorded request, scaffolding included and cache re-reads included, the same total as `TOKEN-COSTS.md`. It comes from `app/how-its-built/costs.ts` (`totals.tokens`, generated by `npm run costs`), never typed into the page, and is shown in millions (for example 555.6M).
- **AC3:** The row works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-46 · Expensive Mistakes tab: lessons with their measured cost
As a hiring manager, I want to read the mistakes Nikhil paid for, what each cost and what he does differently now, so I can judge how he learns, not only what he built (Nikhil's request, 22 Nov 2026).
- **AC1:** How It's Built has a sixth tab, **Expensive Mistakes**, at `/how-its-built/expensive-mistakes`, in the tab bar and the header menu. The name was chosen over "Lessons Learned" for being catchy and honest.
- **AC2:** The tab has two sections: **In this project**, with a card per mistake (title, cost, one line, link), and **From my career**, showing "Coming Soon..." until Nikhil writes them. Career lessons are never drafted without him.
- **AC3:** Each mistake has its own article at `/how-its-built/expensive-mistakes/<slug>`, no longer than one A4 page, with four parts: What happened, What it cost, Why it happened, What I do now, plus links to the evidence.
- **AC4:** The first four articles, from this project's ledger: *Designed before the split* (redoing every story's API and database design for separate services), *Built before the words were final* (home page wording settled on the live page), *The cold-cache tax* (requests after a break of more than an hour) and *Merged too soon* (#119 and #120 merged before their last commits).
- **AC5:** Every cost in an article comes from `app/how-its-built/costs.ts` (`mistakes`, worked out by `npm run costs` from `docs/process/token-ledger.json`), never typed into the page.
- **AC6:** The tab and articles work from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-47 · Payments lessons on the Expensive Mistakes tab
As a hiring manager, I want to read what Nikhil learned the hard way in the domains he led, in his own published words, so I can judge his judgement from real work before 01scale (Nikhil's request, 22 Nov 2026).
- **AC1:** The Expensive Mistakes tab has a third section, **Payments**, after **From my career**. Everything about payments goes under that one heading, with no "Lessons Learned" layer above it (Nikhil, PR #142); a later domain gets its own heading the same way.
- **AC2:** Under Payments, one card for the LinkedIn article *Beyond the Happy Path: 10 Lessons from Building Embedded Payments in Vertical SaaS* (title, "LinkedIn · 3 Nov 2026", link) opens `/how-its-built/expensive-mistakes/beyond-the-happy-path`.
- **AC3:** The page shows the article verbatim from one Markdown file, `content/articles/beyond-the-happy-path.md`, rendered at build time; the text is Nikhil's and is never edited, summarized or drafted. Until the file has text, the page shows "Coming Soon...". Only formatting is added: the section and lesson titles become headings, bullets become lists, "What to do:" is bold and each source's title links to it; the LinkedIn byline is left out because the page shows the title and source. Three wording fixes were approved by Nikhil on PR #142: NACHA in capitals throughout, "Stripe Connect and Worldpay for Platforms," for the hashtags in Lesson 1, and "day one" for "day-1".
- **AC4:** The page says "Originally published on LinkedIn, 3 Nov 2026" with a link to the original post, defined once with the article in `app/how-its-built/articles.ts`.
- **AC5:** The section and page work from 320 to 1920 pixels wide, in light and dark mode.
- **AC6:** Each section of the article (every `##` heading in the Markdown) folds under its heading and starts closed; the introduction always shows (Nikhil, PR #142).
- **AC7:** Text on every page of the site runs the full width of the screen on every device, like grids and tables: no reading-width caps on paragraphs, notes, lists or lead text (Nikhil, PR #142).
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-48 · App pages with the module side menu
As a visitor, I want an app's page to have the same side menu as a module page, so I can find its overview, design, interfaces and data in the same places everywhere (Nikhil's decisions, 22 Nov 2026: Option A).
- **AC1:** DocFlow V1 and AutoRep V1 show the module page's side menu: the same four groups (Product, Design, Interfaces, Data) and fifteen sections, plus two sections only apps have: **Overview**, first under Product, and **Built On**, second under Design.
- **AC2:** Overview is the landing page. Today's app content moves into the menu, unchanged: Overview holds what the app is and why (DocFlow: what the product is, why I am building it, the end product, what each step adds over time; AutoRep: its diagram, summary and documents); User Journey holds the flow; Built On holds why platform components (DocFlow), the modules in the flow and the service versions it is built on.
- **AC3:** PRD Reference and Requirement EPIC link to the app's PRD and stories (DocFlow: the MVP1 PRD and the stories DocFlow owns; AutoRep: its PRD and epics). Every other section shows "Coming Soon..." until it is designed; no content is invented.
- **AC4:** Addresses: `/products/<app>` is V1's Overview, `/products/<app>/<section>` a V1 section, `/products/<app>/v2` V2. Every current address still works. The version tabs stay above the menu.
- **AC5:** DocFlow V2, AutoRep V2 and the apps not designed yet (P2PFlow) stay as one "Coming Soon..." page with their Built On table, until they are designed. Service pages are out of scope.
- **AC6:** The pages work from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-49 · Section menu on phones, and Previous / Next
As a visitor on a phone, I want to reach any section of a module or app page without swiping along a long row, and to read on to the next section, so the pages are as easy to use as on a desktop (Nikhil's decision, 22 Nov 2026: Option A with Previous / Next).
- **AC1:** Below desktop width, module and app pages show one **Sections** button instead of the row of sections. It shows the current group and section, stays in view under the header, and opens the whole list grouped under its four headings, so any section is two taps away with no sideways swiping. It closes on the page it opens.
- **AC2:** It works without JavaScript (an HTML `details` element), by keyboard, with a visible focus, and the list scrolls inside itself when it is taller than the screen.
- **AC3:** At desktop width the side menu is unchanged.
- **AC4:** Every section ends with **Previous** and **Next** links to the sections before and after it, in menu order; the first has no Previous and the last no Next.
- **AC5:** Module and app pages share one menu component, so they cannot drift apart. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-50 · One Overview for every app
As a visitor, I want every app's Overview to answer the same questions in the same order and look the same, so I can compare DocFlow, AutoRep and the apps that follow without learning a new page each time (Nikhil's request, 23 Nov 2026).
- **AC1:** Every designed app version's Overview (`/products/<app>`) is built from one shared component and shows these sections, in this order and with these headings:
  1. **The problem**: what goes wrong today and for whom, in two or three sentences.
  2. **Who it is for**: the primary persona and, if there is one, the secondary persona, each on its own card (name, role, what they need, what they distrust).
  3. **What the product is**: what the app does, in plain words, end to end.
  4. **High-level design**: the app's design diagram inside a card that can be opened and closed, **closed by default** (an HTML `details` element, so it works without JavaScript and by keyboard). Closed, it shows its title and one line on what it contains.
  5. **What each step adds over time**: every step of the app's flow, with what it does in V1 and what it adds in V2.
  6. **What the end product will be**: one card for V1 and one for V2, about this app only. Nothing about the platform, other apps or later versions (the DocFlow "Later" card goes; platform reuse stays in Built On and on the Platform pages). The V1 card ends with one **Not in V1** line: the PRD's non-goals for this app (Nikhil's decision, 23 Nov 2026).
- **AC2:** "Why I am building this" is removed from DocFlow's Overview and is not part of the template.
- **AC3:** A **Try it** callout sits above section 1 on every app. With a clickable prototype it links to it (DocFlow today); without one it says "Coming Soon..." and what will be there (AutoRep until demo mode exists, `AUTOREP-V1-E6-01`) (Nikhil's decision, 23 Nov 2026).
- **AC4:** Each app supplies only data (problem, personas, what it is, diagram, steps, V1 and V2 cards), in one file per app; the component decides layout and order. A section whose content is not written yet shows "Coming Soon..."; nothing is invented. Content comes from the app's PRD (Problem, Users, Scope, Release plan; for DocFlow `docs/apps/docflow/v1/PRD.md` and `MVP2-PRD.md`, for AutoRep `docs/apps/autorep/v1/PRD.md`), and Nikhil approves the wording before the page is built.
- **AC5:** DocFlow V1 and AutoRep V1 both move to the template. AutoRep's existing diagram (`AUTOREP-V1-E6-03`) moves into section 4, closed by default. AutoRep's links to its PRD, stories and decisions move out of the Overview to PRD Reference and Requirement EPIC.
- **AC6:** Every future app uses the template; CLAUDE.md says so. A new app cannot get a side-menu Overview any other way.
- **AC7:** It works from 320 to 1920 pixels wide, in light and dark mode; on a phone the persona and version cards stack.
- **Sizes:** product M · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-51 · DocFlow high-level design diagram
As a visitor opening DocFlow, I want one picture of how it works, like AutoRep's, so I understand the steps, the services behind them and what it runs on before reading the details.
- **AC1:** DocFlow V1's Overview shows the diagram in the High-level design card (`01SCALE-V1-E0-50`, section 4), closed by default, laid out like AutoRep's (`AUTOREP-V1-E6-03`): a title and the steps (the seven steps of its flow in `app/products/flow.tsx`: Sign in → Upload → Extract → Review → Results → Pay → Deliver); **Inputs**, **DocFlow's orchestration** and **Outputs** side by side; then **Data & infrastructure**, **Platform services used** and the **End-to-end flow**.
- **AC2:** Its content follows `docs/apps/docflow/v1/PRD.md` and `docs/platform/architecture/ARCHITECTURE.md`: inputs are the user's invoice (PDF or image) and the test account; DocFlow holds only the order of the steps and its process record; low-confidence fields go to Human Review; payment is Stripe Checkout in test mode; outputs are JSON and CSV by download and email; it runs on Vercel with Neon Postgres (a schema per service), private S3 and the Claude API inside Extraction. Each platform service names its version and links to its page.
- **AC3:** The orchestration shows both branches after extraction: every field confident, straight to the locked preview; some fields low-confidence, to Human Review first.
- **AC4:** It is part of the page, not an image, and shares its building blocks with AutoRep's diagram, so the two look the same. It is readable from 320 to 1920 pixels wide, in light and dark mode; on a phone the columns stack.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E0-52 · Design system page shows the components
As a hiring manager, I want the Design system page under Platform Core to show the components, not only describe them, so I can see the shared design at a glance and reach every service's components from one place.
- **AC1:** Platform › Platform Core › Design system (`/platform/core/design-system`) shows `@01scale/ui-core`'s base components live, in their states (button variants and loading, input with hint and error, select, checkbox, card, badges in each tone, alert in each tone, progress bar, skeleton, spinner, tabs, a dialog opened by a button, a toast shown by a button), from the package itself, in light and dark mode, with the package's version.
- **AC2:** A **Service components** list has a card per service package (`ui-identity`, `ui-upload`, `ui-extraction`, `ui-review`, `ui-payment`, `ui-delivery`) and DocFlow's page sections, each with its version, its number of components and a link to its module's UI Components gallery (`/products/<module>/ui-components`). The service galleries are not copied onto this page: each component keeps one gallery.
- **AC3:** Versions and component counts are read from the packages and the design data, never typed by hand, so the page cannot go stale.
- **AC4:** Works from 320 to 1920 pixels wide, in light and dark mode; keyboard reachable; nothing opens by itself.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`); Platform Core content in `scripts/site/platform_core.py`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#182). The page shows `@01scale/ui-core`'s base components live with a Light / Dark / My system switch (ui-core 0.1.2 lets `data-theme` theme one part of a page), then a card per service package and DocFlow's page sections with version, component count and gallery links, read from `package.json` and the design data.**

### 01SCALE-V1-E0-53 · Hide the app flow bands on module pages
As a visitor on a module page, I want to reach the module's content straight away, not scroll past a flow band per app, because where the module sits is already clear from its name and the app pages (Nikhil's request, 23 Nov 2026).
- **AC1:** No module page (`/products/<module>`, every service, V1 and V2) shows the "Where this component sits in the flow" bands from `01SCALE-V1-E0-35`, nor the "Used by: TBD" band, on any screen size (phone, tablet, laptop, desktop).
- **AC2:** The bands are hidden, not deleted: one switch in the module page turns them back on, and `appsUsing` and `Flow` stay in `app/products/flow.tsx`. App pages keep their flow, and each service page (`/products/services/<service>`) keeps its **Used by** list, "TBD" included (Nikhil, 23 Nov 2026).
- **AC3:** Nothing else on module pages changes: hero, section menu and sections render as before, from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#186). `SHOW_FLOW_BANDS = false` in the module page hides both bands; app pages keep their flow.**

### 01SCALE-V1-E0-54 · Roadmap tab on How It's Built
As a hiring manager, I want to see what is left to build and in what order, with the reasons, so I can judge how the work is planned by dependency, size and value, not only what is done.
- **AC1:** How It's Built has a **Roadmap** tab (`/how-its-built/roadmap`), in the menu and tabs in `app/how-its-built/tabs.ts`, after Total Cost. CLAUDE.md (step 5) and the README name seven tabs in the same PR.
- **AC2:** It shows the waves of the main path (Foundation, Identity and app shell, Upload, Extraction, Review, Outputs and payment, Delivery), then the side tracks and Later, each with its stories in order, their size, person-days, value and why it is there, as in `docs/process/ROADMAP.md`. Each story links to its GitHub issue.
- **AC3:** The page is generated from `docs/process/ROADMAP.md` and the sizes and status in the epics files by a script, never typed by hand: a story marked built shows as done, and the totals (stories, person-days, per wave and overall) are worked out, so the page cannot drift from the docs.
- **AC4:** It names the critical path (SERVICEKIT-V1-E0-07, then the waves in order) and the biggest risks, and says the dependencies come from the stories and the build order in CLAUDE.md.
- **AC5:** Works from 320 to 1920 pixels wide, in light and dark mode; on a phone the waves stack as cards; keyboard reachable.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`) and `scripts/`
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#188). `npm run roadmap` (`scripts/site/roadmap.py`, now `roadmap:v1` and `scripts/site/roadmap_v1.py`) reads ROADMAP.md (now `docs/process/roadmap/v1/`), the epics files and the done list in `docs/process/cost-model.json` into `app/how-its-built/roadmap.ts`, and stops if a day count typed in ROADMAP.md does not match the sizes. Issue numbers come from GitHub when online and are kept from the last run when offline.**

### 01SCALE-V1-E0-56 · Expensive mistake: named by phase, not by product
As a hiring manager, I want to read what renaming every story, document and issue cost and why it was needed, so I can judge how Nikhil learns from a structural mistake (Nikhil's request, 28 Nov 2026; rewritten after the second rename).
- **AC1:** The Expensive Mistakes tab has a fifth article in **In this project**, *Named by phase, not by product*, at `/how-its-built/expensive-mistakes/named-by-phase`, with the same four parts as the others (What happened, What it cost, Why it happened, What I do now) and links to the evidence, no longer than one A4 page (`01SCALE-V1-E0-46`).
- **AC2:** It is about both renames: `CORE-V1-E0-44` (PR #273), which moved story IDs from release phase (`MVP1-E3-02`) to product and version, and `CORE-V1-E0-57` (PR #275), which made each service and core component a product of its own the same day. It covers the cost of deciding the first on 22 Nov 2026, building it on 28 Nov, and the second rename.
- **AC3:** Every figure in it comes from generated data, never typed into the page: the token cost and tokens from `app/how-its-built/costs.ts` (`mistakes.namedByPhase`, worked out by `npm run costs` from the ledger rows of `CORE-V1-E0-44`), and what a human team would have spent on `CORE-V1-E0-44` from `app/how-its-built/human-costs.ts` (`npm run human-costs`, with its assumed rate). Counts of stories, files and issues come from the story and its PR.
- **AC4:** The article works from 320 to 1920 pixels wide, in light and dark mode.
- **AC5:** "Why it happened" gives Nikhil's reason (PR #275): as a platform product manager his product thinking evolved, and he changed the naming strategy with the product strategy; thinking about naming conventions at the beginning would have avoided the expensive rework.
- **AC6:** It names the decisions that caused the rework (Nikhil, 28 Nov 2026): IDs by release phase; documents filed by type instead of by product; a rename decided and left waiting for six days; a first rename that grouped the services as one release against the architecture's own principle; shared documents named after one app.
- **AC7:** The article's cost line, on its card and under its title, shows the total tokens used, their cost and what a human team would have cost (for example "86.6M tokens, $51.41; about $23,000 for a human team"; Nikhil on PR #279).
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#274), 28 Nov 2026,** after the second rename.

### 01SCALE-V1-E0-58 · 60-second intro video on Home
As a hiring manager, I want a 60-second guided tour of the site on Home, so I can understand what it is, who built it and how it is organised before choosing where to look (Nikhil's request, 4 Dec 2026).
- **AC1 · Script:** the narration is the nine lines Nikhil approved on 4 Dec 2026, kept in one file, `scripts/video/script.json`. Changing a line means editing that file and re-recording, never editing the video by hand.
- **AC2 · Recording:** one command, `npm run video`, records each scene from the real pages of a local build in a headless browser at 1920×1080, in light and in dark mode, with a synthetic voice (Kokoro, an open-source voice model run locally, so the script is not sent to any outside service) and burned-in captions, and writes two MP4s of about 60 seconds. Each scene shows the page its line is about. The end card reads "Platform & Apps Portfolio" with "API-first · MCP for agents · Designed for humans & agents" under it, and has no domain name.
- **AC3 · Size:** each MP4 is encoded for the web at 1080p, 6 MB or less.
- **AC4 · Storage:** the MP4s are stored in **Vercel Blob**, not in git. Each recording gets its own file name (for example `intro/v3-light.mp4`), so browsers and the CDN never serve an old cut. The repository keeps only the recording script, the narration, a small poster image per theme in `public/`, and the two Blob URLs in one file, `app/home/intro-video.ts`.
- **AC5 · Upload from any device:** a GitHub Action run by hand (`workflow_dispatch`) records the video, uploads it to Blob with the `BLOB_READ_WRITE_TOKEN` secret and opens a PR that updates the URLs in `app/home/intro-video.ts`, so Nikhil can re-record from any device (laptop, tablet or phone) by starting the Action and merging the PR, with no recording tools installed. The token is never in the repository or a log.
- **AC6 · Placement:** the player sits in the Home hero "Working prototypes, built hands-on", next to the text on desktop and under it on a phone, labelled "Watch the 60-second tour". It is not added to the top navigation.
- **AC7 · Player:** it shows the poster and downloads nothing until someone presses play (`preload="none"`), never autoplays, uses the browser's native controls with sound on when played (captions are burned in, so it also works muted), plays the dark version in dark mode and the light one in light mode (`<source media="(prefers-color-scheme: dark)">`), and is reachable and playable by keyboard with a label for screen readers.
- **AC8 · Failure:** if Blob cannot be reached, the hero still renders, with the poster and a plain "Video unavailable" note; nothing else on Home depends on the video. Until the first upload (no URLs in `app/home/intro-video.ts`), the player is not shown.
- **AC9 · Layout:** works from 320 to 1920 pixels wide, in light and dark mode, without pushing the page sideways.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`), `scripts/video/`, GitHub Actions
- **API design:** No endpoints.
- **Database design:** No tables. Vercel Blob holds two public files per recording.
- **Depends on:** Nikhil creates a Blob store in the Vercel project and adds `BLOB_READ_WRITE_TOKEN` as a GitHub Actions secret (one-off).
- **Out of scope:** uploading to YouTube and LinkedIn (Nikhil does that by hand from the MP4), adaptive streaming, subtitle files.

Issue #378. **Status: built (5 Dec 2026).** Story approved by Nikhil on 4 Dec 2026. PRs #381 (recording, upload workflow, Home player), #383 (Inter on the runner, 6 MB guard, token check), #384 (first recording, live on Home) and the follow-up that makes Inter the runner's default font for the pages. A recording is replaced by running the **Intro video** workflow and merging its PR.

### 01SCALE-V1-E0-59 · Expensive mistake: the agent built a pipeline before I shipped once
As a hiring manager, I want to read what it cost when Claude Code automated the intro video's publishing before the finished video had shipped once, so I can judge how Nikhil spots and corrects an agent's over-engineering (Nikhil's request, 5 Dec 2026).
- **AC1:** The Expensive Mistakes tab has a sixth article in **In this project**, *The agent built a pipeline before I shipped once*, at `/how-its-built/expensive-mistakes/pipeline-before-shipping`, with the same four parts as the others (What happened, What it cost, Why it happened, What I do now), links to the evidence (PRs #381, #383, #384, #385, #386 and the workflow runs), and no longer than one A4 page (`01SCALE-V1-E0-46`).
- **AC2:** It says plainly that the two finished MP4s existed and could have been uploaded to Vercel Blob by hand, with their URLs pasted into `app/home/intro-video.ts`; that Claude did not offer this and built the recording script, GitHub Action, secret and upload pipeline instead; and that Nikhil found the simple path only by asking why the video needed recording again.
- **AC3:** Every figure comes from generated data, never typed into the page. The automation's token cost comes from `app/how-its-built/costs.ts` (`mistakes.pipelineBeforeShipping`), worked out by `npm run costs` from the ledger rows tagged `"mistake": "pipeline-before-shipping"`; a request that did both the video and the automation carries a `mistakeShare` and a note, like `productShare`. The video's own cost is the rest of `01SCALE-V1-E0-58`'s rows, and the human-team estimate comes from `npm run human-costs`.
- **AC4:** "Why it happened" names the causes: automation built for later releases before the first one shipped; one plan offered as the only way, with no options; the agent's own network limits assumed to be Nikhil's; a new environment that rebuilt an approved artifact differently (the font, the size); and Nikhil not asking for the simplest path.
- **AC5:** "What I do now": ask for the manual way to ship before approving a pipeline; ship by hand first and automate on the repeat; publish the approved artifact itself; separate the agent's limits from his own.
- **AC6:** The cost line on its card and under its title shows the automation's tokens and cost, and what a human team would have cost, as in AC7 of `01SCALE-V1-E0-56`.
- **AC7:** It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`) and repository tooling (`scripts/costs/build_costs.py`)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #387. **Status: built (6 Dec 2026).** PR #388.

### 01SCALE-V1-E0-60 · The tour page, a link to share the intro video
**Persona: the hiring manager.** A VP, director or head of product hiring a platform product leader (platform, APIs, identity, payments, AI). They get the link from Nick in an email or a LinkedIn message, often open it on a phone between meetings, and give it a minute or two to decide whether a call is worth their time. They have seen many portfolios of slides and screenshots; they have not met Nick.

As a hiring manager, I want one link that opens straight to a 60-second tour of Nick's work, with a clear way to go deeper or get in touch, so I can judge in a couple of minutes whether he can lead a platform and builds with AI himself, and decide whether to talk to him (Nikhil's request, 5 Dec 2026).

**What the hiring manager wants to see, and where the page answers it:**
1. **Who Nick is and at what level** (a platform and AI product leader, 17+ years, fintech and regulated systems): the video's opening lines.
2. **Proof he builds, not only describes:** working prototypes on a live site, shown in the video and one click away in **Explore the products**.
3. **Platform thinking:** independent services reused by several apps, API-first, MCP for agents, designed for humans and agents: the video's middle lines and **See the platform architecture**.
4. **How he works with AI, with judgment:** how the site is built with Claude Code, what it costs in tokens and the mistakes he records openly: **See how it's built**.
5. **A next step without friction:** **Message me on LinkedIn**, the same contact as on Home.
6. **Respect for their time:** the video plays at once, with no sign-up, no cookie wall and no autoplay with sound; it works muted (captions) and on a phone.

- **AC1 · Address:** the page is at `/tour` (01scale.com/tour). Nikhil chose `/tour` on 5 Dec 2026: it is easy to say and type, it follows the site's lower-case naming, and it stays right if the video's length changes. It is not added to the top navigation; Home's player stays where it is.
- **AC2 · Same video, nothing new published:** the page plays the recording already live on Home, from the URLs in `app/home/intro-video.ts`, through the same player component (`app/home/intro-player.tsx`): poster first, nothing downloaded until play, no autoplay, dark recording in dark mode and light in light mode. Re-recording with the **Intro video** workflow updates Home and `/tour` together. No new upload, recording or workflow (the lesson of `01SCALE-V1-E0-59`).
- **AC3 · Page, in the order the hiring manager needs it:** a heading "01scale in 60 seconds"; one line under it in the end card's words (a platform and apps portfolio, API-first, with MCP, designed for humans and agents); the video, the first thing a phone shows without scrolling; then three links to go deeper, **Explore the products** (`/products`), **See the platform architecture** (`/platform/architecture`) and **See how it's built** (`/how-its-built`); then **Message me on LinkedIn**, reusing `contact` from `app/home/profile.ts`. The site's normal header and footer stay, so they can go anywhere from it.
- **AC4 · Link preview:** the page has its own title ("01scale in 60 seconds"), description and Open Graph and Twitter card metadata, with an image made from the video's light poster at 1200×630, so a link pasted into email, LinkedIn or Slack shows the title, the line and the image. The absolute URLs use `https://www.01scale.com`.
- **AC5 · Failure:** if Blob cannot be reached, the page still renders with the poster, the "Video unavailable" note, the links and the contact button. If no recording is set in `app/home/intro-video.ts`, the page shows the heading, the line, the links and the contact button without a player.
- **AC6 · Layout:** works from 320 to 1920 pixels wide, in light and dark mode, without pushing the page sideways; the video is as wide as the page allows on a phone and capped at a comfortable size on a wide screen.
- **Sizes:** product S · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Out of scope:** view counting, a transcript page, a separate share recording, a version of the video for each role.

Issue #389. **Status: in progress (6 Dec 2026).** Story approved by Nikhil on 6 Dec 2026.

---

## E8 · Total Cost pages on How It's Built
**Goal:** the How It's Built pages that show the cost of the work.

### 01SCALE-V1-E8-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Total Cost pages on How It's Built" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product S · engineering none

Issue #352. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### 01SCALE-V1-E8-01 · Rename Costs to Total Projected Cost, and split out Constraints
- **AC1:** How It's Built's menu and tabs show **Total Projected Cost** at `/how-its-built/total-projected-cost`; `/how-its-built/costs` redirects there.
- **AC2:** **Constraints** is its own tab, last, at `/how-its-built/constraints`, so its list can grow.
- **AC3:** Until CORE-V1-E8-02 to CORE-V1-E8-07 are built, Total Projected Cost says "Coming Soon..." for the projection and keeps today's actual and running costs below it.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E8-10 · Total Projected Cost page: four tabs, so far and projected
**Status:** Done (22 Nov 2026). Each tab has its own address: `/how-its-built/total-projected-cost` (Actual Token Cost So Far) and `/how-its-built/total-projected-cost/<estimated-human-cost|projected-token-cost|projected-human-cost>`.
As a hiring manager, I want to compare what 01scale cost with Claude Code against what a human team would cost, so far and projected, so I can judge the claim with numbers (Nikhil's decisions, 22 Nov 2026).
- **AC1:** The Total Projected Cost tab has four tabs on one row: **Actual Token Cost So Far**, **Estimated Human Cost So Far**, **Projected Token Cost** and **Projected Human Cost**. On a phone they follow the site's phone pattern for many tabs (01SCALE-V1-E0-49).
- **AC2:** **Actual Token Cost So Far:** the ledger total and the cost of each done story, from `costs.ts`. Today's content (what is actually paid, usage cost by provider, the cost of reading one document) moves here, unchanged.
- **AC3:** **Estimated Human Cost So Far:** each done story's size, person-days and cost, and the total, from `human-costs.ts` (CORE-V1-E8-09), with the rate shown as an assumption.
- **AC4:** **Projected Human Cost:** every MVP1 story, AutoRep V1 included, from `human-costs.ts`. **Projected Token Cost** shows "Coming Soon..." until CORE-V1-E8-06 projects it; no figure is invented.
- **AC5:** Every figure comes from generated data, never typed into the page. It works from 320 to 1920 pixels wide, in light and dark mode.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

### 01SCALE-V1-E8-11 · Name the navigation item "Total Cost"
As a visitor, I want the How It's Built item to be called "Total Cost", because it shows the cost so far as well as the projection.
- **AC1:** The header's How It's Built menu, the How It's Built tab bar and the section's heading say **Total Cost** instead of "Total Projected Cost", on every screen size and in both themes. The page title follows the label.
- **AC2:** The address stays `/how-its-built/total-projected-cost`, with its four sub-tab addresses, so no link breaks. The four sub-tabs keep their names.
- **AC3:** Text that names the navigation item is updated to match (CLAUDE.md, STATUS.md, the Skills tab). The titles of done stories (01SCALE-V1-E8-01, 01SCALE-V1-E8-10) keep their names as a record of what was built.
- **Sizes:** product XS · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: built (#171), 23 Nov 2026, at Nikhil's request.**


### 01SCALE-V1-E8-19 · Cost tables by epic, grouped by product
As a product leader reading the cost pages, I want every cost table rolled up to its epics and grouped by product, with Product and Engineering side by side, so I can see where the effort and the tokens go without reading every story (Nikhil on PR #363, 30 Nov 2026).
- **AC1:** Every cost table on How It's Built is at the epic level: on Total Cost, Actuals' "Tokens, by epic" and "A human team, by epic" and Projected's "By epic"; on Token Costs, the table by epic.
- **AC2:** Epics are grouped by product: Platform Core (Core shared, Gateway, Service kit), Services (Services shared, then Identity, Upload, Extraction, Human Review, Payment and Delivery, each service's epics together, with no heading per service), DocFlow, AutoRep and 01scale. Each group has a heading row and a total row; a grand total closes the table.
- **AC3:** On Total Cost, each epic is one row that opens to show its stories. On Token Costs, which is already one row per epic, the rows do not open.
- **AC4:** Ledger rows from before story IDs sit in the epic the Token Costs table already maps them to (`docs/process/token-classes.json`), so both tabs agree; rows in no group (V2 stories) and the pre-requisites follow the groups, before the total.
- **AC5:** Effort shows as two columns, **Product effort** and **Engineering effort**, never one combined size: a story as its size and days ("M · 8 days", "—" for none), an epic, a group and the total in days. Tokens show as **Product tokens**, **Product cost**, **Engineering tokens** and **Engineering cost**, then the total, with the same figures as the Token Costs table. "Development" reads "Engineering" everywhere on these tabs.
- **AC6:** On Total Cost's Actuals tab, "By epic: each story built" and "What I actually pay" are collapsible, and their headings look exactly like "Actuals so far: Claude Code against a human team". "Usage cost, by provider" and "Cost of reading one document" fold under "What I actually pay". Every collapsible item starts collapsed.
- **AC8:** A ledger entry that names several stories (built together in one request, for example "IDENTITY-V1-E1-09, EXTRACTION-V1-E3-07, REVIEW-V1-E4-05") is shared over its stories by their two sizes, each share on its own story and in its own epic, marked as a share, on Total Cost and Token Costs alike. The ledger and the overall totals do not change.
- **AC7:** The tables work from 320 to 1920 pixels wide in light and dark mode (Token Costs stays wide-screen only); every figure comes from the generated data (`costs.ts`, `total-cost.ts`), never typed by hand.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`) and `scripts/costs/`
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #364. **Status: built (PR #363), 30 Nov 2026, at Nikhil's request.**

### 01SCALE-V1-E8-20 · How It's Built tab order, Roadmap as the default page, and a versions table
As a visitor, I want How It's Built to open on the latest roadmap, with the tabs in the order Nikhil reads them and every roadmap version summarised in one table, so I see the plan and how it evolved first (Nikhil, 27 Nov 2026).
- **AC1:** The header's How It's Built menu and the tab pills list Roadmap, Token Costs, Total Cost, Skills, Agents, Constraints and Expensive Mistakes, in that order, from one list (`app/how-its-built/tabs.ts`).
- **AC2:** `/how-its-built` opens the Roadmap tab at the latest version; `/how-its-built/roadmap` and each version's address still work. Skills moves to `/how-its-built/skills`.
- **AC3:** On the Roadmap tab, a table with two columns replaces the version pills: the versions, newest first, each linking to its page with its title and status, and a brief list of Nikhil's decisions and changes in that version. The version shown is highlighted. Frozen versions' own files do not change.
- **AC4:** The page works from 320 to 1920 pixels wide in light and dark mode.
- **Sizes:** product none · engineering XS
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #371. **Status: built (PR #370), 30 Nov 2026, at Nikhil's request.**

### 01SCALE-V1-E8-21 · Roadmap tab: the latest version open, the plan in collapsed sections
As a visitor, I want the Roadmap tab to show the latest version's decisions, the month-by-month roadmap and then the plan in short collapsed sections, so I can read the plan without scrolling through every detail (Nikhil, 30 Nov 2026).
- **AC1:** The page opens with a **Versions** heading and the versions table, newest first. Only the version on screen (the latest, on `/how-its-built`) shows its decisions; every other version is one line that opens on a click. Right after the open version, a collapsed **Details** holds what this version adds and the gaps found by reviewing it, which no longer sit in cards below the table.
- **AC2:** Next comes a **Roadmap** heading with the month-by-month roadmap and its Without / With Claude Code switch.
- **AC3:** Then **The plan**, with its intro and stat cards, and six collapsed sections in this order: **Scope** (a short line and a link up to the Roadmap heading, so the roadmap is not shown twice); **Cost** (what each plan costs, the token note and tokens per story); **Timeline** (the milestone forecast first, with two sub-columns per plan, **Best Case** = the likely month, half of the simulated plans finish by it, and **Worst Case** = nine in ten finish by it, the no-rollover month dropped; then the two "Who does what" charts with their legend and note); **Done so far** (the weekly table, then each week's stories as linked names only); **How the plan was worked out** (the method, the sprint rules moved here, the assumptions and the estimates file); **Risks and notes**.
- **AC4:** Hidden, kept in the code behind one switch: Not ready yet; Stories bigger than a sprint; the Main path waves, Side tracks and Later; Not planned.
- **AC5:** Headings use the site's styles: page sections like the other How It's Built headings, the collapsed sections like Total Cost's collapsible headings (01SCALE-V1-E8-19 AC6).
- **AC6:** Only the current version's view (v7) changes; the frozen v1 to v6 views keep their layout. The versions table and Details are shared, so they appear on every version's page.
- **AC7:** The page works from 320 to 1920 pixels wide in light and dark mode.
- **AC8:** Each row of the versions table names its version on one line, "v1: Dependency, size and value, for a team", without the Frozen or Current line (Nikhil, 30 Nov 2026).
- **AC9:** The month-by-month Roadmap shows every month of the plan, up to hypercare done, never combined into "and later". It wraps up to six months to a row, so it does not scroll sideways. It is the best case, the plan with no story rolling over; Timeline's **Best Case** and the stat cards use the same no-rollover month, and **Worst Case** stays the month nine in ten simulated plans finish by.
- **AC10:** Every month shows a milestone achieved. Roadmap v7 adds five milestones so that no month is without one, approved by Nikhil: build pipeline ready (SERVICEKIT-V1-E0-01, -03), agent access groundwork (CORE-V1-E0-60), every module page has Market Outlook and Metrics (01SCALE-V1-E0-14, -27), support processes ready (DOCFLOW-V1-E12-02 to -04) and support and customer success teams trained (DOCFLOW-V1-E12-01, -05, DOCFLOW-V1-E14-02, -04).
- **AC11:** In each month, the stories are folded under their wave's name, and each shows its name as a link instead of its ID.
- **AC12:** With Claude Code comes first wherever both plans are shown: the month-by-month switch (open by default), the stat cards, the Cost table, the Timeline table, the "Who does what" charts and the notes.
- **Sizes:** product XS · engineering S
- **Service:** Site (`apps/web`)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #372. **Status: built (PR #370), 30 Nov 2026, at Nikhil's request; AC8 to AC12 added the same day.**

---

## E19 · Agents: what an agent is, how mature it is, and the agents I design
Epic issue #399.

**Goal:** show that I know what an agent is and is not, that I can rate an agent's maturity on capability, autonomy and risk, and that I can write the requirements for one. Each agent I use or plan gets a design story: its persona, what that person wants, what the agent will do and will never do, and where it sits on the scales. Then the whole design goes on the Agents tab. Proposed by Claude Code on 8 Dec 2026 from Nikhil's article *Agents Don't Have One Level: Capability, Autonomy and Risk* (8 Dec 2026), for his review.

**Roadmap:** parked under "Not planned" in roadmap v7 (Nikhil, 10 Dec 2026); planned when the next roadmap version starts, never by changing v7.

**What an agent is:** a model running in a loop toward a goal. It decides its own next step, acts through tools and decides when it is done. A fixed workflow is not an agent, even when a model sits inside it. A script is a tool, and a skill is a playbook.

**How mature it is: two scales and a ceiling** (Nikhil's article):
- **Capability**, what it can do: **C0** rules (no model), **C1** answers (a model, no tools), **C2** tools (calls systems to finish a defined task), **C3** goals (plans its own steps, keeps memory, recovers from errors), **C4** operations (runs an ongoing operation and improves its methods against automated checks). Multi-agent is an architecture choice at C3 or C4, not a level.
- **Autonomy**, what the person does, set **per action**: **A0** recommend, **A1** collaborate, **A2** approve, **A3** exceptions only, **A4** monitor.
- **Risk** caps autonomy: can the action be undone, who does it touch, how far does it reach. Production code, money above a limit and anything public or irreversible stay at A2. One exception, by Nikhil's decision on 10 Dec 2026: AutoRep's reply to a clean 5★ review, the lowest-risk public action, is published at A3 (`01SCALE-V1-E19-09`).

**Scope:** the framework (`01SCALE-V1-E19-01`), the agents that prove the three claims (I use agents: the builder's agent `-02`; I build and deploy agents: the architecture reviewer `-04`, the epic and story reviewers `-13`, the UX reviewer `-14` and the job search agent `-11`; and AutoRep V1's review-response agent `-09`, because AutoRep V1 is itself an agent product), and the Agents tab (`-12`). The other designs (story conformance reviewer, eval analyst, cost recorder, merge-conflict explainer, DocFlow assistant and refund agent) moved to V2 on 8 Dec 2026 (`01SCALE-V2-E19`, Nikhil): no V1 app or service needs them. These are design stories, product phase only: each names the story that builds it in its own product (`CORE-V1-E17` for the architecture reviewer, AutoRep V1 for the review-response agent). **Out of scope:** building any agent here.

**Every agent story has:** the persona and what they want (the user story); **Will do**; **Will never do**; **Maturity** (capability, autonomy for each action, and the risk that caps it); **Limits enforced in code**; **To move up** (the evidence that would raise its autonomy, or why it stays); **Success measure**; and **Built by**.

### 01SCALE-V1-E19-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Agents" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue.
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #400. **Status: drafted for Nikhil's review (8 Dec 2026).**

### 01SCALE-V1-E19-01 · What an agent is, and how mature: the framework
As a hiring manager, I want one clear page that says what counts as an agent and how its maturity is rated, so I can see the judgement behind every agent on the site.
- **AC1:** One document, `docs/01scale/v1/AGENTS.md`, holds: the definition (agent, workflow, tool, playbook); the capability scale C0 to C4; the autonomy scale A0 to A4 set per action; the risk ceiling and its three questions; **agent washing** (rules sold as agents) and why multi-agent is not a level; and the five rules from the article.
- **AC2:** It holds the **story template** that every agent story in this epic follows (see the epic), so a new agent is designed the same way.
- **AC3:** It holds a **register** of every use of a model in this repository's designs, each marked **agent** or **not an agent**, with its capability, its autonomy and one line on why. For example: invoice extraction V1 is C1, a single call checked against a schema, by choice; the V2 batch "orchestrator" is a C0 workflow with C1 calls inside; AutoRep is a fixed workflow with one C2 node (its Researcher), not a team of agents; the DocFlow MCP agent is C2.
- **AC4:** Where a document overclaims, the register says so and links the story that corrects the wording (AutoRep PRD §1 and §3; DocFlow and Extraction V2 "orchestrator").
- **AC5:** Every outside figure in it names its source, and vendor figures are marked as reported by the vendor.
- **Sizes:** product S · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #401. **Status: drafted for Nikhil's review.**

### 01SCALE-V1-E19-02 · The builder's agent: the Claude Code session that builds 01scale
As Nikhil, a product leader who builds with Claude Code on a laptop, a tablet and a phone, I want an agent that takes a story from the epics file to a pull request, so I can ship a platform alone and spend my time on decisions, not typing.
- **Will do:** read CLAUDE.md, STATUS.md, the story and its design; plan the steps; write code, docs and tests; run the checks; record token costs; open a pull request with the acceptance criteria checked off; hand over in STATUS.md.
- **Will never do:** merge, push to `main`, resolve a merge conflict without asking (CLAUDE.md step 11), close an issue without Nikhil, write secrets or user data into the repository, or build ahead of a story.
- **Maturity:** capability **C3** (plans its own steps, keeps memory through CLAUDE.md, STATUS.md and memory notes, recovers from errors). Autonomy: planning **A1** (Nikhil steers); files in its branch **A3** (undone with git); code reaching `main` **A2** (Nikhil approves and merges every PR). Risk: production code, so the ceiling is A2.
- **Limits enforced in code:** the session can push only to its own branch; `main` changes only through a merged PR; the cloud container limits network access.
- **To move up:** stays at A2 for code by design. Smaller steps (for example generated cost files merging on their own) would need a run of PRs merged without changes and a rule in CI.
- **Success measure:** stories shipped per week, token yield (build ÷ build + rework) and the cost per story in the ledger.
- **Built by:** in use since Nov 2026; no build story.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #402. **Status: in use; design backfilled for Nikhil's review.**

### 01SCALE-V1-E19-04 · The architecture reviewer
As Nikhil, the architect of the platform, I want the whole design reviewed with a fresh context before each service is built, so contract drift is caught by something that did not write the designs.
- **Will do:** follow the `review-architecture` skill; find where API specs, data models, schemas, journeys, sequence diagrams and `ARCHITECTURE.md` disagree; cite both sides of every finding; rank by severity.
- **Will never do:** fix a design, change a story, or decide an architecture question (those are Nikhil's).
- **Maturity:** capability **C2**. Autonomy: its review file **A4**; every finding **A0**. Risk low: one file, undone with git.
- **Limits enforced in code:** read tools only, one writable path, no Bash, network or GitHub (`CORE-V1-E17-01`).
- **To move up:** none planned. Splitting it into parallel reviewers (multi-agent) is not planned either: the review is not broad enough to pay for the extra tokens.
- **Success measure:** contradictions found before code, against the last review (`2026-11-17-mvp1.md`).
- **Built by:** `CORE-V1-E17-02`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #403. **Status: designed.**

### 01SCALE-V1-E19-09 · The review-response agent for local businesses (AutoRep)
As the owner of a local business, I want replies to new reviews drafted from my approved facts, so every customer gets a fast, accurate answer without me writing each one.
- **Will do:** draft a reply to each new review from the business's approved facts, with a source for every claim; publish a reply to a clean 5★ review on its own; send every other reply to the owner, and post it once approved.
- **Will never do:** promise anything not in the approved facts, publish a reply to a review below 5★ without the owner, or post a reply that failed its checks.
- **Maturity:** capability **C2** (a fixed workflow with one tool-using research step; not a team of agents). Autonomy (Nikhil, 10 Dec 2026): replies to clean 5★ reviews **A3** from day one (published on their own, owner sees them after); replies below 5★, or flagged risky, **A2** (the owner approves each one). Risk: public, so autonomy starts with the lowest-risk reply only.
- **Limits enforced in code:** the risk router and `check_policy` rules; posting is the only side effect and is idempotent.
- **To move up:** 4★ replies move to A3 only on a measured rate of drafts approved without edits over a set number of replies, decided by Nikhil. Replies to negative reviews stay A2.
- **Success measure:** share of drafts approved without edits; time to reply.
- **Built by:** AutoRep V1 (`docs/apps/autorep/v1/EPICS.md`). AutoRep V1 now publishes on its own only for 5★ (was 4★ and above), Nikhil's decision on PR #393, recorded in `docs/apps/autorep/v1/DECISIONS.md`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #404. **Status: designed.**

### 01SCALE-V1-E19-11 · The nightly job search agent
As Nikhil, looking for a platform product leadership role, I want new roles found, verified and scored every night, so my tracker is current without searching by hand.
- **Will do:** search every night, verify each role on the company's own careers site, score it, add it to the tracker and mark closed postings expired.
- **Will never do:** apply, message anyone or edit Nikhil's notes.
- **Maturity:** capability **C2**. Autonomy: adding roles and marking postings expired **A4** (his own tracker, undoable); applying or messaging: not allowed. Risk low: internal and reversible.
- **Limits enforced in code:** write access to the tracker's role and status fields only.
- **To move up:** none; applying stays with Nikhil.
- **Success measure:** as reported in the article for its first three weeks: 78 roles verified, 15 closed postings expired, two interview processes, no searches by hand.
- **Built by:** outside this repository; in use.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #405. **Status: in use (outside this repository).**

### 01SCALE-V1-E19-12 · The Agents tab: the article, the framework and every agent on the site
As a hiring manager, I want to read how Nikhil thinks about agents and see each of his agents designed and rated by the same rules, so I can judge whether he can tell a real agent from automation and set its limits.
- **AC1:** *The article.* *Agents Don't Have One Level: Capability, Autonomy and Risk* (8 Dec 2026) is published at `/how-its-built/agents/agents-dont-have-one-level`, from `content/articles/agents-dont-have-one-level.md`, through `app/how-its-built/articles.ts`, like the Expensive Mistakes articles (`01SCALE-V1-E0-47`). The text is Nikhil's and is never edited on the page, with one exception he decided on 10 Dec 2026: figures that no source supports are dropped. Three are dropped: Microsoft's "more than 90% false positives" for phishing triage, Ramp's "over a million expenses a month, three in four approved", and Fin's "50 to 70% in typical deployments". Each sentence keeps its point without the number, in wording Nikhil approves in the PR. A figure comes back only with a source that states it. Its tables render as tables, and each source links to the original; every link is checked to open before the PR is marked ready.
- **AC2:** *The tab.* The Agents tab builds on the list of agents that `CORE-V1-E0-61` puts there (it replaced "Coming Soon...", `CORE-V1-E0-12` AC5) and opens with the article's card, then the framework from `01SCALE-V1-E19-01`: what an agent is, the two scales and the ceiling.
- **AC3:** *Every agent, one card.* One card per agent story kept in V1 (`01SCALE-V1-E19-02`, `-04`, `-09`, `-11`, `-13`, `-14`): persona and what they want, will do, will never do, capability, autonomy for each action, the risk that caps it, limits enforced in code, status (In use, Designed, Proposed), and links to its design and build stories. A small chart places every agent on capability against its highest autonomy.
- **AC4:** *Agent or not.* The register from `01SCALE-V1-E19-01` AC3 is shown as a table: each use of a model in the designs, marked agent or not, with its level and why.
- **AC5:** *One source of truth.* Cards and the register are generated from this epic's stories and `AGENTS.md` by `npm run site:data`; nothing is typed into the page. No agent shows higher than its design, and a designed agent never shows as in use.
- **AC6:** *What each caught and cost.* Once an agent has runs: runs, accepted findings with one or two linked examples, and its tokens and dollars from the ledger; before then, "Not run yet".
- **AC7:** The tab and the article work from 320 to 1920 pixels wide, in light and dark mode; wide tables scroll inside their card.
- **Sizes:** product S · engineering M
- **Service:** Site (`apps/web`): `content/articles/`, `app/how-its-built/`, `scripts/site/`
- **API design:** No endpoints.
- **Database design:** No tables.

- **Sources** (found by Claude Code on 8 Dec 2026; Nikhil confirms each before publishing. Figures without evidence are dropped, Nikhil, 10 Dec 2026):
  - Levels of Autonomy for AI Agents, Feng, McDonald and Zhang: https://arxiv.org/abs/2506.12469
  - Separating Capability from Permission, ExxonMobil: https://arxiv.org/abs/2607.23438
  - Agentic AI Autonomy Levels and Control Framework, Cloud Security Alliance: https://labs.cloudsecurityalliance.org/research/agentic-ai-autonomy-levels-control-framework-v2-csa-styled/ (v1.1 announced at https://cloudsecurityalliance.org/blog/2026/01/28/levels-of-autonomy); post-incident assessment: https://labs.cloudsecurityalliance.org/research/autonomy-levels-framework-update-assessment-v1-csa-styled/ (both v2 documents are labelled "Unofficial AI-assisted Research")
  - Uniform governance will lead to agent failure, Gartner: https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure
  - Agent washing and 40% of projects cancelled, Gartner: https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027
  - Closing the agent trust gap with graduated autonomy, AWS: https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/
  - Measuring AI agent autonomy in practice, Anthropic: https://www.anthropic.com/research/measuring-agent-autonomy
  - Building multi-agent systems, Anthropic: https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them
  - Copilot cloud agent risks and mitigations, GitHub: https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations
  - Phishing Triage Agent, Microsoft: https://learn.microsoft.com/en-us/defender-xdr/phishing-triage-agent (supports what the agent does; the ">90% false positives" figure is dropped)
  - Policy Agent overview, Ramp: https://support.ramp.com/policy-agent-overview; 10,000 expense policies: https://ramp.com/blog/its-time-to-rewrite-your-expense-policy-for-ai-insights-from-10000-expense-policies (the "over a million expenses, three in four approved" figure is dropped)
  - Fin, Intercom via WorkOS: https://workos.com/blog/intercom-skeptics-to-believers-ai (the "50 to 70%" figure is dropped)
  - Agentforce on Salesforce Help, Salesforce: https://www.salesforce.com/blog/support-requests-agentforce/
  - CodeMender, Google DeepMind: https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security/; AlphaEvolve: https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
  - Amazon Q Developer Java upgrades, AWS: https://aws.amazon.com/blogs/devops/amazon-q-developer-just-reached-a-260-million-dollar-milestone/
  - Agent cards and approval, CoinGecko: https://www.coingecko.com/learn/top-agent-cards-ai-payments
  - Replit deletes production database, The Register: https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/
  - Klarna (named in the article's text, not in its list): https://www.entrepreneur.com/business-news/klarna-ceo-reverses-course-by-hiring-more-humans-not-ai/491396

Issue #406. **Status: drafted for Nikhil's review.**

### 01SCALE-V1-E19-13 · Design: the epic and story reviewers
As Nikhil, the product owner, I want every epic and story checked against one checklist by a reviewer that did not write it, so gaps in the backlog are caught before a story is built.
- **Will do:** apply `docs/process/BACKLOG-REVIEW-RULES.md` (epics E1 to E8, stories S1 to S8); rate each item Ready, Nearly ready or Not ready; quote the text behind every finding and propose a rewrite; list questions for Nikhil; save one report per run in `docs/process/backlog-reviews/`.
- **Will never do:** edit a story or an epic, decide a product question, or review the API design, Database design and Sizes lines (that is `review-architecture`'s job, `01SCALE-V1-E19-04`).
- **Maturity:** capability **C2** (reads the backlog with tools to finish a defined review). Autonomy: its report **A4**; every finding and rewrite **A0** (Nikhil decides). Risk low: read-only, one report file, undone with git. Two reviewers run in parallel: an architecture choice for a fresh, independent context, not a higher level.
- **Limits enforced in code:** read tools only (Read, Grep, Glob); the `review-backlog` skill writes the report, the agents write nothing.
- **To move up:** none planned. A reviewer recommends; the author decides.
- **Success measure:** findings Nikhil accepts per review; stories that reach Ready before they are built.
- **Built by:** `CORE-V1-E0-61` (PR #395).
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #407. **Status: done (10 Dec 2026).** Built in PR #395 (`CORE-V1-E0-61`); design story written in PR #393.

### 01SCALE-V1-E19-14 · Design: the UX reviewer
As Nikhil, the product owner, I want each service's and app's experience reviewed from the user's side by a reviewer that did not design it, so the missing steps, states, messages and ways out are found before users find them.
- **Will do:** apply `docs/process/UX-REVIEW-RULES.md` (U1 to U11) to a service, an app or a page, reading as the personas in its PRD; read the journeys, components and API error codes; screenshot the built pages at 320, 768 and 1440 pixels in light and dark with `scripts/ux/screens.mjs`; rate each gap Blocker, Major or Minor with where it is, the fix and the owner; list questions for Nikhil; return one report, which the `review-ux` skill saves in `docs/process/ux-reviews/`.
- **Will never do:** edit a design, a component, a story or the site; decide a product question; judge APIs and data (`01SCALE-V1-E19-04`) or story wording (`01SCALE-V1-E19-13`); sign in as a real user or capture real user data in a screenshot.
- **Maturity:** capability **C2** (follows a defined review with tools, including a browser it drives itself). Autonomy: its report **A4**; every gap and fix **A0** (Nikhil decides). Risk low, but one step above the backlog reviewers: it runs commands (Bash) to start the site and take screenshots, so its limits are written instructions plus the charter's deny rules (`CORE-V1-E17-01`), not a read-only tool list.
- **Limits enforced in code:** tools Read, Grep, Glob and Bash; the deny rules in `.claude/settings.json` (no push, no merge, no edits to `.claude/` or `CLAUDE.md`, no `.env*`) once `CORE-V1-E17-01` ships; screenshots go to a scratch directory and are never committed.
- **To move up:** none planned. A reviewer recommends; the designer decides.
- **Success measure:** gaps Nikhil accepts per review; Blocker and Major gaps fixed before the module's first code story.
- **Built by:** `CORE-V1-E0-62` (PR #395).
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #408. **Status: done (10 Dec 2026).** Built and its design story written in PR #395 (`CORE-V1-E0-62`).
