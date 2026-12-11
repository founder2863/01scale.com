# PRD — Platform Core V1 (shared): what every 01scale service is built on

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), written by Claude Code from existing documents only, for Nikhil's review (`CORE-V1-E0-44` AC2) |
| Epics | [`EPICS.md`](EPICS.md) (V2: [`../v2/EPICS.md`](../v2/EPICS.md)) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Components with their own PRD | [Gateway](../../gateway/v1/PRD.md), [Service kit](../../service-kit/v1/PRD.md) |
| Architecture | [`ARCHITECTURE.md`](../../../architecture/ARCHITECTURE.md) (§6 to §12) |
| Refers to | No other PRD: Core is the lowest layer (`CORE-V1-E0-55` AC6) |

## 1. Summary
Platform Core is the internal plumbing the platform services and apps are built on: one gateway, one service template, one design system, shared API and data standards, agent access, audit, monitoring, CI and a security baseline. It is not a product a customer buys, so it has no go-live or business-readiness epics of its own (Nikhil, 28 Nov 2026). Source: `ARCHITECTURE.md`, `scripts/site/platform_core.py` (the Platform Core page).

## 2. Why it exists
Each platform service is released, demoed and marketed on its own, but they must behave as one platform. Core holds what would otherwise be written six times, so a new service is mostly a copy of the template and every service answers, fails, logs and authenticates the same way (`ARCHITECTURE.md` §7 and §9).

## 3. Components in V1
From the Platform Core page (`scripts/site/platform_core.py`); stories in `docs/platform/core/shared/v1/EPICS.md`.

| Component | What it gives every service | Stories |
|---|---|---|
| [Gateway](../../gateway/v1/PRD.md) | One address for the whole platform; routes `/api/{service}/…` and exchanges a cookie or API key for an access token | `GATEWAY-V1-E0-08`, `GATEWAY-V1-E1-06` |
| [Service template](../../service-kit/v1/PRD.md) | The starting point every service is copied from (`packages/service-kit`) | `SERVICEKIT-V1-E0-07` |
| Design system | Shared tokens and accessible base components (`packages/ui-core`) | `CORE-V1-E0-19` |
| API standards | One set of API rules and the tooling that enforces them (`docs/platform/architecture/API-DESIGN.md`) | `SERVICEKIT-V1-E0-05` |
| Data standards | One Neon project, a schema and role per service (`docs/platform/architecture/DATABASE-DESIGN.md`) | `SERVICEKIT-V1-E0-01` |
| Agent access | Keys accepted at the gateway, an MCP server per service, combined at `/api/mcp` (the keys themselves are Identity's, `IDENTITY-V1-E1-10`) | `CORE-V1-E0-06` |
| Audit log | One way to record every important event, in each service's own append-only table | `SERVICEKIT-V1-E0-02` |
| Monitoring | Follow one request through every service | `CORE-V1-E0-25` |
| CI & deployment | Checks on every pull request and a pipeline per service | `SERVICEKIT-V1-E0-03` |
| Security baseline | The security bar every service meets, and a safe live demo | `CORE-V1-E0-26` |
| Site & docs template | One product page template for every module, filled from its design source | `01SCALE-V1-E0-10`, `CORE-V1-E0-12`, `01SCALE-V1-E0-18`, `01SCALE-V1-E0-21` |

The eval harness is not in Core: it stays with LLM Extraction until a second product needs it (Nikhil, 28 Nov 2026; `EXTRACTION-V1-E0-04`).

Core also holds the generic tooling of the repository: its structure and naming conventions (`CORE-V1-E0-44`, `CORE-V1-E0-55`), the design skills (`CORE-V1-E0-12`), the cost tooling (`CORE-V1-E0-13`, epic `CORE-V1-E8`). The pages that show them are 01scale's (`docs/01scale/v1/PRD.md`).

Core also holds the **build agents**: Claude Code subagents with one job each, under one charter for their goal, permissions, boundaries and guardrails (epic `CORE-V1-E17`, proposed 2 Dec 2026), and nothing that merges, pushes or pays. Each agent is its own epic, holding its design story, its build story and its proof (Nikhil, 11 Dec 2026): the architecture reviewer (`CORE-V1-E18`), the epic and story reviewers (`CORE-V1-E20`), the UX reviewer (`CORE-V1-E21`) and the builder's agent, the Claude Code session itself (`CORE-V1-E22`). `CORE-V1-E19` is not used. Three more are deferred to V2 (`CORE-V2-E17`). What an agent is, how its maturity is rated, and the Agents tab are 01scale's (epic `01SCALE-V1-E19`); AutoRep's review-response agent is AutoRep's (`AUTOREP-V1-E3-05`); the agent that uses DocFlow as a customer is DocFlow V2's (`DOCFLOW-V2-E18`).

## 4. Naming conventions (requirement for every product)
The rules are `CORE-V1-E0-55`; this section is where they are written once, and CLAUDE.md points here.

1. **Products.** One prefix each, in capitals: `01SCALE` (the portfolio site); the apps `DOCFLOW` and `AUTOREP`; each platform service as a product of its own, designed, built and released on its own: `IDENTITY`, `UPLOAD`, `EXTRACTION`, `REVIEW`, `PAYMENT`, `DELIVERY`, with `SVC` for what applies to all services; and Platform Core's components with a design of their own, `GATEWAY` and `SERVICEKIT`, with `CORE` for what applies to all of Platform Core. A new app, service or core component gets its own prefix when its PRD is written (amended by `CORE-V1-E0-57`).
2. **Layers: generic goes down, specific goes up.** Work more than one product could use belongs to the lowest layer it is generic for (Core shared, then the services' shared part); work specific to one service, core component, app or the site belongs to that product. A capability stays with the product that needs it until a second product needs it.
3. **Versions.** Each product has its own versions, `V1`, `V2`, …. The phases MVP1 and MVP2 are not in any ID: MVP1 work is V1 of its product, MVP2 work is V2.
4. **IDs.** An epic is `<PRODUCT>-V<N>-E<epic>`, a story `<PRODUCT>-V<N>-E<epic>-<NN>` (for example `SERVICEKIT-V1-E0-07`, `CORE-V1-E0-55`, `IDENTITY-V1-E1-02`, `EXTRACTION-V1-E3-02`, `SVC-V1-E9-01`, `DOCFLOW-V1-E5-01`, `AUTOREP-V1-E2-03`, `01SCALE-V1-E0-14`). Numbers are kept when work moves between products and never reused. `00` in every epic is reserved for its "PRD and epic" story. One ID and one issue per story; phases are never in the ID.
5. **Documents.** Every product has one folder with a folder per version, `v1/` and `v2/`. Each version holds `PRD.md` (which links its `EPICS.md` and `DECISIONS.md`), `EPICS.md`, `DECISIONS.md`, the product's design documents and, where it has LLM outputs, `EVALS.md`. A version not designed yet holds only a `README.md` saying so.
   ```
   docs/01scale/v1/ v2/                     the portfolio site
   docs/apps/docflow/v1/ v2/                DocFlow
   docs/apps/autorep/v1/ v2/                AutoRep
   docs/services/<service>/v1/ v2/          identity, upload, extraction, review, payment, delivery
   docs/services/shared/v1/ v2/             what applies to all services
   docs/platform/core/<component>/v1/ v2/   gateway, service-kit
   docs/platform/core/shared/v1/ v2/        what applies to all of Platform Core (this PRD)
   docs/platform/architecture/              the platform's architecture, API and database rules, reviews
   ```
   Process and infrastructure documents belong to no single product and stay where they are.
6. **PRDs refer downward only.** Every product version has its PRD. A service's PRD may refer to the services' shared PRD and to Core; the services' shared PRD and a core component's PRD may refer to this one; the DocFlow and AutoRep PRDs may refer to any service or Core PRD; no PRD repeats what a lower one says, and none refers upward.
7. **GitHub issues, two levels.** An epic issue `[<EPIC-ID>] <epic title>` with its goal and scope, created first; each story issue `[<STORY-ID>] <story title>` attached as its sub-issue. The epic issue closes when all its stories are closed. Labels: `product:<prefix in lower case>` (for example `product:extraction`), the version (`v1`), `epic:<EPIC-ID>`, plus `service:<name>` and `llm` where they apply; epic issues also carry `epic`. AutoRep keeps its stories in its file only, with no issues, unless Nikhil says otherwise.
8. **History is not rewritten.** Merged pull requests, commits, dated reviews and frozen roadmap versions keep the IDs they were written with; `docs/process/id-map.json` links them to today's.

## 5. Out of scope for V1
- Go-live, operations and business-readiness epics: Core is internal (Nikhil, 28 Nov 2026).
- Rate limiting in the gateway and AI usage as a platform component, and permission checks in every service: V2 (`GATEWAY-V2-E15-01`, `CORE-V2-E15-02`, `SERVICEKIT-V2-E16-04`).
