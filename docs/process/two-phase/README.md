# Two-phase sizes (CORE-V1-E8-18)

**Approved:** PR #281 merged this proposal unchanged on 29 Nov 2026, and PR 2a put the sizes into the epics files (`scripts/repo/two_phase_sizes.py`). The epics files now hold the sizes; this file is the record of how they were set.

`sizes-proposal.csv` proposes a **product size** and an **engineering size** for every V1 story in scope of `docs/process/cost-model.json`: the 188 stories written today (MVP1 and AutoRep, done stories included) and **86 new stories** proposed below, 274 in all. Nikhil reviews it; in PR 2 the approved sizes go into the epics files and the new stories are written with their issues, alongside roadmap v7. Story text and acceptance criteria already written stay as they are.

**Full effort, at story level only** (Nikhil, 28 Nov 2026): each story carries its full product and engineering effort, taken or projected, not only the work that is left. Estimates exist only on stories; an epic is a simple sum of its stories.

Sizes (Nikhil, 27 Nov 2026): **XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15 person-days**, or **none**. Each size is that phase's full effort, joint time included. The product phase runs to ready to develop, technical design included (API spec, data model, schema, architecture, sequence diagrams); the engineering phase is build, tests and release.

## How the sizes were proposed

| Stories | Product | Engineering | Why |
|---|---|---|---|
| Identity, Upload, Extraction, Review, Payment, Delivery and DocFlow (E0 to E7), not built | XS | today's size | The design documents are their own stories (below), so each build story's product phase is its refinement and acceptance (Nikhil, 28 Nov 2026). Today's size already measured the build. |
| Set-up stories (Cognito pool, S3 and IAM, CI, production environments, staging, backups) | none | today's size | Engineering only, like the sandbox set-up in the story. |
| DocFlow business readiness (E10 to E16) | today's size | none | Product only, except where the story ships something in the product (marketing agent, analytics, pricing page, onboarding, vulnerability tooling, AI disclosures, demo data). |
| DocFlow go-live (E9) | by story | by story | Strategy, documents and UAT are product; environments, testing and hypercare are engineering. |
| AutoRep | S for M stories, XS for S stories | today's size | AutoRep's technical design is not done yet, so its product phase is still open. |
| Platform Core, 01scale site, cost tooling, done stories | by story | by story | Sized from what the work was: content, rules and planning are product; scripts, pages and packages are engineering. |

`SVC-V1-E9-01` (#261) is sized only for writing the go-live and business epics, not for the epics it will add.

## New stories (86)

| Stories | How many | Sizes | Why |
|---|---:|---|---|
| **Design documents**, one story per document per product: API spec, data model, schema, user journeys, UI components and Read Me for Identity (`IDENTITY-V1-E1-11` to `-16`), Upload (`UPLOAD-V1-E2-06` to `-11`), Extraction (`EXTRACTION-V1-E3-11` to `-16`), Human Review (`REVIEW-V1-E4-07` to `-12`), Payment (`PAYMENT-V1-E6-06` to `-11`), Delivery (`DELIVERY-V1-E7-04` to `-09`) and DocFlow (`DOCFLOW-V1-E5-06` to `-11`, the epic its design was recorded on) | 42 | product S each (API spec M where it has 7 or more endpoints, or Cognito; Read Me XS; a two-table schema or a two-component library XS); engineering none | Backfilled and done. The design was recorded per epic in the ledger; each document's story carries its share. With the design in its own stories, a build story's product XS is its own full product effort (refinement and acceptance). |
| `CORE-V1-E0-58` Design every module with the design skills | 1 | product S | The ledger's DESIGN-ALL rows. |
| `CORE-V1-E0-59` Architecture review of the whole design | 1 | product M | The ledger's ARCH-REVIEW rows: review skill, report and every finding fixed. |
| **00 "PRD and epic"**, one per V1 epic (33) | 33 | product XS for an epic of 1 or 2 stories, S for 3 to 9, M for 10 or more; engineering none | AC3. Done: every epic is written. |
| `CORE-V1-E0-60` MCP fundamentals | 1 | product M, engineering M | Not started. Tool naming and descriptions, inputs and outputs from the API contract, transport and auth, scopes, tools that need a person's approval, errors, pagination, idempotency, versioning, the gateway's combined server and tool evals. Also writes the **`design-mcp` skill** (`.claude/skills/`, following `DESIGN-RULES.md`) and adds it to `design-module`. |
| **MCP tools design** (`MCP.md`) for Identity (`IDENTITY-V1-E1-17`), Upload (`UPLOAD-V1-E2-12`), Extraction (`EXTRACTION-V1-E3-17`), Human Review (`REVIEW-V1-E4-13`), Payment (`PAYMENT-V1-E6-12`), Delivery (`DELIVERY-V1-E7-10`), DocFlow (`DOCFLOW-V1-E5-12`) and AutoRep (`AUTOREP-V1-E1-05`) | 8 | product S, engineering S | Not started. Each tool, its scope, whether it needs a person's approval, a sample call, and what agents may never do. Written with the `design-mcp` skill. Building the tools stays in `CORE-V1-E0-06` and the endpoint stories. |

**MCP design is done by product and engineering together, with equal effort** (Nikhil, 28 Nov 2026), so these nine stories carry the same size in both phases. With the tools designed, `01SCALE-V1-E0-16` (the MCP section on every module page) drops to product XS.

Numbers continue each epic's highest number across all products (`DOCFLOW-V1-E2-05` already holds E2-05, so Upload starts at 06). Nothing is renumbered.

## How the issue fields are filled (PR 3)

| Field | Value |
|---|---|
| Product Estimate, Eng Estimate | The story's sizes in person-days (XS 1, S 3, M 8, L 15, none 0), done stories included. |
| Product Actual, Eng Actual | Active time by phase ÷ 8 hours. Past sessions' transcripts are gone, so active time is measured from the ledger's request timestamps: the gap between consecutive requests in a session, each gap capped at 30 minutes (a longer gap is a break), given to the request's story and phase. Transcripts are used where they still exist. 0 where nothing is measured. |
| P&E Actual Token Cost | Measured USD from the ledger, both phases. 0 where nothing is measured. |
| P&E Proj Token Cost | Projected USD from the latest roadmap, from the story's two sizes at the measured product and engineering rates; **done stories keep their projection too**, so estimate and actual can be compared. |
| Epic issues | The sum of their stories' fields. |

## Totals

| | Stories | Today | Product | Engineering | Two-phase total |
|---|---:|---:|---:|---:|---:|
| Not built | 139 | 861 | 447 | 555 | 1,002 |
| Done | 49 | 269 | 143 | 207 | 350 |
| New: design (backfilled, done) | 44 | 0 | 140 | 0 | 140 |
| New: 00 PRD and epic (done) | 33 | 0 | 97 | 0 | 97 |
| New: MCP design (not started) | 9 | 0 | 32 | 32 | 64 |
| **All** | **274** | **1,130** | **859** | **794** | **1,653** |

On the 188 stories written today, the two-phase total (1,352 days) is 20% above today's sizes; roadmap v6 added 35% on top of the sizes (10% product and 25% joint), and those add-ons are retired. The 86 new stories add 269 product days and 32 engineering days that had no story before. Of the 188, 151 have both phases, 31 are product only and 6 engineering only.

## Where the proposal differs most from today's size (stories written today)

| Story | Today | Product | Engineering | Change (days) | Why |
|---|---|---|---|---:|---|
| SVC-V1-E9-01 Go-live and business epics for SVC and AutoRep | none | M | none | +8 | Had no size; writing several epics. |
| DOCFLOW-V1-E11-03 Joint marketing AI agent | M | M | M | +8 | An agent to build, not only a marketing plan. |
| 01SCALE-V1-E0-27 Metrics section | M | M | M | +8 | Live numbers need a data path; the open question stays in the product phase. |
| CORE-V1-E8-08 Token estimate and a story per document | L | L | S | +3 | Estimating every story is product work; the script on top. |
| CORE-V1-E0-44 Product names and versions (done) | L | S | L | +3 | The repository-wide move was the L; the naming itself is E0-55. |
| CORE-V1-E8-12 to E8-14 Roadmaps v4 to v6 (done) | M | M | S | +3 each | Planning models were the work; scripts on top. |
| CORE-V1-E8-05, E8-06, E8-17 | M | S | S | −2 each | Smaller than M once split. |
| EXTRACTION-V1-E3-10 Spike: extraction options | M | S | S | −2 | Its 8-day timebox covers both phases. |
| DOCFLOW-V1-E13-06, E14-05, E15-02 | M | S | S | −2 each | Split between product and a small build. |
| 01SCALE-V1-E0-16 MCP section | M | XS | S | −4 | The tools are designed in the MCP stories. |
| 01SCALE-V1-E0-32 Products menu (done) | M | S | S | −2 | |

Most other stories change by +1 (an XS product phase for refinement and acceptance: 87 stories) or +3 (an S on the other side: 46). 36 are unchanged.
