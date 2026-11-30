---
name: record-token-costs
description: Record what a piece of work cost in tokens and dollars, by story, and update the Token Costs table on the How It's Built page. Use in every pull request before it is marked ready for review (Nikhil's rule), at the end of a working session, or when asked about token cost, spend, rework cost or token yield.
---

# Record token costs

Keeps a running ledger of what each story cost to build with Claude Code, and splits it into build, rework and scaffolding.

## Where things are

| File | What it is |
|---|---|
| `scripts/costs/extract_session.py` | Measures tokens and cost per request from a session transcript |
| `docs/process/token-ledger.json` | The ledger: one row per request, with the story, kind and phase assigned by hand |
| `docs/process/token-classes.json` | The Token Costs row of each ledger area whose key names no epic (CORE-V1-E8-16) |
| `scripts/costs/build_costs.py` (`npm run costs`) | Rolls the ledger up into `app/how-its-built/costs.ts` and `docs/process/TOKEN-COSTS.md` |
| `scripts/costs/issue_fields.py` (`npm run issue-fields`) | Every issue's six GitHub issue fields, in `docs/process/issue-fields.json`, with what was last applied |

## Steps

1. Find the session transcript: `~/.claude/projects/<project folder>/<session id>.jsonl`. Cloud sessions are deleted when they end, so record before the session closes.
2. Run `python3 scripts/costs/extract_session.py <transcript> [split-time ...] > /tmp/requests.json` (use your scratchpad). Pass the session's existing `splits` from the ledger, plus a new split time wherever one request covered more than one story: use the time of the commit that finished each story, so each gets its own cost.
3. Add the new requests to the ledger. For a session already in the ledger, update the rows it has and append the new ones; match rows by session and timestamp, never by position alone. Add the session's `by_kind_usd` and rates to `sessions`.
4. For each new row, set:
   - `area`: a story key from `stories` (add a new key with its name if needed), or a scaffolding area name;
   - `kind`: `build`, `rework` or `scaffolding`;
   - `summary`: a neutral one-line description of the request. Never copy the person's words.
   - `phase`: `product`, `engineering` or `mixed` (see "How to tag the phase" below). A `mixed` row also gets `productShare` and a `phaseNote` saying what each part was.
5. A new story area whose key names no epic (for example `P0-SITE`) needs its row on the table under `epics` in `docs/process/token-classes.json`. `npm run costs` stops on a request with no phase, a mixed request with no share, or an area with no epic.
6. Run `npm run roadmap:v7 -- --offline` and `npm run total-cost` (the projected tokens are the done stories' average tokens by size and phase, at the API prices in `docs/process/api-prices.json`: CORE-V1-E8-18 PR 3b), then `npm run costs`, then `npm run build`.
7. Fill the GitHub issue fields (CORE-V1-E8-18 PR 3c): run `npm run issue-fields`. It writes every story and epic issue's six values (Product Estimate, Eng Estimate, Product Actual, Eng Actual, P&E Actual Token Cost, P&E Proj Token Cost) to `docs/process/issue-fields.json` and lists the issues whose values changed since they were last applied. For each listed issue, call the GitHub `issue_write` tool (`method: update`) with `issue_fields` set to exactly those six values; never type a value by hand. Then run `npm run issue-fields -- --applied <numbers, comma-separated>` (or `all`) for the issues that took the values, and commit the file. Many issues at once (for example after a roadmap change) are best applied by a subagent given the list. Also run it after closing an issue.
8. In the pull request, state the totals, with Product and Engineering so far, and anything unusual (for example a large context reload).

## How to tag the phase

Every request carries the phase of the work it did (CORE-V1-E8-18 AC2 and AC6; rules in `docs/platform/core/shared/v1/DECISIONS.md`, 30 Nov 2026). The phase, not the story, decides the side on the Token Costs table, so one story can count on both sides.

- **`product`**: everything up to ready to develop. Requirements, stories and acceptance criteria, questions, proposals and recommendations, decisions, plans, estimates and roadmaps, articles and other non-technical writing, UX, and the technical design (API spec, data model, schema, architecture, sequence diagrams, architecture review).
- **`engineering`**: the build, tests and release. Code, site pages and tabs, scripts and generators, components, cloud and tool set-up.
- **`mixed`**: a request that did both. Split evenly: `"productShare": 0.5`, and a `phaseNote` such as `"wrote the story (product), built the tab (engineering)"`. Prefer splitting the request at a commit time (step 2) when the two parts are cleanly apart.
- **Rework** counts to the phase that does it, with the cause in the summary: a change to a built page or script is engineering rework, even when a requirement changed; a change to a story, design or plan is product rework.
- **Pre-requisites** (`kind: scaffolding`) are tagged by subject: product topics (PRDs, discovery, planning, product questions) `product`; scripts, tooling, access and site set-up `engineering`; a request with no clear subject `mixed` at 0.5. They stay one row on the table (`CORE-V1-E8-17` is for later).
- The 333 requests up to 30 Nov 2026 were tagged once by `scripts/repo/ledger_phases.py`; never re-run it. To re-tag a past request, edit its row and say so in the pull request.

## How to classify the kind

- **Build**: the request produced something that was kept.
- **Rework**: the request changed or fixed something already delivered for the same story, because a requirement changed or a mistake was found. A review finding is rework. A new requirement on a delivered story is rework.
- **Scaffolding**: tied to no story. Questions and explanations, product discovery, tooling and access problems, process (comments, merges).
- A request that mixes kinds goes to the kind that used most of its effort. Note the mix in the summary.

## Rules that are easy to get wrong

- Never enter a cost by hand. If the extractor reports `null`, the tool had not priced it yet: leave it `null` and it shows as pending. Re-run at the next update; earlier rows are refreshed by timestamp, so pending rows fill in.
- If the session is ending and some rows are still `null`, they will never be priced. Run `python3 scripts/costs/estimate_pending.py <transcript> <requests.json>` and put each result in that row's `estimated_usd`, never in `cost_usd`. It is an upper bound shown apart from the measured totals (Nikhil's request on PR #158).
- Record the session's `overhead_usd` (what the tool charged beyond the recorded responses). It is shown under scaffolding, never spread over stories; on the Product and Engineering split it is shared in proportion to what each side measured.
- Do not change past classifications or phases without saying so in the pull request.
- Tokens include context re-read from the cache. They are most of the volume but the cheapest part; the cost column is what matters for money.
- A request sent after a break of more than an hour carries the cost of reloading the whole conversation. That is real cost and stays with that request.
