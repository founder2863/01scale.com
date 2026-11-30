---
name: estimate-human-cost
description: Work out what a human team would cost for each 01scale story, so far and projected, from the story sizes in the epics files, and refresh the data behind the human cost on the site. Use when a story's GitHub issue is closed (to state its estimated development cost), when stories are added or resized, or when asked what the work so far, or all of MVP1, would cost a human team.
---

# Estimate human cost

One script works out the human team's cost from the stories, so the site, the issues and the projections use the same numbers and none is typed by hand (story `CORE-V1-E8-09`).

## Where things are

| File | What it is |
|---|---|
| `docs/process/cost-model.json` | Person-days per size (XS 1, S 3, M 8, L 15, none 0), the rate per role, the scope, the token allocation of epic-level ledger rows, and the done stories saved from GitHub |
| `scripts/costs/human_costs.py` (`npm run human-costs`) | Reads the epics files, the closed issues and the token ledger; writes `app/how-its-built/human-costs.ts` |
| `scripts/costs/tests/` (`npm run test:costs`) | Tests on a small synthetic epics file |
| `docs/platform/core/shared/v1/DECISIONS.md` | Where the sizes, the rate and the scope were decided |

## When to run it

- **When a story's issue is closed.** Close the issue first, then run `npm run human-costs`: the done list comes from closed issues. Take the story's size, person-days and estimated human cost from the script's output (or `human-costs.ts`) for the closing comment (CLAUDE.md step 8), with its measured token cost from the Token Costs table.
- **When stories are added or resized** in any product's `EPICS.md` (`docs/<product>/v<N>/EPICS.md`; the list is `scope.epics_files` in `docs/process/cost-model.json`).
- **When the cost model changes** (for example when `CORE-V1-E8-02` sets the rates per role).

Commit `docs/process/cost-model.json` and `app/how-its-built/human-costs.ts` together in the same PR.

## Steps

1. `npm run human-costs`. It reads closed issues with `gh api search/issues` and saves them in the cost model, so the site build needs no network. Without network, `npm run human-costs -- --offline` rebuilds from the saved list and says so.
2. Read the summary it prints: so far, projected, and any story with no size (TBD).
3. If you changed the script, `npm run test:costs`.
4. `npm run build`, then state the two totals in the PR description.

## Rules that are easy to get wrong

- **Sizes only from the epics files.** Every V1 story has two sizes on one line, `- **Sizes:** product M · engineering S` (`CORE-V1-E8-18`); either can be none. A story is priced as its **product days at the product manager rate plus its engineering days at the engineer rate**. A story with no size (a V2 story still has one `— S|M|L` in its heading, counted as engineering) is **TBD** when it has none: listed, left out of the totals, never guessed.
- **The rates are assumptions** until `CORE-V1-E8-02` sets a loaded rate per role: $1,000 per person-day for an engineer (Nikhil, 22 Nov 2026) and the same for a product manager (Nikhil, 26 Nov 2026). Say "assumption" wherever the figure appears: the issue comment, the PR, the page. In the closing comment, show the sum: product days × the product manager rate + engineering days × the engineer rate.
- **Nothing entered by hand.** Never type a cost into `human-costs.ts`, the done list or a page; change the epics file or the cost model and run the script.
- **Done means the issue was closed as completed.** A story built without an issue (AutoRep stories live in the file only) is not counted as done (Nikhil on PR #159).
- **Scope:** MVP1 (E0 to E8, the cost work included; Nikhil on PR #159) and AutoRep V1 (E1 to E6). MVP2 is out.
- **Measured token cost** is the ledger's build + rework cost, the same as the Token Costs table. A ledger entry covering several stories ("01SCALE-V1-E0-36 to 01SCALE-V1-E0-42") is split by person-days and marked shared. An entry naming only an epic or no story is listed as unassigned, not spread over stories, unless `token_allocation` in the cost model names the stories that now hold that work (the design rows recorded per epic, `CORE-V1-E8-18`): then it is split over them by product days.
