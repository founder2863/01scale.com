# PRD — Platform services V1 (shared): what applies to every service

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), written by Claude Code from existing documents only, for Nikhil's review (`CORE-V1-E0-44` AC2; split by `CORE-V1-E0-57`) |
| Epics | [`EPICS.md`](EPICS.md): what applies to all services (go-live for developers) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Each service | its own PRD, epics, decisions and design in `docs/services/<service>/v1/` (table below) |
| Built on | Platform Core V1: [shared PRD](../../../platform/core/shared/v1/PRD.md), [gateway](../../../platform/core/gateway/v1/PRD.md), [service kit](../../../platform/core/service-kit/v1/PRD.md) |

## 1. Summary
The platform services are 01scale's products for developers and AI agents: six independent services behind one gateway, each released, demoed and marketed on its own, with a UI, an API and MCP tools (`ARCHITECTURE.md` §2). Apps such as DocFlow and AutoRep are assembled from them. Each service is a product of its own, designed, built and released on its own, with its own versions (Nikhil, 28 Nov 2026; `CORE-V1-E0-55` AC1). This PRD holds only what applies to all of them.

## 2. The services
From `app/products/apps.ts` (the Products menu) and `ARCHITECTURE.md` §8.

| Service (its PRD) | What it does | Epic |
|---|---|---|
| [Identity](../../identity/v1/PRD.md) | Sign-in, sessions and accounts, for people and for AI agents (AWS Cognito through OIDC in V1) | `IDENTITY-V1-E1` |
| [Upload](../../upload/v1/PRD.md) | Files from a browser or an app's server, straight to private storage (AWS S3) | `UPLOAD-V1-E2` |
| [LLM Extraction](../../extraction/v1/PRD.md) | Documents into structured data, each field with a confidence score and evidence; its eval harness | `EXTRACTION-V1-E3`, `EXTRACTION-V1-E0` |
| [Human Review](../../review/v1/PRD.md) | A person checks only what the system is unsure about | `REVIEW-V1-E4` |
| [Payment](../../payment/v1/PRD.md) | A one-time payment with Stripe Checkout (test mode) | `PAYMENT-V1-E6` |
| [Delivery](../../delivery/v1/PRD.md) | Email to a user, with a record of every message | `DELIVERY-V1-E7` |

## 3. Rules every service follows
Written once in Platform Core and in `ARCHITECTURE.md` §9, not repeated here: independent code, schema, API contract, MCP tools, UI components, version and deployment; app-agnostic, with no DocFlow-specific logic; API first, agents first; secure by default.

## 4. Who it is for
Developers and agent builders who call the services directly, and the apps built on them (Nikhil, 28 Nov 2026: SVC is customer-facing, for developers). Their go-live, operations and business-readiness epics are written in `SVC-V1-E9-01` (#261).

## 5. How each service evolves
From consuming a cloud service to providing the capability itself, without its contract changing for the apps that use it (`ARCHITECTURE.md` §8; the steps per service are on each service's page).

## 6. Out of scope for V1
Everything in each service's `v2/EPICS.md`: hand-built passwordless identity, many documents at once, LLM as judge, enrichment and chat correction, saved payment methods, SMS and push notifications, agent roles and permissions.
