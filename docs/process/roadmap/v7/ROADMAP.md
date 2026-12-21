# Roadmap v7: every story in two phases, product then engineering, and the work done so far

Started on 29 Nov 2026 from roadmap v6 (`docs/process/roadmap/v6/`, frozen 28 Nov 2026), for story `CORE-V1-E8-18` (#259). Same team, sprint rules, rollover rates, rates and Claude Code factor as v6, plus the changes below. v7 has its own model (`model.json`), script (`scripts/site/roadmap_v7.py`, `npm run roadmap:v7`), data and view, and is the first version on the final story IDs (`CORE-V1-E0-55`).

## What this version adds

Nikhil's decisions for `CORE-V1-E8-18` (27 to 29 Nov 2026, `docs/platform/core/shared/v1/DECISIONS.md`):

- **Two sizes per story.** Every story has a product size (up to ready to develop: requirements, UX and the technical design, including the API spec, data model, schema, architecture and sequence diagrams) and an engineering size (build, tests and release), either of which can be none. Each size is that phase's full effort, joint time included, so v6's add-ons (10% product work on an engineering story, 25% joint time on a design story) and its Joint work list are retired.
- **The product phase comes first.** A story's product work is done by a product manager and is ready two sprints (ten working days) before an engineer starts its engineering work. A product-only story is product manager work; an engineering-only story is engineer work. The Team table no longer lists stories by owner.
- **The work done so far is shown.** Every done story (a closed issue, a backfilled story or one built without an issue) sits in the week its work was done, from the week of 9 Nov 2026; the plan for the rest starts on Monday 30 Nov 2026.
- **New stories planned.** MCP fundamentals (`CORE-V1-E0-60`) in the foundation, and each service's MCP design before its first endpoint; API keys (`IDENTITY-V1-E1-10`) before agent access; the pre-requisites epic (`CORE-V1-E8-17`), the SVC and AutoRep go-live epics (`SVC-V1-E9-01`) and this story with the product management work. The MCP section (`01SCALE-V1-E0-16`) leaves wave 0: it waits for the MCP designs.
- **Hypercare follows go-live.** Hypercare (`DOCFLOW-V1-E9-12`) also needs wave 8, the business readiness that go-live needs: in v6 it only followed the go-live stories, which the plan hid because business readiness happened to finish first.
- **Tokens per story, from done stories, at API prices** (`CORE-V1-E8-18` PR 3b, Nikhil, 30 Nov 2026). Each remaining story's tokens in each phase are the average of the done stories with the same size in that phase (L, with no done story yet, scaled from M by days), priced at the published Claude API price list (`docs/process/api-prices.json`), plus 25% for questions and process (kept until `CORE-V1-E8-17`).

## Gaps found

- **The agents that build the platform are planned last** (Nikhil, 21 Dec 2026). The agent stories added after v7 started (`CORE-V1-E17`, `CORE-V1-E18`, `CORE-V1-E20` to `CORE-V1-E22`, `01SCALE-V1-E19`) sit under Later, but the platform is built with them, so they belong at the start. v8 plans them upfront.

## How it was worked out

- **Size:** two sizes per story from the V1 epics files (`- **Sizes:** product M · engineering S`), on the human scale: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15 person-days, or none. A row's days are the sum of both sizes of its stories; `npm run roadmap:v7` checks every day count typed in this file against them.
- **Scope:** every V1 story of Platform Core, the platform services, DocFlow and the 01scale site. AutoRep V1 is outside the plan, as in v6; its built stories are in Done so far.
- **Done so far:** done stories are not in the waves. A closed issue counts in the week it closed; a backfilled story (`CORE-V1-E8-18`) in the week its work was recorded in the token ledger (a design document: its epic's design rows; `CORE-V1-E0-58` and `-59`: the DESIGN-ALL and ARCH-REVIEW rows; a 00 story: when its epic was first written, the earlier of its epic issue and the epic's first done story).
- **Dependency:** each story's **Needs** are listed under Story dependencies below; a need that is already done is met. The first story of each business step needs all of wave 0; each service's first endpoint needs its MCP design.
- **Team plan:** every story is up to two tasks: its product work (a product manager, in sprints, with the product rollover rule), then its engineering work (engineers, a crew of up to three for a story longer than a sprint). The engineering work waits ten working days after the product work, so it is ready two sprints ahead (v6's rule, now for every story).
- **Estimates:** product and engineering days without Claude Code are the two sizes; with Claude Code both are scaled by 0.4 (v6's factor).
- **Spare time goes to spikes (Nikhil, PR #189):** when an engineer has nothing ready, they take a spike on an external service.
- **Reports:** `docs/process/roadmap/v7/estimates.csv` has one row per planned story: its two sizes, its four estimates and its planned months, without and with Claude Code.
- **Value:** how much a story moves the site's purpose: letting a hiring manager click through a working DocFlow journey built on real platform services.

## Team

| Role | People | Does |
|---|---|---|
| Product manager | 2 | The product phase of every story: requirements, UX and the technical design, up to ready to develop |
| Engineer | 3 | The engineering phase of every story: build, tests and release |

## Main path: DocFlow live and supported, with the business ready (waves 0 to 10, 667 person-days)

Days are both phases of the stories still to do. Inside a wave the order follows the arrows; Story dependencies decide what can start.

| Wave | Stories, in order | Days | Value | Why here |
|---|---|---|---|---|
| 0 Product documentation | 01SCALE-V1-E0-15 PRD Reference section on every module page (P S · E XS) → 01SCALE-V1-E0-14 Market Outlook section on every module page (P M · E S) → 01SCALE-V1-E0-28 Monetization section on every module page (P M · E XS) → 01SCALE-V1-E0-29 GTM section on every module page (P M · E XS) → 01SCALE-V1-E0-30 Support section on every module page (P S · E XS) → 01SCALE-V1-E0-20 Architecture & System Design section for every service and app (P M · E S) → 01SCALE-V1-E0-51 DocFlow high-level design diagram (P S · E XS) → 01SCALE-V1-E0-24 "Built on" panel on every service and app page (P XS · E S) | 56 | High | Nikhil's rule (PR #189): the documentation, from requirements to architecture, is done before the business steps are built. The product manager writes the product sections in the order the product page reads; engineers write the architecture and interfaces between foundation stories. |
| 1 Foundation | CORE-V1-E0-60 MCP fundamentals (P M · E M) → SERVICEKIT-V1-E0-01 Database and migrations (P XS · E S) → SERVICEKIT-V1-E0-03 CI (P none · E S) → SERVICEKIT-V1-E0-07 Service template (P S · E L) → SERVICEKIT-V1-E0-05 API contract in every service (P XS · E M) → SERVICEKIT-V1-E0-02 Audit log (P XS · E S) → GATEWAY-V1-E0-08 Gateway (P S · E M) | 65 | High | Every service is built from SERVICEKIT-V1-E0-07 and reached through GATEWAY-V1-E0-08. Nothing in the later waves can ship before them. v7: MCP fundamentals (CORE-V1-E0-60) first: every service designs its tools on its rules. |
| 2 Identity and app shell | IDENTITY-V1-E1-01 Cognito user pool setup (P none · E S) → IDENTITY-V1-E1-17 Design: Identity MCP tools (P S · E S) → IDENTITY-V1-E1-02 Sign up with email verification (P XS · E M) → IDENTITY-V1-E1-03 Sign in and sign out (P XS · E M) → GATEWAY-V1-E1-06 Route protection (P XS · E S) → IDENTITY-V1-E1-04 Forgot and reset password (P XS · E S) → IDENTITY-V1-E1-05 Account page (P XS · E M) → IDENTITY-V1-E1-10 API keys for agents (P XS · E S) → CORE-V1-E0-06 Agent access: API keys and MCP (P S · E M) → DOCFLOW-V1-E0-09 DocFlow app shell (P XS · E M) | 68 | High | Every later call needs an access token. API keys are stored in Identity, so CORE-V1-E0-06 follows sign-in. The DocFlow shell needs the gateway and tokens. v7: Identity's MCP design before its first endpoint, and API keys (IDENTITY-V1-E1-10, split from CORE-V1-E0-06) before agent access. |
| 3 Upload | UPLOAD-V1-E2-01 S3 bucket and IAM (P none · E S) → UPLOAD-V1-E2-12 Design: Upload MCP tools (P S · E S) → UPLOAD-V1-E2-02 Presigned upload URL (P XS · E M) → UPLOAD-V1-E2-03 Upload confirmation and checks (P XS · E S) → UPLOAD-V1-E2-04 Upload page UI (P XS · E M) → DOCFLOW-V1-E2-05 Documents list (P XS · E S) | 35 | High | The first business step: it waits for the documentation (wave 0) and the gateway. Small and low risk. v7: the service's MCP design comes before its first endpoint. |
| 4 Extraction | EXTRACTION-V1-E0-04 Eval harness skeleton (P XS · E M) → CORE-V1-E0-26 Security baseline, secrets and a safe live demo (P S · E M) → EXTRACTION-V1-E3-17 Design: Extraction MCP tools (P S · E S) → EXTRACTION-V1-E3-01 Extraction job lifecycle (P XS · E M) → EXTRACTION-V1-E3-02 Claude extraction call (P XS · E L) → EXTRACTION-V1-E3-03 Rule checks and final confidence (P XS · E M) → EXTRACTION-V1-E3-18 Recognise documents that are not invoices (P S · E S) → EXTRACTION-V1-E3-19 Field-level and straight-through evals (P S · E S) → EXTRACTION-V1-E0-61 Error analysis, per-case regression and a private flywheel (P S · E M) → EXTRACTION-V1-E3-08 Hold a job's fields for the app that started it (P XS · E S) → EXTRACTION-V1-E3-04 Extraction page (P XS · E M) → EXTRACTION-V1-E3-05 Cost and latency logging (P XS · E S) | 100 | High | The most valuable and riskiest step. LLM features ship with evals (CLAUDE.md), so EXTRACTION-V1-E0-04 comes before the Claude call. CORE-V1-E0-26 caps spend before a public demo can call Claude. STATUS.md: EXTRACTION-V1-E3-08 before DocFlow's extraction step goes live. v7: the service's MCP design comes before its first endpoint. EXTRACTION-V1-E3-18 and EXTRACTION-V1-E3-19 (added 1 Dec 2026 from the Metrics section, 01SCALE-V1-E0-27) come after the final confidence they measure; their evals gate the release (Nikhil, 1 Dec 2026). EXTRACTION-V1-E0-61 (added 5 Dec 2026) extends E3-19's report with failure types and per-case regression, and needs the dataset it grows before the release gate is trusted. |
| 5 Review | REVIEW-V1-E4-13 Design: Human Review MCP tools (P S · E S) → REVIEW-V1-E4-01 Review queue (P XS · E M) → REVIEW-V1-E4-02 Accept, edit or mark not present (P XS · E M) → REVIEW-V1-E4-03 Complete review (P XS · E S) → REVIEW-V1-E4-06 Hold a review task's fields for the app that started it (P XS · E S) → REVIEW-V1-E4-04 Corrections feed the eval set (P XS · E S) | 36 | High | REVIEW-V1-E4-04 needs the eval harness (EXTRACTION-V1-E0-04). v7: the service's MCP design comes before its first endpoint. |
| 6 Outputs and payment | DOCFLOW-V1-E5-12 Design: DocFlow MCP tools (P S · E S) → DOCFLOW-V1-E5-01 Final JSON with metadata (P XS · E M) → DOCFLOW-V1-E5-03 Locked preview (P XS · E S) → DOCFLOW-V1-E5-05 DocFlow holds results until payment (P XS · E S) → DOCFLOW-V1-E5-02 CSV export (P XS · E S) → DOCFLOW-V1-E5-04 Build outputs on demand (P XS · E S) → DOCFLOW-V1-E5-13 Status history for the funnel and the north star (P XS · E S) → PAYMENT-V1-E6-12 Design: Payment MCP tools (P S · E S) → PAYMENT-V1-E6-01 Checkout session (P XS · E M) → PAYMENT-V1-E6-02 Webhook (P XS · E M) → PAYMENT-V1-E6-03 Payment page and states (P XS · E S) | 63 | High | E5 and E6 can run side by side. DOCFLOW-V1-E5-05 needs the holds from EXTRACTION-V1-E3-08 and REVIEW-V1-E4-06. v7: the service's MCP design comes before its first endpoint. DOCFLOW-V1-E5-13 (added 1 Dec 2026) records status changes from the start, so the funnel and the north star count from the first document. |
| 7 Delivery | DOCFLOW-V1-E7-01 Success page (P XS · E M) → DOCFLOW-V1-E7-02 Secure downloads (P XS · E S) → DELIVERY-V1-E7-10 Design: Delivery MCP tools (P S · E S) → DELIVERY-V1-E7-03 Email delivery (P XS · E M) | 28 | High | **After this wave the MVP1 journey works end to end.** v7: the service's MCP design comes before its first endpoint. |
| 8 Business readiness | DOCFLOW-V1-E11-01 GTM strategy with sales (P S · E none) → DOCFLOW-V1-E11-02 Positioning document (P S · E none) → DOCFLOW-V1-E11-03 Joint marketing AI agent with partners (P S · E S) → DOCFLOW-V1-E11-04 Launch communications (P S · E none) → DOCFLOW-V1-E10-03 SKU setup (P S · E none) → DOCFLOW-V1-E10-05 Packaging of multiple products: bundles (P S · E none) → DOCFLOW-V1-E10-04 CPQ setup (P S · E none) → DOCFLOW-V1-E10-01 Sales demo (P S · E XS) → DOCFLOW-V1-E10-02 Sales training (P S · E none) → DOCFLOW-V1-E10-06 Partner programme terms (P S · E none) → DOCFLOW-V1-E12-02 Issue categorization (P S · E none) → DOCFLOW-V1-E12-03 Issue escalation paths (P S · E none) → DOCFLOW-V1-E12-04 Issue resolution timelines (P S · E none) → DOCFLOW-V1-E12-01 Support SOP (P S · E none) → DOCFLOW-V1-E12-06 Release management: test, pilot, phase 1 and GA (P S · E none) → DOCFLOW-V1-E12-05 Support staff training (P S · E none) → DOCFLOW-V1-E12-07 Product analytics (P S · E S) → 01SCALE-V1-E0-57 Live values on the Metrics sections (P S · E M) → DOCFLOW-V1-E13-01 P&L ownership and explanation (P S · E none) → DOCFLOW-V1-E13-03 Unit economics (P S · E none) → DOCFLOW-V1-E13-02 Profitability tracking (P S · E none) → DOCFLOW-V1-E13-04 Margin: current versus future (P S · E none) → DOCFLOW-V1-E13-05 Margin improvement strategies (P S · E none) → DOCFLOW-V1-E13-06 Pricing page and billing operations (P S · E S) → DOCFLOW-V1-E16-01 Customer contracts: terms of service, data processing agreement and order form (P S · E none) → DOCFLOW-V1-E14-01 Configuration team training (P S · E none) → DOCFLOW-V1-E14-02 Customer success team training (P S · E none) → DOCFLOW-V1-E14-03 Customer success documentation: internal and shareable (P S · E none) → DOCFLOW-V1-E14-04 Upsell opportunity training (P S · E none) → DOCFLOW-V1-E14-05 Customer onboarding and in-product help (P S · E S) → DOCFLOW-V1-E14-06 Voice of the customer (P S · E none) → DOCFLOW-V1-E15-01 Security testing strategy (P S · E XS) → DOCFLOW-V1-E15-02 Vulnerability identification and management (P S · E S) → DOCFLOW-V1-E15-03 Compliance review (P S · E none) → DOCFLOW-V1-E15-04 Responsible AI policy and AI disclosures (P S · E XS) | 131 | High | Nikhil (26 Nov 2026): sales, marketing, operations, finance, customer success and security are ready before go-live, and this work fills the product manager's time. Most of it needs the documentation and pricing first; the demo and the trainings need the journey working on staging. |
| 9 Go-live | DOCFLOW-V1-E9-01 Go-live strategy and go/no-go checklist (P M · E none) → DOCFLOW-V1-E9-02 Production environments, domains and secrets (P none · E M) → DOCFLOW-V1-E9-03 Staging, release pipeline and rollback (P none · E M) → DOCFLOW-V1-E9-04 Backups and a restore drill (P none · E S) → DOCFLOW-V1-E9-05 Launch security and privacy review (P XS · E M) → DOCFLOW-V1-E9-06 Privacy policy, terms and cookie notice (P S · E XS) → DOCFLOW-V1-E9-07 Load, spend-cap and failure testing (P XS · E M) → DOCFLOW-V1-E9-08 User acceptance testing with beta users (P S · E XS) → DOCFLOW-V1-E9-09 Release documentation (P S · E none) → DOCFLOW-V1-E9-10 Support documentation: playbook and runbooks (P S · E XS) → DOCFLOW-V1-E9-11 Post-production testing (P XS · E M) | 69 | High | Nikhil (26 Nov 2026): the plan runs to live in production. Environments and the release pipeline can start once the gateway exists; testing, the security review and user acceptance need the whole journey. Post-production tests are in place before go-live, so the first release is checked like every later one. |
| 10 Live and supported | DOCFLOW-V1-E9-12 Hypercare and incident response (P XS · E M) → DOCFLOW-V1-E9-13 Handling support issues (P S · E XS) → DOCFLOW-V1-E9-14 Post-launch review (P S · E none) | 16 | High | After go-live: two weeks of hypercare, support issues handled by the playbook, then a review with data that feeds the next roadmap version. |

## Side tracks

| Track | Stories | Days | Value | When |
|---|---|---|---|---|
| Harden and show | CORE-V1-E0-25 Monitoring (P S · E M) → 01SCALE-V1-E0-18 A working journey on every module page ("Try it") (P S · E L) → 01SCALE-V1-E0-16 MCP section on every module page (P XS · E S) → 01SCALE-V1-E0-60 The tour page, a link to share the intro video (P S · E XS) | 37 | Medium | Monitoring once the gateway is up; it feeds live health into the Metrics section. 01SCALE-V1-E0-18 closes when every module has Try it. v7: the MCP section (01SCALE-V1-E0-16) moved here from wave 0: it shows the MCP designs, so it waits for them. |
| Spikes | EXTRACTION-V1-E3-10 Spike: LLM extraction options (AWS, Claude, Microsoft) (P S · E S) → PAYMENT-V1-E6-05 Spike: Stripe Billing APIs (P XS · E S) | 10 | Medium | Nikhil (PR #189): engineers who would otherwise wait for the gateway in month 2 take spikes on the external services. Nothing waits on them, so the plan gives them to whoever is free; the LLM spike reports before the Claude extraction call (EXTRACTION-V1-E3-02) is built. |
| Product management and cost tooling | CORE-V1-E8-02 The cost model's assumptions (P S · E XS) → CORE-V1-E8-03 Effort for every story (P M · E S) → CORE-V1-E8-04 A dependency-aware timeline (P S · E M) → CORE-V1-E8-05 The human team's cost, per story and in total (P S · E S) → CORE-V1-E8-06 The cost of building it with Claude Code and one product manager (P S · E S) → CORE-V1-E8-07 The difference (P XS · E XS) → CORE-V1-E8-08 Token estimate for every V1 story, and a story for every document (P L · E S) → CORE-V1-E8-17 Pre-requisite work as an epic with stories and a projection (P S · E S) → SVC-V1-E9-01 Go-live and business-readiness epics for SVC and AutoRep (P M · E none) → CORE-V1-E8-18 Stories in two phases: product, then engineering (P M · E M) | 88 | Medium | Nikhil on PR #253 (27 Nov 2026): this is foundation product management and roadmap work with scripts, so it is planned and priced in the total cost. A product manager owns it, with joint time with an engineer for the scripts. v7: the pre-requisites epic (CORE-V1-E8-17) and the SVC and AutoRep go-live epics (SVC-V1-E9-01) added; the stories built since v6 are in Done so far. |

## Later (91 person-days)

| Group | Stories | Days | Value | Why later |
|---|---|---|---|---|
| Product extras | EXTRACTION-V1-E3-09 A free daily quota for jobs a person starts (P XS · E S) → PAYMENT-V1-E6-04 Refunds (P XS · E S) → IDENTITY-V1-E1-07 Branded sign-in page and address (P XS · E S) → IDENTITY-V1-E1-08 Sign in with Google (P XS · E M) → EXTRACTION-V1-E3-06 Ask questions about my documents (RAG) (P S · E L) | 39 | Medium | Not on the path to the journey; planned when an engineer has nothing more urgent. EXTRACTION-V1-E3-09 builds the free tier that Monetization (01SCALE-V1-E0-28) designs. RAG needs extraction first. |
| Build agents | CORE-V1-E17-00 PRD and epic (P S · E none) → CORE-V1-E17-01 Agent charter, permissions and guardrails (P M · E S) → CORE-V1-E18-00 PRD and epic (P XS · E none) → CORE-V1-E18-01 Design: the architecture reviewer (P XS · E none) → CORE-V1-E18-02 Architecture reviewer agent (P S · E S) → CORE-V1-E20-00 PRD and epic (P XS · E none) → CORE-V1-E20-02 Backlog review agents: epic and story reviewers (P S · E XS) → CORE-V1-E21-00 PRD and epic (P XS · E none) → CORE-V1-E21-02 UX reviewer agent (P S · E S) → CORE-V1-E22-00 PRD and epic (P XS · E none) → CORE-V1-E22-01 Design: the builder's agent, the Claude Code session that builds 01scale (P XS · E none) → 01SCALE-V1-E19-00 PRD and epic (P XS · E none) → 01SCALE-V1-E19-01 What an agent is, and how mature: the framework (P S · E none) → 01SCALE-V1-E19-11 The nightly job search agent (P XS · E none) → 01SCALE-V1-E19-12 The Agents tab: the article, the framework and every agent on the site (P S · E M) | 52 | Medium | Nikhil (21 Dec 2026): the agents that help build 01scale and the Agents tab are added to the plan after DocFlow's path, as later work. |

## Early platform work

Stories planned with the foundation, not at the end (Nikhil, 27 Nov 2026, decision A):

- DOCFLOW-V1-E9-02 Production environments, DOCFLOW-V1-E9-03 Staging, release pipeline and rollback, DOCFLOW-V1-E9-04 Backups and a restore drill

## Story dependencies


`Wave 0` means every story in wave 0. `—` means it can start on day 1.

| Story | Needs |
|---|---|
| 01SCALE-V1-E0-15 | — |
| 01SCALE-V1-E0-14 | 01SCALE-V1-E0-15 |
| 01SCALE-V1-E0-28 | 01SCALE-V1-E0-14 |
| 01SCALE-V1-E0-29 | 01SCALE-V1-E0-14 |
| 01SCALE-V1-E0-30 | — |
| 01SCALE-V1-E0-20 | — |
| 01SCALE-V1-E0-51 | 01SCALE-V1-E0-20 |
| 01SCALE-V1-E0-24 | 01SCALE-V1-E0-20 |
| 01SCALE-V1-E0-16 | 01SCALE-V1-E0-20, IDENTITY-V1-E1-17, UPLOAD-V1-E2-12, EXTRACTION-V1-E3-17, REVIEW-V1-E4-13, PAYMENT-V1-E6-12, DELIVERY-V1-E7-10, DOCFLOW-V1-E5-12 |
| SERVICEKIT-V1-E0-01 | — |
| SERVICEKIT-V1-E0-03 | — |
| SERVICEKIT-V1-E0-07 | SERVICEKIT-V1-E0-01, SERVICEKIT-V1-E0-03 |
| SERVICEKIT-V1-E0-05 | SERVICEKIT-V1-E0-07 |
| SERVICEKIT-V1-E0-02 | SERVICEKIT-V1-E0-07 |
| GATEWAY-V1-E0-08 | SERVICEKIT-V1-E0-05 |
| IDENTITY-V1-E1-01 | — |
| IDENTITY-V1-E1-02 | IDENTITY-V1-E1-01, SERVICEKIT-V1-E0-07, IDENTITY-V1-E1-17 |
| IDENTITY-V1-E1-03 | IDENTITY-V1-E1-02, GATEWAY-V1-E0-08 |
| GATEWAY-V1-E1-06 | IDENTITY-V1-E1-03 |
| IDENTITY-V1-E1-04 | IDENTITY-V1-E1-03 |
| IDENTITY-V1-E1-05 | IDENTITY-V1-E1-03 |
| CORE-V1-E0-06 | IDENTITY-V1-E1-03, CORE-V1-E0-60, IDENTITY-V1-E1-10 |
| DOCFLOW-V1-E0-09 | IDENTITY-V1-E1-03 |
| UPLOAD-V1-E2-01 | Wave 0, SERVICEKIT-V1-E0-07 |
| UPLOAD-V1-E2-02 | UPLOAD-V1-E2-01, GATEWAY-V1-E0-08, UPLOAD-V1-E2-12 |
| UPLOAD-V1-E2-03 | UPLOAD-V1-E2-02 |
| UPLOAD-V1-E2-04 | UPLOAD-V1-E2-03, GATEWAY-V1-E1-06 |
| DOCFLOW-V1-E2-05 | UPLOAD-V1-E2-04, DOCFLOW-V1-E0-09 |
| EXTRACTION-V1-E0-04 | SERVICEKIT-V1-E0-03 |
| CORE-V1-E0-26 | GATEWAY-V1-E0-08 |
| EXTRACTION-V1-E3-01 | Wave 0, UPLOAD-V1-E2-02, EXTRACTION-V1-E3-17 |
| EXTRACTION-V1-E3-02 | EXTRACTION-V1-E3-01, EXTRACTION-V1-E0-04, CORE-V1-E0-26 |
| EXTRACTION-V1-E3-03 | EXTRACTION-V1-E3-02 |
| EXTRACTION-V1-E3-08 | EXTRACTION-V1-E3-01 |
| EXTRACTION-V1-E3-04 | EXTRACTION-V1-E3-03 |
| EXTRACTION-V1-E3-05 | EXTRACTION-V1-E3-02 |
| EXTRACTION-V1-E3-18 | EXTRACTION-V1-E3-03 |
| EXTRACTION-V1-E3-19 | EXTRACTION-V1-E3-03, EXTRACTION-V1-E0-04 |
| EXTRACTION-V1-E0-61 | EXTRACTION-V1-E3-19 |
| REVIEW-V1-E4-01 | EXTRACTION-V1-E3-03, REVIEW-V1-E4-13 |
| REVIEW-V1-E4-02 | REVIEW-V1-E4-01 |
| REVIEW-V1-E4-03 | REVIEW-V1-E4-02 |
| REVIEW-V1-E4-06 | REVIEW-V1-E4-01, EXTRACTION-V1-E3-08 |
| REVIEW-V1-E4-04 | REVIEW-V1-E4-03, EXTRACTION-V1-E0-04 |
| DOCFLOW-V1-E5-01 | EXTRACTION-V1-E3-03, REVIEW-V1-E4-03, DOCFLOW-V1-E5-12 |
| DOCFLOW-V1-E5-03 | DOCFLOW-V1-E5-01 |
| DOCFLOW-V1-E5-05 | DOCFLOW-V1-E5-03, EXTRACTION-V1-E3-08, REVIEW-V1-E4-06 |
| DOCFLOW-V1-E5-02 | DOCFLOW-V1-E5-01 |
| DOCFLOW-V1-E5-04 | DOCFLOW-V1-E5-02 |
| DOCFLOW-V1-E5-13 | DOCFLOW-V1-E5-05 |
| PAYMENT-V1-E6-01 | Wave 0, GATEWAY-V1-E0-08, IDENTITY-V1-E1-03, PAYMENT-V1-E6-12 |
| PAYMENT-V1-E6-02 | PAYMENT-V1-E6-01 |
| PAYMENT-V1-E6-03 | PAYMENT-V1-E6-02 |
| DOCFLOW-V1-E7-01 | PAYMENT-V1-E6-03, DOCFLOW-V1-E5-04, DOCFLOW-V1-E5-05 |
| DOCFLOW-V1-E7-02 | DOCFLOW-V1-E7-01 |
| DELIVERY-V1-E7-03 | DOCFLOW-V1-E7-01, DELIVERY-V1-E7-10 |
| EXTRACTION-V1-E3-10 | — |
| PAYMENT-V1-E6-05 | — |
| CORE-V1-E0-25 | GATEWAY-V1-E0-08 |
| 01SCALE-V1-E0-18 | DELIVERY-V1-E7-03 |
| 01SCALE-V1-E0-60 | — |
| DOCFLOW-V1-E10-03 | 01SCALE-V1-E0-28 |
| DOCFLOW-V1-E10-05 | DOCFLOW-V1-E10-03 |
| DOCFLOW-V1-E10-04 | DOCFLOW-V1-E10-03, DOCFLOW-V1-E10-05, PAYMENT-V1-E6-05 |
| DOCFLOW-V1-E10-01 | DOCFLOW-V1-E11-02, DOCFLOW-V1-E9-03, UPLOAD-V1-E2-04 |
| DOCFLOW-V1-E10-02 | DOCFLOW-V1-E10-01 |
| DOCFLOW-V1-E11-01 | 01SCALE-V1-E0-29 |
| DOCFLOW-V1-E11-02 | 01SCALE-V1-E0-14, DOCFLOW-V1-E11-01 |
| DOCFLOW-V1-E11-03 | DOCFLOW-V1-E11-02 |
| DOCFLOW-V1-E12-02 | DOCFLOW-V1-E9-10 |
| DOCFLOW-V1-E12-03 | DOCFLOW-V1-E12-02 |
| DOCFLOW-V1-E12-04 | DOCFLOW-V1-E12-02 |
| DOCFLOW-V1-E12-01 | DOCFLOW-V1-E12-02, DOCFLOW-V1-E12-03, DOCFLOW-V1-E12-04 |
| DOCFLOW-V1-E12-06 | DOCFLOW-V1-E9-03 |
| DOCFLOW-V1-E12-05 | DOCFLOW-V1-E12-01, DOCFLOW-V1-E12-06, DOCFLOW-V1-E9-03, UPLOAD-V1-E2-04 |
| DOCFLOW-V1-E13-01 | 01SCALE-V1-E0-28, DOCFLOW-V1-E10-03 |
| DOCFLOW-V1-E13-03 | 01SCALE-V1-E0-28 |
| DOCFLOW-V1-E13-02 | DOCFLOW-V1-E13-01 |
| DOCFLOW-V1-E13-04 | DOCFLOW-V1-E13-03 |
| DOCFLOW-V1-E13-05 | DOCFLOW-V1-E13-04 |
| DOCFLOW-V1-E14-01 | DOCFLOW-V1-E9-03, UPLOAD-V1-E2-04 |
| DOCFLOW-V1-E14-02 | DOCFLOW-V1-E10-02, DOCFLOW-V1-E12-01 |
| DOCFLOW-V1-E14-03 | DOCFLOW-V1-E14-02 |
| DOCFLOW-V1-E14-04 | DOCFLOW-V1-E14-02, DOCFLOW-V1-E10-05 |
| DOCFLOW-V1-E10-06 | DOCFLOW-V1-E10-05, DOCFLOW-V1-E11-03 |
| DOCFLOW-V1-E11-04 | DOCFLOW-V1-E11-02 |
| DOCFLOW-V1-E12-07 | CORE-V1-E0-25 |
| 01SCALE-V1-E0-57 | DOCFLOW-V1-E12-07, CORE-V1-E0-25, DOCFLOW-V1-E5-13, EXTRACTION-V1-E3-19 |
| DOCFLOW-V1-E13-06 | DOCFLOW-V1-E10-03, DOCFLOW-V1-E10-04 |
| DOCFLOW-V1-E14-05 | DELIVERY-V1-E7-03, DOCFLOW-V1-E14-03 |
| DOCFLOW-V1-E14-06 | DOCFLOW-V1-E9-08 |
| DOCFLOW-V1-E15-04 | DOCFLOW-V1-E15-03 |
| DOCFLOW-V1-E16-01 | DOCFLOW-V1-E9-06, DOCFLOW-V1-E13-06 |
| DOCFLOW-V1-E15-01 | CORE-V1-E0-26 |
| DOCFLOW-V1-E15-02 | DOCFLOW-V1-E15-01 |
| DOCFLOW-V1-E15-03 | DOCFLOW-V1-E15-01 |
| DOCFLOW-V1-E9-01 | 01SCALE-V1-E0-29, DOCFLOW-V1-E11-01, DOCFLOW-V1-E12-06 |
| DOCFLOW-V1-E9-02 | GATEWAY-V1-E0-08 |
| DOCFLOW-V1-E9-03 | DOCFLOW-V1-E9-02, SERVICEKIT-V1-E0-03 |
| DOCFLOW-V1-E9-04 | DOCFLOW-V1-E9-02 |
| DOCFLOW-V1-E9-05 | CORE-V1-E0-26, DELIVERY-V1-E7-03, DOCFLOW-V1-E15-01 |
| DOCFLOW-V1-E9-06 | DOCFLOW-V1-E9-01 |
| DOCFLOW-V1-E9-07 | DELIVERY-V1-E7-03, DOCFLOW-V1-E9-03 |
| DOCFLOW-V1-E9-08 | DELIVERY-V1-E7-03, DOCFLOW-V1-E9-03 |
| DOCFLOW-V1-E9-09 | DELIVERY-V1-E7-03 |
| DOCFLOW-V1-E9-10 | 01SCALE-V1-E0-30, CORE-V1-E0-25 |
| DOCFLOW-V1-E9-11 | DOCFLOW-V1-E9-03, CORE-V1-E0-25, DELIVERY-V1-E7-03 |
| DOCFLOW-V1-E9-12 | Wave 8, DOCFLOW-V1-E9-01, DOCFLOW-V1-E9-04, DOCFLOW-V1-E9-05, DOCFLOW-V1-E9-06, DOCFLOW-V1-E9-07, DOCFLOW-V1-E9-08, DOCFLOW-V1-E9-09, DOCFLOW-V1-E9-10, DOCFLOW-V1-E9-11 |
| DOCFLOW-V1-E9-13 | DOCFLOW-V1-E9-10, DOCFLOW-V1-E9-12 |
| DOCFLOW-V1-E9-14 | DOCFLOW-V1-E9-12, DOCFLOW-V1-E9-13 |
| CORE-V1-E8-02 | — |
| CORE-V1-E8-03 | CORE-V1-E8-02 |
| CORE-V1-E8-04 | CORE-V1-E8-03 |
| CORE-V1-E8-05 | CORE-V1-E8-02, CORE-V1-E8-03 |
| CORE-V1-E8-06 | CORE-V1-E8-08 |
| CORE-V1-E8-07 | CORE-V1-E8-05, CORE-V1-E8-06 |
| CORE-V1-E8-08 | — |
| EXTRACTION-V1-E3-09 | EXTRACTION-V1-E3-08 |
| PAYMENT-V1-E6-04 | PAYMENT-V1-E6-02 |
| IDENTITY-V1-E1-07 | IDENTITY-V1-E1-03 |
| IDENTITY-V1-E1-08 | IDENTITY-V1-E1-03 |
| EXTRACTION-V1-E3-06 | EXTRACTION-V1-E3-03 |
| CORE-V1-E0-60 | — |
| IDENTITY-V1-E1-10 | IDENTITY-V1-E1-03 |
| IDENTITY-V1-E1-17 | CORE-V1-E0-60 |
| UPLOAD-V1-E2-12 | CORE-V1-E0-60 |
| EXTRACTION-V1-E3-17 | CORE-V1-E0-60 |
| REVIEW-V1-E4-13 | CORE-V1-E0-60 |
| PAYMENT-V1-E6-12 | CORE-V1-E0-60 |
| DELIVERY-V1-E7-10 | CORE-V1-E0-60 |
| DOCFLOW-V1-E5-12 | CORE-V1-E0-60 |
| CORE-V1-E8-17 | — |
| SVC-V1-E9-01 | — |
| CORE-V1-E8-18 | — |
| CORE-V1-E17-00 | — |
| CORE-V1-E17-01 | CORE-V1-E17-00 |
| CORE-V1-E18-00 | — |
| CORE-V1-E18-01 | CORE-V1-E18-00 |
| CORE-V1-E18-02 | CORE-V1-E18-00 |
| CORE-V1-E20-00 | — |
| CORE-V1-E20-02 | CORE-V1-E20-00 |
| CORE-V1-E21-00 | — |
| CORE-V1-E21-02 | CORE-V1-E21-00 |
| CORE-V1-E22-00 | — |
| CORE-V1-E22-01 | CORE-V1-E22-00 |
| 01SCALE-V1-E19-00 | — |
| 01SCALE-V1-E19-01 | 01SCALE-V1-E19-00 |
| 01SCALE-V1-E19-11 | 01SCALE-V1-E19-00 |
| 01SCALE-V1-E19-12 | 01SCALE-V1-E19-00 |

## Milestones

| Milestone | Done when |
|---|---|
| Build pipeline ready: database, migrations and CI | SERVICEKIT-V1-E0-01, SERVICEKIT-V1-E0-03 |
| Agent access groundwork: MCP fundamentals | CORE-V1-E0-60 |
| Every module page has Market Outlook and Metrics | 01SCALE-V1-E0-14 |
| Product documentation complete | Wave 0 |
| Platform foundation live: service template and gateway | SERVICEKIT-V1-E0-07, GATEWAY-V1-E0-08 |
| People can sign up and sign in | IDENTITY-V1-E1-03, GATEWAY-V1-E1-06 |
| Upload a document | UPLOAD-V1-E2-04 |
| Claude extracts the fields, checked by rules and evals | EXTRACTION-V1-E3-03 |
| A person reviews low-confidence fields | REVIEW-V1-E4-03 |
| Pay with Stripe (test mode) | PAYMENT-V1-E6-03 |
| DocFlow works end to end: results by download and email | DELIVERY-V1-E7-03, DOCFLOW-V1-E2-05, EXTRACTION-V1-E3-04, REVIEW-V1-E4-03 |
| Support processes ready: categories, escalation and resolution times | DOCFLOW-V1-E12-02, DOCFLOW-V1-E12-03, DOCFLOW-V1-E12-04 |
| Support and customer success teams trained | DOCFLOW-V1-E12-01, DOCFLOW-V1-E12-05, DOCFLOW-V1-E14-02, DOCFLOW-V1-E14-04 |
| The business is ready: sales, marketing, operations, finance, customer success and security | Wave 8 |
| DocFlow is live in production | Wave 8, DOCFLOW-V1-E9-01, DOCFLOW-V1-E9-02, DOCFLOW-V1-E9-03, DOCFLOW-V1-E9-04, DOCFLOW-V1-E9-05, DOCFLOW-V1-E9-06, DOCFLOW-V1-E9-07, DOCFLOW-V1-E9-08, DOCFLOW-V1-E9-09, DOCFLOW-V1-E9-10, DOCFLOW-V1-E9-11, DELIVERY-V1-E7-03, DOCFLOW-V1-E2-05, EXTRACTION-V1-E3-04, REVIEW-V1-E4-03 |
| Hypercare done and first post-launch review | DOCFLOW-V1-E9-12, DOCFLOW-V1-E9-13, DOCFLOW-V1-E9-14 |

## Risks and notes

- **Biggest risk:** SERVICEKIT-V1-E0-07 (L). Every engineering wave waits on it.
- **The documentation gates the business steps:** its sections need real sources (market figures with links, prices, metrics targets); a section without them stays "Coming Soon...".
- **Second:** EXTRACTION-V1-E3-02 (L), the first real Claude call; its quality is measured by EXTRACTION-V1-E0-04's evals and its spend capped by CORE-V1-E0-26.
- Issue #45 is titled "Store outputs"; the epics file calls DOCFLOW-V1-E5-04 "Build outputs on demand".
- **New in v7: the product managers carry the technical design.** With the API spec, data model, schema, architecture and MCP design in the product phase, the two product managers hold more of the remaining work than the three engineers' share of it allows; the plan shows where they hold engineering up.
