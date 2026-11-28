# Token costs

What it costs to build 01scale with Claude Code, per story. Generated from `docs/process/token-ledger.json` by `npm run costs`; do not edit by hand.

Updated 2026-11-28. 319 requests across 12 session(s). Total **$512.54** for 1,171.0 million tokens.

## Per story

| Story | Requests | Tokens | Build cost | Rework cost | Total | Token yield |
|---|---|---|---|---|---|---|
| Phase 0 · Site launch (home page, demos, theme) | 7 | 5.09M | $2.65 | $0.70 | $3.35 | 78% |
| Design · API and database for every story | 2 | 9.80M | $3.08 | $8.09 | $11.17 | 22% |
| Architecture decision and Architecture page | 3 | 6.79M | $3.07 | $0.00 | $3.07 | 100% |
| IDENTITY-V1-E1 · Login design (Identity, version 1) | 6 | 13.64M | $9.90 | $9.04 | $18.94 | 38% |
| IDENTITY-V1-E1-01 · Cognito setup guidance | 4 | 3.17M | $1.00 | $0.00 | $1.00 | 100% |
| 01SCALE-V1-E0-10 · Products pages and navigation | 1 | 7.75M | $4.87 | $0.00 | $4.87 | 100% |
| 01SCALE-V1-E0-11 · Product vision page | 3 | 9.08M | $2.45 | $0.95 | $3.40 | 66% |
| CORE-V1-E0-12 · Design skills and How It's Built | 4 | 16.06M | $20.66 | $2.19 | $22.85 | 32% |
| CORE-V1-E0-13 · Token cost tracking | 6 | 36.86M | $8.44 | $5.53 | $13.97 | 26% |
| UPLOAD-V1-E2 · Upload design | 4 | 33.51M | $5.01 | $2.23 | $7.24 | 62% |
| EXTRACTION-V1-E3 · Extraction design | 1 | 15.65M | $4.03 | $0.00 | $4.03 | 100% |
| REVIEW-V1-E4 · Human Review design | 6 | 20.75M | $1.73 | $2.52 | $4.25 | 28% |
| DOCFLOW-V1-E5 · DocFlow app design (JSON and CSV output) | 1 | 2.67M | $0.94 | $0.00 | $0.94 | 100% |
| PAYMENT-V1-E6 · Payment design | 2 | 9.70M | $1.51 | $8.01 | $9.52 | 53% |
| DELIVERY-V1-E7 · Delivery design | 3 | 14.69M | $0.87 | $1.94 | $2.81 | 24% |
| IDENTITY-V1-E1-05, CORE-V1-E0-06 · Account management design | 3 | 9.04M | $1.77 | $16.48 | $18.25 | 21% |
| SERVICEKIT-V1-E0-07, GATEWAY-V1-E0-08 · Service template and gateway design | 1 | 1.39M | $0.95 | $0.00 | $0.95 | 100% |
| Architect skill and MVP1 architecture review | 3 | 19.69M | $3.31 | $4.09 | $7.40 | 29% |
| Founder decisions on MVP1 design questions (17 Nov) | 11 | 47.67M | $0.00 | $19.59 | $19.59 | 0% |
| 01SCALE-V1-E0-14 to 01SCALE-V1-E0-16 · Market Outlook, PRD Reference and MCP (stories) | 2 | 4.07M | $0.91 | $0.00 | $0.91 | 100% |
| 01SCALE-V1-E0-17 · Token yield explained on Token Costs | 2 | 11.77M | $2.19 | $0.00 | $2.19 | 100% |
| EXTRACTION-V1-E3-06 · Ask questions about my documents, RAG (story) | 1 | 4.21M | $0.84 | $0.00 | $0.84 | 100% |
| MVP2 stories: agents, roles and groups; scheduled payments; deactivation | 2 | 5.61M | $7.99 | $0.00 | $7.99 | 100% |
| Vercel Web Analytics on the site | 2 | 5.81M | $0.94 | $0.00 | $0.94 | 100% |
| 01SCALE-V1-E0-18 to 01SCALE-V1-E0-21 · Try it, design system, architecture section, section order (stories) | 1 | 4.05M | $1.55 | $0.00 | $1.55 | 100% |
| 01SCALE-V1-E0-22 to 01SCALE-V1-E0-30 · Platform Core, monitoring, security, product sections (stories) | 2 | 2.57M | $1.11 | $0.87 | $1.99 | 67% |
| 01SCALE-V1-E0-31 · Costs tab and the Claude demo budget | 1 | 5.08M | $1.66 | $0.00 | $1.66 | 100% |
| 01SCALE-V1-E0-22, 01SCALE-V1-E0-23 · Platform menu, Core and architecture pages | 1 | 7.34M | $2.21 | $0.00 | $2.21 | 100% |
| 01SCALE-V1-E0-21 · Module page sections and two entry pages | 3 | 8.79M | $1.19 | $1.04 | $2.23 | 54% |
| Apps by version, and AutoRep V1 PRD and epics (stories) | 2 | 7.63M | $1.60 | $0.92 | $2.52 | 54% |
| 01SCALE-V1-E0-32 to 01SCALE-V1-E0-35 · Products menu, app and service pages, a flow per app | 5 | 28.98M | $2.58 | $4.19 | $6.77 | 36% |
| 01SCALE-V1-E0-36 to 01SCALE-V1-E0-42 · Home page: cover, numbers, companies, academics, recommendations | 15 | 54.13M | $4.37 | $28.93 | $33.30 | 30% |
| 01SCALE-V1-E0-43 · Platform Architecture diagram | 2 | 5.29M | $0.95 | $0.00 | $0.95 | 100% |
| AUTOREP-V1-E6-03 · AutoRep overview diagram | 2 | 8.59M | $1.75 | $0.00 | $1.75 | 100% |
| CORE-V1-E8 · Total projected cost (tab and stories) | 4 | 20.03M | $10.38 | $8.96 | $19.34 (part pending) | 75% |
| CORE-V1-E0-44 · Product names and versions (story) | 10 | 63.73M | $42.79 | $0.08 | $42.86 | 100% |
| 01SCALE-V1-E0-47 · Payments article on Expensive Mistakes | 7 | 8.83M | $1.51 | $0.00 | $1.51 (part pending) | 75% |
| 01SCALE-V1-E0-45 · Total tokens so far on the Token Costs tab | 2 | 2.84M | $0.48 | $0.23 | $0.71 | 68% |
| 01SCALE-V1-E0-46 · Expensive Mistakes tab and four lessons | 2 | 3.44M | $1.27 | $0.00 | $1.27 | 100% |
| 01SCALE-V1-E0-48 · App pages with the module side menu | 2 | 3.80M | $1.29 | $0.00 | $1.29 | 100% |
| 01SCALE-V1-E0-49 · Section menu on phones, and Previous / Next | 2 | 4.57M | $1.19 | $0.00 | $1.19 | 100% |
| CORE-V1-E8-09 · Human cost script and skill | 2 | 4.91M | $0.00 | $0.00 | $0.00 (part pending) | 73% |
| 01SCALE-V1-E8-10 · Total Projected Cost page, four tabs | 1 | 3.39M | $0.00 | $0.00 | $0.00 (part pending) | 100% |
| CORE-V1-E0-19 · Design system (packages/ui-core), service UI packages (SERVICEKIT-V1-E0-07 AC6) and the DocFlow V1 clickable prototype (01SCALE-V1-E0-18 for DocFlow) | 6 | 61.08M | $13.62 | $6.39 | $20.02 | 60% |
| IDENTITY-V1-E1-09, EXTRACTION-V1-E3-07, REVIEW-V1-E4-05 · Account and admin UI components (ui-identity, ui-extraction, ui-review) | 1 | 16.68M | $4.46 | $0.00 | $4.46 | 100% |
| 01SCALE-V1-E8-11 · Name the navigation item "Total Cost" | 2 | 15.73M | $3.68 | $0.00 | $3.68 | 100% |
| 01SCALE-V1-E0-50 · One Overview for every app (with the 01SCALE-V1-E0-51 story written alongside) | 3 | 4.97M | $2.47 | $0.00 | $2.47 | 100% |
| 01SCALE-V1-E0-51 · DocFlow high-level design diagram | 1 | 5.37M | $0.00 | $0.00 | $0.00 (part pending) | 100% |
| EXTRACTION-V1-E3-08, REVIEW-V1-E4-06, DOCFLOW-V1-E5-05 · Results held for the app until it releases them (design) | 1 | 30.13M | $7.20 | $0.00 | $7.20 | 100% |
| EXTRACTION-V1-E3-09 · A free daily quota for jobs a person starts (design) | 1 | 13.54M | $3.20 | $0.00 | $3.20 | 100% |
| 01SCALE-V1-E0-52 · Design system page shows the components | 1 | 7.20M | $2.98 | $0.00 | $2.98 | 100% |
| 01SCALE-V1-E0-53 · Hide the app flow bands on module pages | 1 | 1.73M | $0.00 | $0.00 | $0.00 (part pending) | 100% |
| 01SCALE-V1-E0-54 · Roadmap tab on How It's Built | 7 | 20.86M | $3.13 | $6.48 | $9.61 | 33% |
| CORE-V1-E8-12 · Four estimates per story, and the plan without and with Claude Code | 5 | 57.82M | $18.49 | $1.81 | $20.29 | 91% |
| CORE-V1-E8-13 · Roadmap v5: a second product manager, and the cost of each plan | 1 | 13.40M | $3.72 | $0.00 | $3.72 | 100% |
| CORE-V1-E8-14 · Roadmap v6: product work two sprints ahead, environments early, and tokens in the cost | 1 | 13.82M | $3.70 | $0.00 | $3.70 | 100% |
| CORE-V1-E8-15 · Total Cost from the latest roadmap: so far and projected | 3 | 35.44M | $3.41 | $5.49 | $8.90 | 37% |
| CORE-V1-E8-16 · Token Costs by Product and Engineering, so far and projected | 4 | 17.61M | $4.34 | $2.26 | $6.60 | 62% |
| CORE-V1-E8-18 · Stories in two phases: product, then engineering (story and decisions) | 10 | 15.57M | $4.16 | $0.12 | $4.28 (part pending) | 76% |
| 01SCALE-V1-E0-56 · Expensive mistake: named by phase, not by product | 4 | 26.03M | $1.85 | $2.54 | $4.39 (part pending) | 34% |
| CORE-V1-E0-57 · One product folder per service and core component | 3 | 22.85M | $9.02 | $0.00 | $9.02 | 100% |
| **Total** | **201** | **942.32M** | **$256.42** | **$151.67** | **$408.09** (part pending) | **64%** |

## Scaffolding (not tied to a story)

| Area | Requests | Tokens | Cost |
|---|---|---|---|
| Access and tooling | 7 | 7.86M | $1.90 |
| Planning documents | 2 | 1.35M | $0.72 |
| Questions and explanations | 28 | 19.57M | $21.66 |
| Product discovery | 17 | 7.28M | $15.87 |
| Process | 64 | 192.66M | $60.54 |
| Tool overhead (background calls) | 0 | 0.00M | $3.76 |
| **Total** | **118** | **228.71M** | **$104.45** |

## By epic: Product and Engineering

Each ledger row counts toward Product, Engineering or both (`docs/process/token-classes.json`; rules in `docs/platform/core/shared/v1/DECISIONS.md`). Projected: the remaining stories of the latest roadmap, by owner; the roadmap gives one figure per story, so projected tokens, build and rework show —.

| Epic | Product tokens | Product build | Product rework | Product actual | Product projected | Engineering tokens | Engineering build | Engineering rework | Engineering actual | Engineering projected | Actual | Projected | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CORE-V1-E0 · Foundation | 123.3M | $36.66 | $26.32 | $62.98 | $16.56 | 161.3M | $67.34 | $19.63 | $86.97 | $79.47 | $149.95 | $96.03 | $245.98 |
| CORE-V1-E8 · Total projected cost: a human team versus Claude Code | 178.6M | $48.21 | $18.65 | $66.85 | $76.16 | — | — | — | — | — | $66.85 | $76.16 | $143.01 |
| GATEWAY-V1-E0 · Foundation | — | — | — | — | — | — | — | — | — | $26.49 | — | $26.49 | $26.49 |
| GATEWAY-V1-E1 · Route protection | — | — | — | — | — | — | — | — | — | $9.93 | — | $9.93 | $9.93 |
| SERVICEKIT-V1-E0 · Foundation | 1.0M | $0.71 | $0.00 | $0.71 | — | 0.3M | $0.24 | $0.00 | $0.24 | $105.95 | $0.95 | $105.95 | $106.90 |
| IDENTITY-V1-E1 · Accounts with AWS Cognito | 17.0M | $8.75 | $19.15 | $27.90 | — | 25.5M | $8.38 | $6.38 | $14.76 | $135.75 | $42.66 | $135.75 | $178.41 |
| UPLOAD-V1-E2 · Document upload to S3 | 25.1M | $3.75 | $1.67 | $5.43 | — | 8.4M | $1.25 | $0.56 | $1.81 | $72.84 | $7.24 | $72.84 | $80.08 |
| EXTRACTION-V1-E0 · Eval harness (Extraction) | — | — | — | — | — | — | — | — | — | $26.49 | — | $26.49 | $26.49 |
| EXTRACTION-V1-E3 · Extraction with Claude | 48.7M | $11.66 | $0.00 | $11.66 | — | 14.8M | $3.61 | $0.00 | $3.61 | $235.09 | $15.27 | $235.09 | $250.36 |
| REVIEW-V1-E4 · Human review of low-confidence fields | 15.6M | $1.30 | $1.89 | $3.19 | — | 5.2M | $0.43 | $0.63 | $1.06 | $82.77 | $4.25 | $82.77 | $87.02 |
| PAYMENT-V1-E6 · Payment | 7.3M | $1.13 | $6.01 | $7.14 | — | 2.4M | $0.38 | $2.00 | $2.38 | $82.77 | $9.52 | $82.77 | $92.29 |
| DELIVERY-V1-E7 · Success, download and email | 11.0M | $0.65 | $1.46 | $2.11 | — | 3.7M | $0.22 | $0.49 | $0.70 | $26.49 | $2.81 | $26.49 | $29.30 |
| DOCFLOW-V1-E0 · DocFlow app shell | — | — | — | — | — | — | — | — | — | $26.49 | — | $26.49 | $26.49 |
| DOCFLOW-V1-E2 · Documents list | — | — | — | — | — | — | — | — | — | $9.93 | — | $9.93 | $9.93 |
| DOCFLOW-V1-E5 · JSON review, metadata and CSV | 2.0M | $0.71 | $0.00 | $0.71 | — | 0.7M | $0.24 | $0.00 | $0.24 | $66.21 | $0.95 | $66.21 | $67.16 |
| DOCFLOW-V1-E7 · Success page and secure downloads | — | — | — | — | — | — | — | — | — | $36.42 | — | $36.42 | $36.42 |
| DOCFLOW-V1-E9 · Go-live and operations | — | — | — | — | $28.69 | — | — | — | — | $168.87 | — | $197.56 | $197.56 |
| DOCFLOW-V1-E10 · CRO function enablement: sales | — | — | — | — | $47.46 | — | — | — | — | — | — | $47.46 | $47.46 |
| DOCFLOW-V1-E11 · CMO function enablement: marketing | — | — | — | — | $35.32 | — | — | — | — | — | — | $35.32 | $35.32 |
| DOCFLOW-V1-E12 · COO function enablement: operations and support | — | — | — | — | $39.73 | — | — | — | — | — | — | $39.73 | $39.73 |
| DOCFLOW-V1-E13 · CFO function enablement: finance | — | — | — | — | $41.94 | — | — | — | — | — | — | $41.94 | $41.94 |
| DOCFLOW-V1-E14 · Chief Customer Officer function enablement: customer success | — | — | — | — | $41.94 | — | — | — | — | — | — | $41.94 | $41.94 |
| DOCFLOW-V1-E15 · Chief Security Officer function: security requirements | — | — | — | — | $29.80 | — | — | — | — | — | — | $29.80 | $29.80 |
| DOCFLOW-V1-E16 · General Counsel function enablement: legal | — | — | — | — | $8.83 | — | — | — | — | — | — | $8.83 | $8.83 |
| 01SCALE-V1-E0 · 01scale.com: the site, product pages and How It's Built | 89.6M | $15.66 | $10.12 | $25.78 | $41.94 | 159.9M | $30.12 | $35.80 | $65.92 | $122.51 | $91.70 | $164.45 | $256.15 |
| 01SCALE-V1-E8 · Total Cost pages on How It's Built | 19.1M | $3.68 | $0.00 | $3.68 | — | — | — | — | — | — | $3.68 | — | $3.68 |
| AutoRep V1 | 7.6M | $1.60 | $0.92 | $2.52 | — | 8.6M | $1.75 | $0.00 | $1.75 | — | $4.27 | — | $4.27 |
| V2 stories | 5.6M | $7.99 | $0.00 | $7.99 | — | — | — | — | — | — | $7.99 | — | $7.99 |
| Pre-requisites | 131.7M | — | — | $64.95 | — | 97.0M | — | — | $39.50 | — | $104.45 | — | $104.45 |
| **Total** | 683.2M | $142.44 | $86.18 | $293.60 | $408.37 | 487.8M | $113.96 | $65.50 | $218.94 | $1,314.47 | $512.54 | $1,722.84 | $2,235.38 |

## Totals

- Build $256.42, rework $151.67, scaffolding $104.45.
- Token yield across stories (build ÷ build + rework): 64%.
- 20 pending request(s) were never priced by the tool; estimated at about $15.86 from their measured tokens at list prices (an upper bound), not included in the totals above.
- Share of all tokens that went into kept story work: 52%.

## Definitions

- **Build**: work that produced something kept.
- **Rework**: work that changed or fixed something already delivered for the same story, because a requirement changed or a mistake was found.
- **Scaffolding**: work tied to no story: questions, discovery, tooling, process.
- **Token yield**: a story's build tokens divided by its build plus rework tokens.
- **Tokens** include context re-read from the cache, which is most of the volume but the cheapest part.
- **Tool overhead** is what Claude Code charged beyond the responses recorded for requests, such as its own background checks. It is counted under scaffolding.
- **Pending** means Claude Code had not yet priced those responses when the table was updated. Nothing is estimated.

## How it is measured

`scripts/costs/extract_session.py` reads a session transcript. Claude Code records its own running cost there; the script recovers the exact per-token rates it used and prices each response from its recorded tokens. A long request can be cut at split times (for example the commit that finished a story) so each story gets its own cost. The story, kind and summary of each request are assigned by hand in the ledger.
