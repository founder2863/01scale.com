# Gateway V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the Platform Core V1 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E0 · Foundation
**Goal:** the plumbing every later epic relies on.

### GATEWAY-V1-E0-08 · Gateway — M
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

---

## E1 · Route protection
**Goal:** every route behind the gateway and the service template requires a signed-in user or a valid key.

### GATEWAY-V1-E1-06 · Route protection — S
- **AC1:** Middleware redirects signed-out users from `/documents`, `/review`, `/pay`, `/success` and `/account` to sign-in, and returns them to the page they asked for afterwards.
- **AC2:** The gateway returns 401 without a valid session or API key. Each service verifies the access token itself and returns 404 (not 403) for other users' resources, so IDs can't be probed.
- **Service:** Gateway and service template
- **API design:** No new endpoints. The gateway turns a session cookie or API key into an access token (`POST /api/identity/v1/token`) and forwards it. Every service verifies the token itself against `GET /api/identity/v1/jwks`, returns `401` without one and `404` for other users' resources.
- **Database design:** No schema change. Every query on a user-owned table filters by `owner_id` in the data-access layer, not in the route.
