# 01scale

Working prototypes of products I've built in my career, rebuilt hands-on one module at a time and shipped live at **[01scale.com](https://01scale.com)**.

I'm Nikhil Shrivastava, a platform and AI product leader with 17+ years in regulated SaaS: identity, payments, integrations and AI. This repo is my proof of work. Each module is a small, working slice with its own demo, spec and decision log.

## Architecture

01scale is a platform of independent services, and apps assembled from them:

- **Platform services:** Identity, Upload, LLM Extraction, Human Review, Payment, Delivery. Each has its own UI components, API, MCP tools for AI agents, database schema, version and deployment, behind one gateway at 01scale.com.
- **Apps:** DocFlow is the first. It only connects the services in order. Later apps (for example Procure-to-Pay or Order-to-Cash) reuse the same services.
- **Evolution:** each service starts by wrapping an external cloud service and grows into providing the capability itself, without its contract changing for the apps that use it. Identity goes from AWS Cognito to a hand-built identity provider; Extraction goes from one model call to an orchestrated, guarded, cost-routed and judged pipeline.

I compared a modular monolith, separate packages and separate services, and chose separate services. The options, my reasoning and the cost I accepted are in the [architecture doc](docs/platform/architecture/ARCHITECTURE.md).

## Principles

- **Independent services.** Each service owns its data and publishes a contract; nothing else reaches into it. Apps stay thin.
- **API first.** Each service's API is its product, and UIs and apps are clients of it. Every endpoint is designed in its story before it is built. See the [API design](docs/platform/architecture/API-DESIGN.md) and [database design](docs/platform/architecture/DATABASE-DESIGN.md).
- **Agents first.** Anything a person can do in the UI, an AI agent can do through the API with the user's permission: API keys, an OpenAPI contract and an MCP server per service. Each product's MCP tools get a design of their own (`MCP.md`), on rules set once for the whole platform.
- **Ship end to end first, then build the identity provider by hand.** MVP1 uses AWS Cognito through standard OIDC; MVP2 replaces it with hand-built passwordless identity (magic links, passkeys, sessions), using only low-level libraries for crypto and email.
- **Spec first.** Every module starts with a one-page spec and acceptance criteria.
- **Two phases per story.** The product manager takes a story to ready to develop (requirements, UX and the technical design); engineers then build, test and release it. Each story is sized for both phases, so the plan, the human cost and the token cost tell the same story.
- **Show the why.** Each module has a decision log covering options, trade-offs and build-vs-buy.
- **Secure by default.** Threat model, rate limiting, no account enumeration, audit logging, OWASP ASVS as the checklist.
- **Measure the agents.** AI features ship with an eval set, accuracy targets and cost per run.
- **Small slices, always live.** Every merge to `main` deploys to production.

## Where it stands

Last updated 28 Nov 2026. The live state of every story is in [STATUS.md](docs/process/STATUS.md).

- **The site is live** at [01scale.com](https://01scale.com), with Home, Products (apps and services), Platform (Platform Core and architecture) and How It's Built.
- **Every MVP1 service is designed**: each has its stories, API spec, data model, schema, user journeys and UI components, published on its product page.
- **Each service's UI components are built** as their own package (`packages/ui-<service>`) on a shared design system (`packages/ui-core`). They are shown live, in every state, on each module page and on the [design system page](https://01scale.com/platform/core/design-system). Today they run against an in-browser stand-in for each service's API.
- **DocFlow V1 has a clickable prototype** at [/products/docflow/try](https://01scale.com/products/docflow/try), built from those packages.
- **Every service and core component is a product** with its own `v1` and `v2` folders, PRD, epics, decisions and design documents (PRs #273 and #275). Story IDs name the product and version, for example `EXTRACTION-V1-E3-02`, and every story is a GitHub sub-issue of its epic. The PRDs drafted from existing documents are waiting for review.
- **Stories in two phases** (`CORE-V1-E8-18`, in progress): every V1 story now has a product size and an engineering size in its epics file ([how they were set](docs/process/two-phase/README.md)), with new stories for each design document, for MCP design and for each epic's PRD. Roadmap v7 plans on them and shows the work done so far week by week; next, human cost and Total Cost, then the token ledger tags every request with its phase.
- **The Expensive Mistakes tab** has a new article on the renames, *Named by phase, not by product* (PR #279).
- **No platform service runs yet.** Next is the service template (`SERVICEKIT-V1-E0-07`), then the gateway (`GATEWAY-V1-E0-08`), then Identity with AWS Cognito (E1).
- **Costs are measured as I go**: tokens per story on the [Token Costs](https://01scale.com/how-its-built/token-costs) tab, and what a human team would have cost on the [Total Cost](https://01scale.com/how-its-built/total-projected-cost) tab.

## Apps

| App | What it does | V1 | V2 |
|---|---|---|---|
| **DocFlow** | Upload an invoice, Claude extracts the data, a person checks what the system is unsure about, pay, and get JSON + CSV | 📐 Designed, clickable prototype | Coming later |
| **AutoRep** | AI-drafted replies to Google reviews, checked by a critic and approved by the owner when it matters | ✏️ In design | Coming soon |
| **P2PFlow** | Procure-to-pay: purchase orders, invoices and payments, from the same services | Coming soon | Coming soon |

PRDs: [01scale](docs/01scale/v1/PRD.md) · [Platform Core](docs/platform/core/shared/v1/PRD.md) · [Platform services](docs/services/shared/v1/PRD.md) · DocFlow [V1](docs/apps/docflow/v1/PRD.md) and [V2](docs/apps/docflow/v2/PRD.md) · [Evals](docs/services/extraction/v1/EVALS.md). AutoRep: [PRD](docs/apps/autorep/v1/PRD.md) · [epics](docs/apps/autorep/v1/EPICS.md).

## Roadmap

✅ Done · 🟡 In progress · 📐 Designed (stories, API, tables and UI components designed; UI components built) · 📝 Stories written · ⚪ Later

| Product | Epic | Service | Status |
|---|---|---|---|
| [01scale V1](docs/01scale/v1/PRD.md) | 01SCALE-V1-E0 · The site: home page, menus, product pages, How It's Built | Site | 🟡 Site and product pages done; module sections (Market Outlook, Metrics, …) to come |
| | 01SCALE-V1-E8 · Total Cost pages on How It's Built | Site | ✅ Done |
| [Platform Core V1 (shared)](docs/platform/core/shared/v1/PRD.md) | CORE-V1-E0 · Agent access, MCP fundamentals, design system, monitoring, security baseline; repository structure, naming and design skills | Platform Core | 🟡 Design system, skills, naming and a product folder per service done; MCP fundamentals proposed (CORE-V1-E0-60) |
| | CORE-V1-E8 · Total projected cost: a human team versus Claude Code (cost tooling) | Platform Core | 🟡 Cost scripts, roadmap v6 and the Token Costs table by epic done; every V1 story has a product and an engineering size, and roadmap v7 plans on them (CORE-V1-E8-18); human cost and Total Cost next |
| [Gateway V1](docs/platform/core/gateway/v1/PRD.md) | GATEWAY-V1-E0, E1 · Gateway, route protection | Gateway | 📐 Designed |
| [Service kit V1](docs/platform/core/service-kit/v1/PRD.md) | SERVICEKIT-V1-E0 · Service template, database, audit log, CI, API contract | Service kit | 📐 Designed; next to build |
| [Identity V1](docs/services/identity/v1/PRD.md) | IDENTITY-V1-E1 · Accounts with AWS Cognito (sign-up, sign-in, recovery, account page, API keys) | Identity | 📐 Designed; MCP tools to design |
| [Upload V1](docs/services/upload/v1/PRD.md) | UPLOAD-V1-E2 · Document upload to S3 | Upload | 📐 Designed; MCP tools to design |
| [LLM Extraction V1](docs/services/extraction/v1/PRD.md) | EXTRACTION-V1-E0, E3 · Eval harness; extraction with Claude | LLM Extraction | 📐 Designed; MCP tools to design |
| [Human Review V1](docs/services/review/v1/PRD.md) | REVIEW-V1-E4 · Human review of low-confidence fields | Human Review | 📐 Designed; MCP tools to design |
| [Payment V1](docs/services/payment/v1/PRD.md) | PAYMENT-V1-E6 · Payment (Stripe Checkout) | Payment | 📐 Designed; MCP tools to design |
| [Delivery V1](docs/services/delivery/v1/PRD.md) | DELIVERY-V1-E7 · Email delivery | Delivery | 📐 Designed; MCP tools to design |
| [Platform services V1 (shared)](docs/services/shared/v1/PRD.md) | SVC-V1-E9 · Go-live and operations for developers | All services | 📝 Its epics are written by SVC-V1-E9-01 |
| [DocFlow V1](docs/apps/docflow/v1/PRD.md) | DOCFLOW-V1-E0, E2, E5, E7 · App shell, documents list, JSON, metadata and CSV, success page and downloads | DocFlow app | 📐 Designed; MCP tools to design |
| | DOCFLOW-V1-E9 to E16 · Go-live and operations; sales, marketing, operations and support, finance, customer success, security, legal | DocFlow and its services | 📝 Stories written |
| [AutoRep V1](docs/apps/autorep/v1/PRD.md) | AUTOREP-V1-E1 to E6 | AutoRep app | 📝 Stories written (in the file only) |
| V2 (each product's `v2/EPICS.md`; [DocFlow V2 PRD](docs/apps/docflow/v2/PRD.md)) | IDENTITY-V2-E8 · Passwordless identity built by hand (magic link, passkeys) | Identity | 📝 Stories written |
| | E9 · Multi-document pipeline (LangGraph on Lambda) | LLM Extraction, DocFlow app | 📝 Stories written |
| | E10 · LLM as judge | LLM Extraction, Human Review | 📝 Stories written |
| | E11 · Web enrichment and chat correction | LLM Extraction, Human Review | 📝 Stories written |
| | E12 · Multi-document review and outputs | DocFlow app | 📝 Stories written |
| | E13 · Saved payment methods and payment history | Payment | 📝 Stories written |
| | E14 · Notifications: email, SMS, push | Delivery, Identity | 📝 Stories written |
| | E15 · Rate limiting and protections built into the gateway | Gateway | 📝 Stories written |
| | E16 · Agents: their own identities, roles, groups and permissions | Identity, every service | 📝 Stories written |
| Later | More apps; Identity as a provider (OIDC SSO, SCIM, organizations, RBAC → ABAC); visual builder for assembling apps | Platform | ⚪ Backlog |

Story IDs read `EXTRACTION-V1-E3-02`: product, version, epic, story (rules: [Platform Core PRD §4](docs/platform/core/shared/v1/PRD.md)). Work done before 28 Nov 2026 used `MVP1-E3-02`; [id-map.json](docs/process/id-map.json) links the two.

## Stack

| Layer | Choice |
|---|---|
| Architecture | Independent services behind a gateway; one repository, one folder per service |
| Services and apps | Next.js + TypeScript |
| Hosting | Vercel, one project per service; AWS Lambda for the Extraction pipeline (MVP2) |
| Database | Neon (Postgres) + Drizzle ORM, one schema and role per service |
| Files | AWS S3 |
| API | REST under `/api/{service}/v1`, OpenAPI 3.1 and an MCP server per service |
| UI | `packages/ui-core` (design tokens and base components) and one `packages/ui-<service>` per service, as npm workspaces |
| Identity | AWS Cognito via OIDC (MVP1) → hand-built (MVP2) |
| AI | Claude API (MVP1) → Python + LangGraph on AWS Lambda (MVP2) |
| Payments | Stripe (test mode) |
| Notifications | Resend (email); Twilio or AWS SNS (SMS) and Web Push (MVP2) |
| Tests | Vitest; PGlite for database tests |

## How it's built

Built with Claude Code, from VS Code on a laptop and mostly from the Claude app on a phone.

1. Write the story: acceptance criteria, the service that owns it, its API design and its database design. Each story is sized twice: once for the product phase (up to ready to develop) and once for engineering.
2. Design the module with the project's Claude Code skills (`.claude/skills/`: API spec, data model, schema, user journeys, UI components, read me; an MCP tools skill is planned in `CORE-V1-E0-60`), which also publish its product page.
3. Ask Claude Code to build one story per session; it opens a pull request that records what the session cost in tokens.
4. Review the diff and merge. Vercel deploys to 01scale.com automatically.
5. Close the story's issue with its measured token cost and the estimated cost for a human team.

The [How It's Built](https://01scale.com/how-its-built) pages show the skills, the token cost of every story, what a human team would cost, the roadmap of what is left to build (by dependency, size and value), the constraints and the expensive mistakes.

## Each module includes

Now:

- A story naming its service, with acceptance criteria, API design and database design (one `EPICS.md` per product version in `docs/<product>/v<N>/`)
- Design documents in `docs/services/<service>/v<N>/` (an app's in `docs/apps/<app>/v<N>/`, a core component's in `docs/platform/core/<component>/v<N>/`): read me, API spec, data model, schema, user journeys and UI components, with MCP tools (`MCP.md`) to come
- A decision log per product version in `docs/<product>/v<N>/DECISIONS.md`: options considered and why
- A product page at `/products/<module>` with fifteen sections, from market outlook to schema; sections not designed yet say "Coming Soon..."
- Its UI components in the service's package, shown live in each state on the product page

Planned, once each module is built:

- Its API and MCP tools, live behind the gateway
- A tagged release and a 60-second demo walkthrough

## Running locally

```bash
npm install
```

```bash
npm run dev
```

Then open http://localhost:3000.

Other scripts: `npm run site:data` regenerates the product pages from the design files in `scripts/site/`, `npm run costs` rolls up the token ledger, `npm run human-costs` refreshes the human-team estimate, `npm run total-cost` refreshes the Total Cost tab from the latest roadmap, and `npm run links:check` finds broken links in the repository.

## Contact

Find me on LinkedIn, or reach out through [01scale.com](https://01scale.com).

---

© Nikhil Shrivastava. All rights reserved.
