# Platform Core V2 — Epics and stories

Source: `docs/apps/docflow/v2/PRD.md`. Evals: `docs/evals/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/v1/EPICS.md`). Moved here from the former `MVP2-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Same conventions as MVP1: one issue per story, AC in Given / When / Then, sizes S / M / L. Every story names the **Service** that owns it and carries an **API design** and a **Database design**; see `docs/architecture/`.

---

## E15 · Platform gateway (MVP2 "h")
**Goal:** move the platform's protections from hosting settings into the gateway service itself.

### CORE-V2-E15-01 · Rate limiting built into the gateway — M
Decided by Nikhil on 17 Nov 2026 (issue #21): MVP1 uses Vercel firewall rules; MVP2 builds rate limiting into the gateway service.
As the owner, I want rate limits that are part of the platform's own code, so they are versioned, tested and the same wherever the gateway runs.
- **AC1:** The gateway limits requests per IP (300 a minute), per user (10 changes and 60 reads a minute to begin with, decided on #64, and higher on paid plans, `SVC-V2-E13-06`) and per API key, with tighter limits on Identity's sign-in endpoints. Values are configuration, not code.
- **AC2:** Over a limit, the answer is `429 rate_limited` with `Retry-After`, and every response carries `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`.
- **AC3:** Counters are shared by every running copy of the gateway, so a limit holds across instances.
- **AC4:** The Vercel firewall rules from MVP1 are removed once the gateway's limits are live, and `docs/infra/` says so.
- **AC5:** A test proves a burst over the limit is refused and the window resets.
- **Service:** Gateway
- **API design:** No new endpoints. Adds the `RateLimit-*` response headers and `429 rate_limited` to every route.
- **Database design:** No tables: the gateway holds no data. Counters live in a shared key-value store (for example Upstash Redis); the store is chosen in the story, with its trade-offs in the decision log.

### CORE-V2-E15-02 · AI usage and budget as a platform component — M
Decided by Nikhil on 21 Nov 2026: in MVP1 each app counts its own Claude budget ($5 on Opus 5.5, then $5 on Haiku 5.5, a month); MVP2 moves the counting into the platform.
As the owner, I want one place that counts every Claude call from every service and app, so budgets are enforced the same way everywhere and no app has to build its own counter.
- **AC1:** A Platform Core component records each Claude call (app, service, model, tokens in and out, cost) and answers, before a call, which model the caller may use: Opus until its budget is used, then Haiku, then none until next month.
- **AC2:** Budgets are configuration per app, not code. The MVP1 values carry over: $5 on Opus and $5 on Haiku a month for each app.
- **AC3:** Extraction (`SVC-V1-E3-02` AC7) and AutoRep (`AUTOREP-V1-E6-02`) stop counting their own spend and use this component; their behaviour for a person does not change.
- **AC4:** It records numbers only, never prompts, documents, reviews or replies (Nikhil's privacy rule).
- **AC5:** The Costs page shows each app's spend this month against its budget.
- **Service:** Platform (service template and a shared usage store)
- **API design:** Designed in the story when it is picked up: a check before a call and a record after it, callable only with a service token.
- **Database design:** Designed in the story: one table of usage rows (app, service, model, tokens, cost, created_at) in the component's own schema.

---

## E16 · Permission checks in every service
**Goal:** the service template checks permissions for every service.

### CORE-V2-E16-04 · Permission checks in every service — L
As the owner, I want every service to check permissions the same way, so roles and groups mean the same thing everywhere.
- **AC1:** Access tokens carry the workspace and the caller's effective permissions in it (or a reference the service resolves and caches). The service template's `requirePermission("review:task.complete")` replaces scope checks in every endpoint.
- **AC2:** Records are owned by the workspace (`owner_id` becomes the workspace ID). A record in another workspace still answers `404`; a record in my workspace without the permission answers `403 permission_denied` naming the missing permission.
- **AC3:** Every audit event records the person, the acting agent if any, the workspace and the role that allowed it.
- **AC4:** A migration moves every MVP1 record to its owner's personal workspace with no change for the user; each service migrates only its own schema.
- **Service:** Service template, then every service
- **API design:** No new endpoints. Every endpoint's spec names its permission instead of its scope; `403 permission_denied` is added to the shared error codes.
- **Database design:** In every service, `owner_id` refers to a workspace (still a plain ID, no cross-schema key); audit events add `workspace_id` and `role_id`.
