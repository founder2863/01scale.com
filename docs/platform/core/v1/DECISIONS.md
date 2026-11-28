# Platform Core V1: decision log

## 2026-11-17 · Every call between services goes through the gateway

**Decided by:** Nikhil, resolving finding M2 of `docs/architecture/reviews/2026-11-17-mvp1.md`. Discussion: issue #21.

**Options.**
- **Through the gateway (chosen):** every caller uses `01scale.com/api/{service}/v1/…`, whether it is an app, a UI component or an agent.
- **Direct:** apps call each service's own deployment address.

**Why.** The platform components are independent apps among themselves: any app, internal or over the internet, can call them, so the gateway must always sit in between (reconfirmed on PR #72, 20 Nov 2026). 01scale is API first, and each service's UI components are designed on their own. A service's public API is its only interface. Every caller uses the same address, rules, rate limits, request IDs and logs, and where a service runs is known only to the gateway.

**Cost accepted.**
- One extra network hop per call.
- The gateway is critical for internal traffic, so it stays thin, with no logic and no data.

**Consequences.**
1. The gateway also passes through a valid access token (a service or delegated token), checking only its signature and expiry.
2. `callService()` always uses the gateway's address.
3. Services refuse requests that did not come through the gateway.
4. The "How it runs" diagram is updated to match.

## 2026-11-17 · Route events to the app that started the work; the app is the orchestrator

**Decided by:** Nikhil, resolving finding m3 of the same review. Discussion: issue #13.

**Options.**
- **Route by reference prefix now (chosen).**
- **Send every event to every subscriber, and filter when a second app arrives.**
- **Move to an event-driven architecture with a broker now.**

**Why.**
- With one app and one consumer per event, orchestration by the app is the simplest design to build, debug and explain (ARCHITECTURE.md §12.3).
- Routing by `reference` prefix (`docflow:` → DocFlow's webhook) keeps apps from seeing each other's events, without a broker.
- `identity.user.deleted` still goes to every service and app.

**Future.** When I build a second app on the platform, I will move to an event-driven architecture: services publish to a broker, and any number of consumers subscribe. The event shapes and the outbox stay; only the delivery changes.

**Consequences.**
1. The template's outbox routes by prefix (`EVENT_ROUTES`).
2. ARCHITECTURE.md §12.6 records the second app as the trigger for moving to events.

## 2026-11-22 · The assumptions behind the projection

**Decided by:** Nikhil, answering the questions on PR #125.

| Question | Decision |
|---|---|
| Scope | MVP1 only: Platform Core, the platform services, the DocFlow app (epics E0 to E7) and AutoRep V1, which is part of MVP1 (AutoRep epics E1 to E6; Nikhil's correction on PR #125). MVP2 is out. A value not calculated yet shows TBD. |
| Leadership and program management | 1 program manager, 1 engineering manager, 1 head of product. |
| Go-to-market team | One person each in sales, marketing, support, customer success, finance, compliance and security, onboarded once development reaches 50%. |
| Rates | Typical North American salaries, in USD, loaded for benefits, taxes and overhead. |
| Story sizes | A human scale, in person-days including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15. It replaces S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days in the epics files. |
| Claude Code side | Build tokens projected from the design work measured so far, times a stated multiplier for code and tests; one product manager full-time over Claude's timeline. |
| Tracking | GitHub issues for the E8 stories, as for other MVP1 stories. |

**Options not chosen.**
- Costing the whole roadmap including MVP2: left for later, so the first numbers rest on designed MVP1 stories only.
- Go-to-market from day one: too early; most functions have nothing to sell, support or certify before the product is half built.
- Keeping the old size scale: it understates a human team's work on production code.

## 2026-11-22 · How the human cost script reads the work (CORE-V1-E8-09)

**Decided by:** the build session, within the story; open to Nikhil's review on the PR.

| Question | Choice | Alternatives |
|---|---|---|
| Is E8 in the totals? | Yes (Nikhil on PR #159: E8 work should be counted). It replaces "E0 to E7, without E8 itself" above. The script still supports `exclude_epics` in the cost model, now empty. | Leave E8 out and list it separately (the PR's first version). |
| What counts as done? | An issue closed as **completed** (`reason:completed`), titled `[ID] Title`. Issues closed as not planned are not done. AutoRep stories have no issues, so they are never counted as done, even when built (Nikhil on PR #159). | Every closed issue; a status line in the epics file. |
| A ledger entry that covers several stories ("01SCALE-V1-E0-36 to 01SCALE-V1-E0-42") | Split by the stories' person-days, marked shared, as the issue comments did. | Equal split; leave it unassigned. |
| A ledger entry for a whole epic's design ("SVC-V1-E2 · Upload design") or no story | Listed as unassigned, not spread over the epic's stories, so no story shows a cost it was not measured against. | Spread over the epic's stories by size. |
| Measured token cost | Build + rework, the same figure as the Token Costs table; scaffolding stays out. | Include scaffolding. |

## 2026-11-27 · Token Costs by Product and Engineering (CORE-V1-E8-16)

**Decided by:** Nikhil (the structure and the rules, 27 Nov 2026); the build session applied them row by row, open to his review on the PR.

| Question | Decision |
|---|---|
| Structure | (a) Product: consumed so far, with the existing per-story columns, and projected for the remaining stories; (b) Engineering: the same two parts; (d) Total token cost: actual so far and projected. |
| Product | PRDs, epics and stories; business-function work (sales, marketing, operations, finance, customer success, legal); cost and roadmap work; non-technical documents; UX design (user journeys, UI flows). |
| Engineering | Code, architecture and sequence diagrams. |
| API spec, data model and schema | 75% Product, 25% Engineering (the engineering share is the discussions). |
| Pre-requisites (scaffolding) | Counted, split by subject: product topics to Product, scripts and site set-up to Engineering. |
| Future stories | The latest roadmap version's owner: product manager → Product, engineer → Engineering. |

**How the session applied them** (every row is in `docs/process/token-classes.json`, with a reason):

| Choice | Why | Alternative |
|---|---|---|
| A module design (API spec, data model, schema, journeys, components, read me) counts 75% / 25%, as a whole. | The API, data and schema documents are most of the work; journeys and components would raise the Product share. | Split each design request by document (not recorded in the ledger). |
| Site pages are code, so Engineering, unless the subject is cost or roadmap (CORE-V1-E0-13, 01SCALE-V1-E0-17, 01SCALE-V1-E0-31, 01SCALE-V1-E0-45, 01SCALE-V1-E0-54, E8) or a non-technical document (the Expensive Mistakes articles, 01SCALE-V1-E0-46, 01SCALE-V1-E0-47). | The rule names code as Engineering and cost and roadmap work as Product. | Count the home page and app Overview text as Product (open question on the PR). |
| Merge conflicts, pull requests, deployments and architecture decisions are Engineering pre-requisites; status, issue closing, cost recording and handoffs are Product. | Split by subject, as the rule says. | — |
| A request with no clear subject, or two (an unclear message; a merge conflict plus cost recording), is split evenly. | Neither side is more right. | Give it to one side. |
| Tool overhead (background calls) is shared in proportion to what each side measured. | It belongs to no request. | Leave it outside both sides. |
| Projected comes from Total Cost's cost by story, so both tabs show the same projection. | One number, one source: the roadmap's token rule. | Compute it again in `build_costs.py`. |

## 2026-11-27 · Token Costs table by epic (CORE-V1-E8-16, review on PR #257)

**Decided by:** Nikhil, after the first version of PR #257 ("too many data points").

| Question | Decision |
|---|---|
| Rows | One row per epic, once; then Pre-requisites (one row) and the total. No story-level view. |
| Columns | Product and Engineering, each Actuals and Projected, each Tokens, Build cost, Rework cost, Total; then a grand total of Actuals, Projected and Total (three columns, not four). |
| No data | "—". The roadmap projects one figure per story, so projected Tokens, Build and Rework are always "—". |
| Areas with no epic ID | A simple rule that keeps the structure: the first epic an area's ID names; site launch, design for every story, architecture, the architecture review, the 17 Nov decisions and analytics go to E0; AutoRep and MVP2 work get one row each. Recorded under `epics` in `docs/process/token-classes.json`. |
| Pre-requisites | One row for now. Making them an epic with stories, estimates and a projection is a future story, `CORE-V1-E8-17` (#258). |
| Phones | Not supported for this table: below 1280 pixels it shows "Open on a laptop or desktop to see this report." |

**Options not chosen.** A sticky first column with sideways scrolling, or one card per epic, on phones (Nikhil: no phone support for this report); projecting build and rework from the measured rework share (show "—" instead).

## 2026-11-27 · Stories in two phases, product then engineering (CORE-V1-E8-18)

**Decided by:** Nikhil, answering eight questions after PR #257.

A story starts as an empty shell. The product manager takes it to ready to develop (product phase, product token cost); engineers then build it (engineering phase, engineering token cost). Some stories are product only, some engineering only.

| Question | Decision |
|---|---|
| Size | Two sizes per story, product and engineering, either can be none. Replaces the flat 10% product share and 25% joint share. |
| Where ready to develop ends | Technical design (API spec, data model, schema, architecture, sequence diagrams) is in the product phase: design is done with PM and UX before development starts, and Nikhil is a technical platform PM who does it. Replaces the 75% / 25% rule. |
| Token ledger | Each request is tagged with its phase when recorded; past requests are re-tagged from their summaries. |
| Rework | Counts to the phase that does it, with the cause noted. |
| Joint time | Inside the two sizes. |
| Epic-level product work | Each epic gets a product-only story for its PRD and epic. |
| Re-estimating | Claude Code proposes both sizes for every story in a CSV; Nikhil reviews; they go into a new roadmap version, v7. |
| PR #257 | Merged as it is; the numbers move to the phase model in CORE-V1-E8-18. |
