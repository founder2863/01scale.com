# Two-phase sizes: proposal for review (CORE-V1-E8-18, PR 1 of 3)

`sizes-proposal.csv` proposes a **product size** and an **engineering size** for every V1 story in scope of `docs/process/cost-model.json` (188 stories: MVP1 and AutoRep, done stories included). Nikhil reviews it; the approved sizes go into the epics files in PR 2, with roadmap v7. Nothing else changes in this PR: story text and acceptance criteria stay as they are.

Sizes (Nikhil, 27 Nov 2026): **XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15 person-days**, or **none**. Each size is that phase's full effort, joint time included. The product phase runs to ready to develop, technical design included (API spec, data model, schema, architecture, sequence diagrams); the engineering phase is build, tests and release.

## How the sizes were proposed

| Stories | Product | Engineering | Why |
|---|---|---|---|
| Identity, Upload, Extraction, Review, Payment, Delivery and DocFlow (E0 to E7), not built | XS | today's size | Designs exist; XS is the remainder for refinement and acceptance (Nikhil, 28 Nov 2026). Today's size already measured the build. |
| Set-up stories (Cognito pool, S3 and IAM, CI, production environments, staging, backups) | none | today's size | Engineering only, like the sandbox set-up in the story. |
| DocFlow business readiness (E10 to E16) | today's size | none | Product only, except where the story ships something in the product (marketing agent, analytics, pricing page, onboarding, vulnerability tooling, AI disclosures, demo data). |
| DocFlow go-live (E9) | by story | by story | Strategy, documents and UAT are product; environments, testing and hypercare are engineering. |
| AutoRep | S for M stories, XS for S stories | today's size | AutoRep's technical design is not done yet, so its product phase is still open. |
| Platform Core, 01scale site, cost tooling, done stories | by story | by story | Sized from what the work was: content, rules and planning are product; scripts, pages and packages are engineering. |

`SVC-V1-E9-01` (#261) is sized only for writing the go-live and business epics, not for the epics it will add.

## Totals

| | Stories | Today | Product | Engineering | Two-phase total |
|---|---:|---:|---:|---:|---:|
| Not built | 139 | 861 | 449 | 555 | 1,004 |
| Done | 49 | 269 | 143 | 207 | 350 |
| **All** | **188** | **1,130** | **592** | **762** | **1,354** |

The two-phase total is 20% above today's sizes; roadmap v6 added 35% on top of the sizes (10% product and 25% joint), and those add-ons are retired. 151 stories have both phases, 31 are product only and 6 engineering only.

## Where the proposal differs most from today's size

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
| 01SCALE-V1-E0-16 MCP section, E0-32 Products menu | M | S | S | −2 each | |

Most other stories change by +1 (an XS product remainder on a designed story: 87 stories) or +3 (an S on the other side: 46). 36 are unchanged.
