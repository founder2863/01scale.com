# Platform services V1: decision log

## 2026-11-17 · Services act for a user with a delegated token

**Decided by:** Nikhil, after Claude's architecture review (finding B2, `docs/architecture/reviews/2026-11-17-mvp1.md`). Discussion: issue #24.

**Problem.** Some steps run with no person present: DocFlow's handling of `extraction.job.completed` (read the fields, create a Review task), and Extraction's background fetch of the file. There is no user token to pass on, but every service must still know which user the work is for.

**Options.**

| | A: delegated token (chosen) | B: service token plus `owner_id` |
|---|---|---|
| How | A service, signed in as itself, asks Identity's `POST /token` for a 5-minute token for a named user (`on_behalf_of`, the token-exchange pattern of RFC 8693) | A service calls others as itself and names the user in the body |
| Ownership rule | One, in every service: the token's user owns it | Two paths in every service |
| Audit | User and acting service (`act` claim) | Depends on each service copying `owner_id` |
| Contracts | Lose fields (`owner_id`, `user_id`) | Gain fields |
| Cost | More to build in Identity first; an extra call per step, cached for 5 minutes | Quicker; the rule is copied six times |
| Risk | A powerful service credential, limited by an allow-list, narrow scopes and 5-minute tokens | One mistake in one service exposes any user's data |
| Later | The model OAuth for agents uses | Likely replaced |

**Why A.** I keep the security rule in one place and every service simple, and audit always shows who acted for whom. The extra work lands once, in Identity, the service I know best.

**Consequences.**
1. Identity's `POST /token` gains:
   - a client-credentials grant for services and apps (secrets hashed in Identity, held in environment variables), with claims `auth: service`, `app`, `sub: service:<name>`;
   - the `on_behalf_of` exchange, with claim `act`, for allowed services only, and never with scopes for keys, passwords or accounts.
2. The service template adds `requireService(scope)` and records `act` in audit events.
3. DocFlow and Extraction use delegated tokens. Upload drops `owner_id`. Payment and Delivery take the user from the token.
4. ARCHITECTURE.md's sequence diagram shows which calls use a user, delegated or service token.

## 2026-11-23 · Results are held for the app until it releases them

**Decided by:** Nikhil, on Claude's recommendation (raised on PR #163, recorded in STATUS.md, confirmed 23 Nov 2026). Stories: `SVC-V1-E3-08`, `SVC-V1-E4-06`, `DOCFLOW-V1-E5-05`.

**Problem.** DocFlow shows a four-field preview before payment and everything after (`DOCFLOW-V1-E5-03` AC1 and AC3), enforced in DocFlow's own API. But the person owns their Extraction job and their Review task, so their own token, or an API key, can read every field straight from `GET /api/extraction/v1/jobs/{jobId}/fields` or `GET /api/review/v1/tasks/{taskId}?all=true`. DocFlow's paywall can be walked around. The services cannot simply refuse: they know nothing about payment, and must not (platform services are app-agnostic).

**Nikhil's direction.** API first: the app gets the preview data, then payment, then the full data.

**Options.**

| | A: an app-agnostic hold (chosen) | B: DocFlow owns the work and proxies every read | C: leave it |
|---|---|---|---|
| How | An app that starts a job or task for a person may mark it `hold: true`, with a delegated token; the acting app (`act`) becomes `held_by`. While held, the owner sees only the flagged fields; the holder sees everything and releases the hold when its own condition is met. | DocFlow creates jobs and tasks as itself, so a person's token can read nothing, and DocFlow serves every read, review screens included. | Hide fields only on DocFlow's screens. |
| Services stay app-agnostic | Yes: they learn "held until the app releases", never "payment". | Yes, but each service loses its direct users. | Yes. |
| Components call their own API | Yes: Review's components still call Review; the owner can review the flagged fields. | No: Review's screens would have to go through DocFlow. | Yes. |
| DocFlow stays thin | Yes: two release calls on `payment.order.paid`. | No: it proxies Extraction and Review. | Yes. |
| Paywall holds through the API | Yes. | Yes. | No. |
| Reusable | Every later app (Procure-to-Pay, Order-to-Cash) can gate results the same way. | Each app rebuilds the proxy. | No. |

**Decision.** A. The hold is placed only with a delegated token, so a person cannot place or lift one; only the holder can release it, and release is safe to repeat. While held, the owner may still decide the flagged fields (Review answers `404` for the others). DocFlow starts jobs and tasks held, reads results as the holder for the preview, checks and downloads, and releases both when the order is paid.

**Consequences.**
- Extraction and Review each gain `hold` on create, `held_by` and `released_at` columns, and a `POST …/release` endpoint (Access: Service). No MCP tool: a release is never done for a person by an agent.
- DocFlow's token rule changes: starting an extraction and reading results use a delegated token, because DocFlow is the holder.
- If a release fails after payment, the event is retried; the person is not blocked, because downloads are built by DocFlow as the holder.

## 2026-11-23 · A person's own extraction jobs have a free daily quota

**Decided by:** Nikhil, on Claude's recommendation (option 1). Story: `SVC-V1-E3-09`.

**Problem.** The hold stops a person reading DocFlow's held results, but the document is theirs and Extraction is a product in its own right: they can start their own job, without a hold, and read every field. No design can stop someone extracting their own document while the Extraction API is open to them, so the real question is what direct use costs. Until now only the gateway's rate limit applied, so direct use was free and every job a Claude call.

**Options.**

| | 1: a free daily quota for jobs a person starts (chosen) | 2: only apps may start jobs |
|---|---|---|
| Closes the free route around DocFlow's paywall | Down to a small free allowance | Completely |
| Agents first (an agent can use Extraction for a person) | Yes | No |
| Extraction sellable on its own | Yes: the quota is its free tier; a paid plan follows (`01SCALE-V1-E0-28` AC6) | No |
| Caps Claude spend | Yes | Yes |

**Decision.** 1. A person may start 3 jobs a day themselves (configurable), reset at 00:00 UTC; jobs an app starts count toward the app. Past the quota: `429 quota_exceeded`. `GET /usage` (and its MCP tool) shows what is left. The paid plan beyond the quota is a Monetization decision (`01SCALE-V1-E0-28`).
