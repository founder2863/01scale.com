# PRD — 01scale V1: the portfolio site, 01scale.com

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), written by Claude Code from existing documents only, for Nikhil's review (`CORE-V1-E0-44` AC2) |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Built on | Platform Core V1 ([shared PRD](../../platform/core/shared/v1/PRD.md)): the design system and the site & docs template; it shows the services and apps but uses none of them |

## 1. Summary
01scale.com is Nikhil Shrivastava's live portfolio of working prototypes. It shows hiring managers for platform product leadership roles his hands-on experience building with AI (CLAUDE.md, "What this is"). The site is not an app: it uses no platform service and is not listed under Products (Nikhil, 22 Nov 2026).

## 2. Who it is for
Hiring managers for platform product leadership roles, judging how Nikhil builds, plans and learns, not only what he built (the user stories in `docs/01scale/v1/EPICS.md`).

## 3. What it has
From CLAUDE.md (workflow, step 5) and the stories.
- **Home**: cover, in numbers, companies, what he owned, academics, recommendations, contact (`01SCALE-V1-E0-36` to `01SCALE-V1-E0-42`).
- **Products**: Apps and Services by name, a page per app version and per service, a page per module with fifteen sections under four headings (`01SCALE-V1-E0-10`, `01SCALE-V1-E0-21`, `01SCALE-V1-E0-32` to `01SCALE-V1-E0-35`, `01SCALE-V1-E0-48` to `01SCALE-V1-E0-50`).
- **Platform**: Platform Core with a page per component, Platform Architecture and Apps Architecture (`01SCALE-V1-E0-22`, `01SCALE-V1-E0-23`).
- **How It's Built**: Skills, Token Costs, Agents, Total Cost, Roadmap, Constraints and Expensive Mistakes (`CORE-V1-E0-12`, `01SCALE-V1-E0-31`, `01SCALE-V1-E0-45` to `01SCALE-V1-E0-47`, `01SCALE-V1-E0-54`, `01SCALE-V1-E8-01`, `01SCALE-V1-E8-10`, `01SCALE-V1-E8-11`). The tooling behind the cost pages is Platform Core's (epic `CORE-V1-E8`).
- **Agents** (on How It's Built; epic `01SCALE-V1-E19`, proposed 8 Dec 2026): what an agent is, how its maturity is rated (capability, autonomy per action, and the risk that caps it), the story template each agent's design follows (each agent is its own epic in the product that owns it, Nikhil, 11 Dec 2026), the Agents tab showing every agent, and Nikhil's article *Agents Don't Have One Level*.

## 4. Rules
- Pages use the full screen width, text included, and work from 320 to 1920 pixels wide, in light and dark mode (Nikhil, PR #142).
- A section whose design is not finalized shows "Coming Soon..."; content is never invented to fill it.
- Page content comes from the stories and the design sources, never typed into the page.

## 5. Out of scope
Go-live, operations and business-readiness epics: the site needs none (Nikhil, 28 Nov 2026).
