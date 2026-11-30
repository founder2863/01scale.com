# Gateway V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the Platform Core V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E15 · Platform gateway (MVP2 "h")
**Goal:** move the platform's protections from hosting settings into the gateway service itself.

### GATEWAY-V2-E15-01 · Rate limiting built into the gateway — M
Decided by Nikhil on 17 Nov 2026 (issue #21): MVP1 uses Vercel firewall rules; MVP2 builds rate limiting into the gateway service.
As the owner, I want rate limits that are part of the platform's own code, so they are versioned, tested and the same wherever the gateway runs.
- **AC1:** The gateway limits requests per IP (300 a minute), per user (10 changes and 60 reads a minute to begin with, decided on #64, and higher on paid plans, `PAYMENT-V2-E13-06`) and per API key, with tighter limits on Identity's sign-in endpoints. Values are configuration, not code.
- **AC2:** Over a limit, the answer is `429 rate_limited` with `Retry-After`, and every response carries `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`.
- **AC3:** Counters are shared by every running copy of the gateway, so a limit holds across instances.
- **AC4:** The Vercel firewall rules from MVP1 are removed once the gateway's limits are live, and `docs/infra/` says so.
- **AC5:** A test proves a burst over the limit is refused and the window resets.
- **Service:** Gateway
- **API design:** No new endpoints. Adds the `RateLimit-*` response headers and `429 rate_limited` to every route.
- **Database design:** No tables: the gateway holds no data. Counters live in a shared key-value store (for example Upstash Redis); the store is chosen in the story, with its trade-offs in the decision log.
