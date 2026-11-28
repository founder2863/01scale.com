# PRD — Platform services V1: Identity, Upload, LLM Extraction, Human Review, Payment, Delivery

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), written by Claude Code from existing documents only, for Nikhil's review (`CORE-V1-E0-44` AC2) |
| Epics | `docs/services/v1/EPICS.md` (V2: `docs/services/v2/EPICS.md`) |
| Decisions | `docs/services/v1/DECISIONS.md` |
| Design documents | `docs/services/<service>/v1/` |
| Built on | Platform Core V1: `docs/platform/core/v1/PRD.md` (gateway, service template, standards, agent access, audit) |

## 1. Summary
The platform services are 01scale's products for developers and AI agents: six independent services behind one gateway, each released, demoed and marketed on its own, with a UI, an API and MCP tools (`ARCHITECTURE.md` §2). Apps such as DocFlow and AutoRep are assembled from them. They ship as one release, SVC V1; each service also has its own version (`CORE-V1-E0-55` AC3).

## 2. The services
From `app/products/apps.ts` (the Products menu) and `ARCHITECTURE.md` §8.

| Service | What it does | Epic |
|---|---|---|
| Identity | Sign-in, sessions and accounts, for people and for AI agents (AWS Cognito through OIDC in V1) | `SVC-V1-E1` |
| Upload | Files from a browser or an app's server, straight to private storage (AWS S3) | `SVC-V1-E2` |
| LLM Extraction | Documents into structured data, each field with a confidence score and evidence; its eval harness | `SVC-V1-E3`, `SVC-V1-E0` |
| Human Review | A person checks only what the system is unsure about | `SVC-V1-E4` |
| Payment | A one-time payment with Stripe Checkout (test mode) | `SVC-V1-E6` |
| Delivery | Email to a user, with a record of every message | `SVC-V1-E7` |

## 3. Rules every service follows
Written once in Platform Core and in `ARCHITECTURE.md` §9, not repeated here: independent code, schema, API contract, MCP tools, UI components, version and deployment; app-agnostic, with no DocFlow-specific logic; API first, agents first; secure by default.

## 4. Who it is for
Developers and agent builders who call the services directly, and the apps built on them (Nikhil, 28 Nov 2026: SVC is customer-facing, for developers). Their go-live, operations and business-readiness epics are written in `SVC-V1-E9-01` (#261).

## 5. How each service evolves
From consuming a cloud service to providing the capability itself, without its contract changing for the apps that use it (`ARCHITECTURE.md` §8; the steps per service are on each service's page).

## 6. Out of scope for V1
Everything in `docs/services/v2/EPICS.md`: hand-built passwordless identity, many documents at once, LLM as judge, enrichment and chat correction, saved payment methods, SMS and push notifications, agent roles and permissions.
