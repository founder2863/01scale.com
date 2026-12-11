---
name: review-ux
description: Review the user experience of a 01scale service, app or site page for gaps (journeys, states, dead ends, copy, accessibility, screen sizes and dark mode, design system, trust moments, agent parity) by running the ux-reviewer agent, which reads the design documents and screenshots the built pages, then save its report. Use when asked to review UX, user journeys, UI components, a page or a flow, or "what's missing in the experience". Argument - a module or service (identity v1), an app (docflow v1) or a site path (/products/docflow/try).
---

# Review the UX

Runs the `ux-reviewer` agent and saves its report. The reviewer is an agent, not an inline step, so it reads the design without the reasoning of whoever wrote it, and its reading and screenshots do not fill this session. It only reports; nothing is changed until Nikhil says so.

## Steps

1. **Resolve the scope** from the argument: the design folder (`docs/services/<service>/v<N>/`, `docs/apps/<app>/v<N>/`) and the built pages to look at (the module's `/products/<module>/ui-components` gallery if it has one, an app prototype such as `/products/docflow/try`, or the path given). If the argument is missing or matches nothing, ask.
2. **Brief the agent** with the scope (folders, stories and paths) and nothing else: not your own view of the design, so the review is independent. For an app with several services, one agent per service plus one for the app's flow can run in parallel.
3. **Save** the report as `docs/process/ux-reviews/<YYYY-MM-DD>-<scope>.md` (for example `2026-12-10-identity-v1.md`), merging reports if there were several. Do not commit screenshots.
4. **Tell Nikhil** the counts by severity, the Blockers, and the questions, and ask which fixes to make.

## Rules that are easy to get wrong

- Do not fix designs in the same change as the review. Each fix is a change to the owning module's design file (`scripts/site/<service>_design.py`, then `npm run site:data`) or its story.
- Do not ask the reviewer to judge APIs or data (`review-architecture`) or story wording (`review-backlog`).
- Reviews cost tokens: record them against story `CORE-V1-E21-02` while it is open, then as product work on the story whose design was reviewed (`record-token-costs`).
