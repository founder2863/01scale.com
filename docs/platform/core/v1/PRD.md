# PRD — Platform Core V1: what every 01scale service is built on

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), written by Claude Code from existing documents only, for Nikhil's review (`CORE-V1-E0-44` AC2) |
| Epics | `docs/platform/core/v1/EPICS.md` (V2: `docs/platform/core/v2/EPICS.md`) |
| Decisions | `docs/platform/core/v1/DECISIONS.md` |
| Architecture | `docs/architecture/ARCHITECTURE.md` (§6 to §12) |
| Refers to | No other PRD: Core is the lowest layer (`CORE-V1-E0-55` AC6) |

## 1. Summary
Platform Core is the internal plumbing the platform services and apps are built on: one gateway, one service template, one design system, shared API and data standards, agent access, audit, monitoring, CI and a security baseline. It is not a product a customer buys, so it has no go-live or business-readiness epics of its own (Nikhil, 28 Nov 2026). Source: `ARCHITECTURE.md`, `scripts/site/platform_core.py` (the Platform Core page).

## 2. Why it exists
Each platform service is released, demoed and marketed on its own, but they must behave as one platform. Core holds what would otherwise be written six times, so a new service is mostly a copy of the template and every service answers, fails, logs and authenticates the same way (`ARCHITECTURE.md` §7 and §9).

## 3. Components in V1
From the Platform Core page (`scripts/site/platform_core.py`); stories in `docs/platform/core/v1/EPICS.md`.

| Component | What it gives every service | Stories |
|---|---|---|
| Gateway | One address for the whole platform; routes `/api/{service}/…` and exchanges a cookie or API key for an access token | `CORE-V1-E0-08`, `CORE-V1-E1-06` |
| Service template | The starting point every service is copied from (`packages/service-kit`) | `CORE-V1-E0-07` |
| Design system | Shared tokens and accessible base components (`packages/ui-core`) | `CORE-V1-E0-19` |
| API standards | One set of API rules and the tooling that enforces them (`docs/architecture/API-DESIGN.md`) | `CORE-V1-E0-05` |
| Data standards | One Neon project, a schema and role per service (`docs/architecture/DATABASE-DESIGN.md`) | `CORE-V1-E0-01` |
| Agent access | Keys accepted at the gateway, an MCP server per service, combined at `/api/mcp` (the keys themselves are Identity's, `SVC-V1-E1-10`) | `CORE-V1-E0-06` |
| Audit log | One way to record every important event, in each service's own append-only table | `CORE-V1-E0-02` |
| Monitoring | Follow one request through every service | `CORE-V1-E0-25` |
| CI & deployment | Checks on every pull request and a pipeline per service | `CORE-V1-E0-03` |
| Security baseline | The security bar every service meets, and a safe live demo | `CORE-V1-E0-26` |
| Site & docs template | One product page template for every module, filled from its design source | `01SCALE-V1-E0-10`, `CORE-V1-E0-12`, `01SCALE-V1-E0-18`, `01SCALE-V1-E0-21` |

The eval harness is not in Core: it stays with LLM Extraction until a second product needs it (Nikhil, 28 Nov 2026; `SVC-V1-E0-04`).

Core also holds the generic tooling of the repository: its structure and naming conventions (`CORE-V1-E0-44`, `CORE-V1-E0-55`), the design skills (`CORE-V1-E0-12`) and the cost tooling (`CORE-V1-E0-13`, epic `CORE-V1-E8`). The pages that show them are 01scale's (`docs/01scale/v1/PRD.md`).

## 4. Naming conventions (requirement for every product)
The rules are `CORE-V1-E0-55`; this section is where they are written once, and CLAUDE.md points here.

1. **Products.** One prefix each, in capitals: `01SCALE` (the portfolio site), `CORE` (Platform Core), `SVC` (the platform services, as one release), `DOCFLOW` and `AUTOREP` (the apps). A new app gets its own prefix when its PRD is written.
2. **Layers: generic goes down, specific goes up.** Work more than one product could use belongs to the lowest layer it is generic for (CORE, then SVC); work specific to one app or to the site belongs to that product. A capability stays with the product that needs it until a second product needs it.
3. **Versions.** Each product has its own versions, `V1`, `V2`, …. The phases MVP1 and MVP2 are not in any ID: MVP1 work is V1 of its product, MVP2 work is V2.
4. **IDs.** An epic is `<PRODUCT>-V<N>-E<epic>`, a story `<PRODUCT>-V<N>-E<epic>-<NN>` (for example `CORE-V1-E0-07`, `SVC-V1-E1-02`, `DOCFLOW-V1-E5-01`, `AUTOREP-V1-E2-03`, `01SCALE-V1-E0-14`). Numbers are kept when work moves between products and never reused. `00` in every epic is reserved for its "PRD and epic" story. One ID and one issue per story; phases are never in the ID.
5. **Documents.** One folder per product version, `docs/<product>/v<N>/`, with `PRD.md`, `EPICS.md`, `DECISIONS.md` and the product's design documents beside them:
   ```
   docs/01scale/v1/                  the portfolio site
   docs/platform/core/v1/            Platform Core (+ gateway/, service-kit/ design documents)
   docs/services/v1/                 all platform services, one release
   docs/services/<service>/v1/       each service's design documents (versioned per service)
   docs/apps/docflow/v1/  …/v2/      DocFlow (+ its design documents)
   docs/apps/autorep/v1/             AutoRep
   ```
   Architecture, process, evals and infrastructure documents belong to no single product and stay where they are.
6. **PRDs refer downward only.** Five PRDs: 01scale, Core, Services, DocFlow, AutoRep. Services may refer to Core; DocFlow and AutoRep to Services or Core; no PRD repeats what a lower one says, and none refers upward.
7. **GitHub issues, two levels.** An epic issue `[<EPIC-ID>] <epic title>` with its goal and scope, created first; each story issue `[<STORY-ID>] <story title>` attached as its sub-issue. The epic issue closes when all its stories are closed. Labels: `product:<01scale|core|svc|docflow|autorep>`, the version (`v1`), `epic:<EPIC-ID>`, plus `service:<name>` and `llm` where they apply; epic issues also carry `epic`. AutoRep keeps its stories in its file only, with no issues, unless Nikhil says otherwise.
8. **History is not rewritten.** Merged pull requests, commits, dated reviews and frozen roadmap versions keep the IDs they were written with; `docs/process/id-map.json` links them to today's.

## 5. Out of scope for V1
- Go-live, operations and business-readiness epics: Core is internal (Nikhil, 28 Nov 2026).
- Rate limiting in the gateway and AI usage as a platform component, and permission checks in every service: V2 (`CORE-V2-E15-01`, `CORE-V2-E15-02`, `CORE-V2-E16-04`).
