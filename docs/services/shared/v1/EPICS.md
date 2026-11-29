# Platform services (shared) V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V1 epics file; content unchanged. Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none.

---

## E9 · Go-live and operations for developers
**Goal:** take the platform services live for developers and agent builders, with their own go-live, operations and business readiness (Nikhil, 28 Nov 2026: every customer-facing product has these epics; CORE and 01scale have none). The epics themselves are written by this epic's first story.

### SVC-V1-E9-00 · PRD and epic
As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).
- **AC1:** The epic "Go-live and operations for developers" has a goal and a scope here and an epic issue whose body states them.
- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).
- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.
- **Service:** docs and GitHub issues (product only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.
- **Sizes:** product XS · engineering none

Issue #331. Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed. Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**

### SVC-V1-E9-01 · Go-live and business-readiness epics for SVC and AutoRep
As a product leader, I want every customer-facing product to have its own go-live, operations and business-readiness work, so each one is ready before it goes live with its customers (Nikhil, 28 Nov 2026).

**Decided by Nikhil:** customer-facing products are DocFlow and AutoRep (end business users) and the platform services, SVC (developers). Each needs go-live, operations and business-readiness epics before it goes live. CORE is internal plumbing and needs none; neither does the site.

**Context:** epics E9 to E16 (48 stories: go-live and operations, sales, marketing, operations and support, finance, customer success, security, legal) were written for the DocFlow launch. Some acceptance criteria mix in the services (a SKU per platform service, a developer package, demo scripts for developers). AutoRep has none. Story `CORE-V1-E0-44` (#133) moved E9 to E16 unchanged to DocFlow (`DOCFLOW-V1-E9` to `E16`); this story does the rest.
- **AC1:** SVC has its own go-live, operations and business-readiness epics, written for developers and agent builders (API, MCP, keys, quotas, developer docs, developer support and pricing by API use).
- **AC2:** AutoRep has its own go-live, operations and business-readiness epics, written for its business users.
- **AC3:** The service-specific acceptance criteria in the DocFlow stories (service SKUs, the developer package, developer demos) move to the SVC stories, so each story covers one product.
- **AC4:** Every new story follows the two-phase model of `CORE-V1-E8-18` (#259): a product size and an engineering size, either can be none; most of this work is product only. Each epic gets its "PRD and epic" story, numbered 00.
- **AC5:** Each new story gets its issue, under the naming of `CORE-V1-E0-55`, as a sub-issue of its epic issue; the roadmap picks the stories up in its next version.
- **Sizes:** product M · engineering none
- **Service:** docs and GitHub issues (stories only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #261 (was `MVP1-E9-15`; its text was in the issue only until `CORE-V1-E0-44` added it here). **Status: not started.** Order: after `CORE-V1-E0-44`; sized with `CORE-V1-E8-18`, so it has no size yet. Nikhil will take it up later.

