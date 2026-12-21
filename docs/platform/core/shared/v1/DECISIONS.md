# Platform Core V1 (shared): decision log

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
| A ledger entry for a whole epic's design ("UPLOAD-V1-E2 · Upload design") or no story | Listed as unassigned, not spread over the epic's stories, so no story shows a cost it was not measured against. | Spread over the epic's stories by size. |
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

### 2026-11-28 · Full effort per story, design stories, and the issue fields (CORE-V1-E8-18)

**Decided by:** Nikhil, on PR #281.

| Question | Decision |
|---|---|
| What a story's sizes mean | Its full effort in each phase, taken or projected, not only what is left. Estimates are at story level only; an epic is a simple sum of its stories. |
| Designed services and DocFlow, not built | The design gets its own stories, one per document (API spec, data model, schema, user journeys, UI components, Read Me) per product: 42 stories, backfilled and done, product only. Each build story keeps a product XS for its refinement and acceptance. |
| Ledger rows for all services (DESIGN-ALL, ARCH-REVIEW) | Two backfilled Core stories of their own, `CORE-V1-E0-58` and `CORE-V1-E0-59`. |
| Product Actual and Eng Actual | From the ledger's request timestamps: the gaps between requests in a session, each capped at 30 minutes, by story and phase, ÷ 8 hours; transcripts where they still exist. |
| P&E Proj Token Cost on done stories | Kept (the projection from the story's sizes), so estimate and actual can be compared. |
| MCP design | Missing so far: one Core story for the fundamentals (`CORE-V1-E0-60`, which also writes the `design-mcp` skill and adds it to `design-module`) and one `MCP.md` design story per service, DocFlow and AutoRep. MCP design is done by product and engineering together with equal effort, so each has the same product and engineering size (Core M, the others S). |

### 2026-11-29 · PR 2 in three steps, and how the sizes go in (CORE-V1-E8-18)

**Decided by:** Nikhil, after PR #281 merged.

| Question | Decision |
|---|---|
| PR 2 | Three PRs, in this order: **2a** sizes into the epics files and the 86 new stories with their issues; **2b** roadmap v7; **2c** human cost and Total Cost on the two sizes, built once on v7 (Total Cost's Projected tab reads the latest roadmap). Then PR 3: phase tags in the ledger and the issue fields. |
| Roadmap v6 | Already frozen on 28 Nov 2026 (commit `48cf35d`, before CORE-V1-E0-44 renamed the IDs), so no second freeze commit. |
| The old single size in a story's heading | Removed: the Sizes line is the only size of a V1 story. V2 stories keep theirs until they are sized. |
| Backfilled stories (42 design, 2 Core, 33 PRD and epic) | Written in 2a with open issues; closed in 2c, once human costs price product days at the product manager rate and engineering days at the engineer rate. |
| Their token cost | Each epic's design rows in the ledger are shared over its document stories by product size; DESIGN-ALL and ARCH-REVIEW go whole to CORE-V1-E0-58 and -59. The 00 stories have no measured cost: the epics were never recorded apart. |
| Roadmap v7 | Same team as v6 (2 product managers, 3 engineers). It also shows the work already done: the timeline starts at the first story, each done story in the week its issue closed, then the plan for the rest from the week of 30 Nov 2026. |

### 2026-11-30 · Human cost and Total Cost on two sizes (CORE-V1-E8-18, PR 2c)

**Decided by:** Nikhil (27 to 29 Nov 2026); applied in PR 2c.

| Question | Decision |
|---|---|
| A story's human cost | Its product days at the product manager rate plus its engineering days at the engineer rate (both $1,000 a day, assumptions until CORE-V1-E8-02). Replaces size × the engineer rate for issue closing (STATUS item 4) and for Total Cost's built stories. |
| Built stories on Total Cost | Priced on their two sizes, not on the roadmap's estimates: roadmap v7 plans only the work left. |
| Projected tokens on the Token Costs table | Each remaining story's product-phase tokens on the Product side and its engineering-phase tokens on the Engineering side, from roadmap v7 (no longer the whole story on its owner's side). |
| Epic-level design rows in the ledger | Allocated in `cost-model.json` (`token_allocation`) to the backfilled stories that hold that work, by product days; the ledger rows are unchanged. |
| The 71 backfilled issues | Closed with their PRs, measured token cost and human cost; AutoRep's 6 backfilled stories have no issues. |

### 2026-11-30 · PR 3: projected rates, filling the issue fields, a new session (CORE-V1-E8-18)

**Decided by:** Nikhil, after PR #363 merged.

| Question | Decision |
|---|---|
| Projected tokens per phase | Measured product and engineering rates (cost per person-day of each phase on done stories), applied to each remaining story's two sizes, plus 25% for questions and process until CORE-V1-E8-17. v6's ×3 engineering multiplier is dropped. **Replaced on PR #368 (below).** |
| Filling the six issue fields | A script (`npm run issue-fields`) computes the values into a data file; the `record-token-costs` skill has Claude apply the changed ones through the GitHub tools. No GitHub Action for now (it could not be tested from a cloud session and would need a token with issue-field access). |
| Where PR 3 runs | A fresh session: this one had grown too long, and every step re-reads it. |



### 2026-11-30 · PR 3b: projected tokens per story at API prices (CORE-V1-E8-18, PR #368)

**Decided by:** Nikhil, on PR #368. Replaces the "Projected tokens per phase" row above: a cost per person-day mixed the token estimate with the price, and read as an average of done work rather than what the API would charge.

| Question | Decision |
|---|---|
| How the projected tokens are estimated | Per story and phase, from historical data: a remaining story's tokens in a phase are those of the done stories with the same size in that phase. No per-day calculation. |
| Average or median | The average, to estimate on the high side. |
| The price | The published Claude API price list, in `docs/process/api-prices.json` with its date (Opus 5.5, the model most of the work ran on). Output tokens at the output price; the other tokens at the input mix measured in the ledger (cache reads, cache writes, fresh input). |
| A size with no done story (product L) | Scaled from the next smaller size by its days (L = M × 15/8). |
| Questions and process | Keep the 25% until CORE-V1-E8-17. |
| Human cost | Unchanged: $1,000 a day for a product manager and for an engineer (assumptions until CORE-V1-E8-02). The token projection prices tokens, not people. |
| The ×3 on engineering | Dropped (Nikhil on PR #368): the engineering estimate is based on the historical token burn of engineering work done with Claude Code, so no multiplier is needed. |
### 2026-11-30 · PR 3a: a phase on every ledger request (CORE-V1-E8-18)

**Decided by:** Nikhil (PR 3 split into 3a, 3b and 3c, 30 Nov 2026); the tagging rules are the story's AC2 and AC6, applied by Claude Code in PR 3a for his review.

| Question | Decision |
|---|---|
| How PR 3 ships | Three PRs: **3a** a phase on every ledger request, read by `npm run costs` and the `record-token-costs` skill; **3b** projected tokens per phase at measured rates; **3c** the six issue fields (`npm run issue-fields`) and closing #259. |
| The phase of a story request | `product` up to ready to develop (requirements, stories, questions, proposals, decisions, plans and roadmaps, articles, UX and the technical design, the architecture review included); `engineering` for the build, tests and release (code, pages, scripts, components, set-up); `mixed` for a request that did both, split evenly (`productShare: 0.5`) with what each part was in its `phaseNote`. |
| Rework | Counts to the phase that does it: a change to a built page or script is engineering rework, even when a requirement changed; a change to a story, design or plan is product rework. |
| Pre-requisites | Keep their classification by subject as it was in `token-classes.json` (1 product, 0 engineering, a share between is `mixed` with that share); still one row (`CORE-V1-E8-17` is for later). |
| The 333 past requests | Tagged by `scripts/repo/ledger_phases.py` (one-off, never re-run): a default phase per story area and 54 requests overridden from their summaries. Story requests: 113 product, 74 engineering, 25 mixed. |
| `token-classes.json` | Keeps only `epics` (areas that name no epic); its per-area and per-request shares are gone, replaced by the phases. This replaces the 27 Nov 2026 rule of 75% Product for API spec, data model and schema. |
| Effect on so far | Product $319.17 → $343.77, Engineering $229.35 → $204.74 (total unchanged, $548.52). Design work moves wholly to Product and cost-tooling builds move to Engineering. |

### 2026-11-30 · PR 3c: how the issue fields are measured (CORE-V1-E8-18)

**Decided by:** Claude Code, within Nikhil's rules of 30 Nov 2026 (the PR 3 entry above); Nikhil settled the last request and scaffolding on PR #369.

| Question | Decision |
|---|---|
| A request's active time | The gap to the next request of its session, at most 30 minutes; the last request of a session counts the full 30 minutes, since its end is not recorded (Nikhil on PR #369). |
| Which requests count | Build and rework by phase (a mixed one by its productShare), shared over the stories of a combined entry as its cost is. Questions and process (scaffolding) count too (Nikhil on PR #369): each session's scaffolding time goes to the stories worked on in that session, in proportion to their time there, on the side of its own phase; a session with no story work keeps it unassigned. |
| Days | Active minutes ÷ 60 ÷ 8 hours, to two decimals. It is Claude Code time with Nikhil, not a human team's days, so it is far below the estimates. |
| P&E Actual Token Cost | The measured build + rework cost; requests not yet priced count 0 until they are. |
| P&E Proj Token Cost | Every story, done ones included, at roadmap v7's averages by size and phase (PR 3b), plus 25%. |
| Epic issues | The sum of their stories' values. |


## 2026-12-11 · Each agent is its own epic, placed by owner

**Decided by:** Nikhil (session e84de0eb, PR #414). He chose "by owner" and "new IDs + id-map" from the options Claude Code offered.

**Why.** An agent has design work and development work, plus proof and release, so one design story in `01SCALE-V1-E19` and a build story elsewhere split one product across two epics. An epic per agent holds it all, and its issue closes only when the agent is designed and built.

**Options.**
- **By owner (chosen):** agents that build 01scale are Core epics; AutoRep's reply agent stays in AutoRep; `01SCALE-V1-E19` keeps only the framework, the Agents tab and the job search agent (outside the repository). This follows the CLAUDE.md rule that generic work goes down a layer and specific work goes up to its product.
- **All in 01SCALE:** one 01scale epic per agent. This keeps everything about agents together, but puts engineering work in the portfolio product.
- **A new AGENTS product:** the cleanest showcase, but a ninth product in the naming rules (`CORE-V1-E0-55`).

**IDs.** Moved stories get new IDs in their new epic. The old IDs go in `docs/process/id-map.json`; issues are renamed and re-parented. Merged PRs keep the old IDs.

**Mapping** (proposed in PR #414, applied on 11 Dec 2026 in its own PR; new epic issues and their 00 stories are named in `EPICS.md`):

| New epic | 00 | Design story | Build story |
|---|---|---|---|
| `CORE-V1-E17` Agent charter (stays) | `-00` | — | `-01` charter (stays) |
| `CORE-V1-E18` Architecture reviewer agent | new | from `01SCALE-V1-E19-04` (#403) | from `CORE-V1-E17-02` (#412) |
| `CORE-V1-E20` Backlog review agents | new | from `01SCALE-V1-E19-13` (#407, closed) | from `CORE-V1-E0-61` (#394) |
| `CORE-V1-E21` UX reviewer agent | new | from `01SCALE-V1-E19-14` (#408, closed) | from `CORE-V1-E0-62` (#397) |
| `CORE-V1-E22` Builder's agent | new | from `01SCALE-V1-E19-02` (#402) | none: in use; the charter governs it |
| AutoRep's reply agent | — | from `01SCALE-V1-E19-09` into AutoRep's epic E3, next free number (AutoRep has no issues, so #404 is closed as moved) | AutoRep's own stories |

`01SCALE-V1-E19` keeps `-00`, `-01`, `-11` and `-12`. The V2 agents (`01SCALE-V2-E19`, `CORE-V2-E17`) follow the same rule when V2 is planned. `CORE-V1-E19` is skipped so it is never confused with `01SCALE-V1-E19`.

## Roadmap v8: the agents that build the platform, planned upfront (`CORE-V1-E8-19`, Nikhil, 20 and 21 Dec 2026)

- **Options for the agent stories added after v7 started** (`CORE-V1-E17`, `CORE-V1-E18`, `CORE-V1-E20` to `CORE-V1-E22`, `01SCALE-V1-E19`; 15 stories, 52 person-days): (a) a side track, (b) under Later, (c) upfront. v7 took (b) on 21 Dec 2026 so it would build again, and was then frozen; v8 takes (c): "they will be required to build the platform".
- **How "upfront" is planned:** the agent stories open wave 1, before the foundation, and the service template (`SERVICEKIT-V1-E0-07`) needs the Core agents' last stories (`CORE-V1-E17-01`, `CORE-V1-E18-02`, `CORE-V1-E20-02`, `CORE-V1-E21-02`, `CORE-V1-E22-01`). `01SCALE-V1-E19` is in the same wave but gates nothing.
- **Plan start:** v8 plans the remaining work from Monday 21 Dec 2026 (v7: 30 Nov 2026).
- **Trade-off:** the foundation now waits for the agents. DocFlow goes live in month 17 without Claude Code and month 7 with it (v7 with the agents under Later: 14 and 6). Projected cost: $1,695,000 without Claude Code, $675,736 with it.
- **Also in v8:** every CxO enablement story (`DOCFLOW-V1-E10` to `DOCFLOW-V1-E16`) is S or XS ([DocFlow's decision log](../../../../apps/docflow/v1/DECISIONS.md)).
