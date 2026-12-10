# UX review rules: shared by the UX reviewer

The `ux-reviewer` agent (`.claude/agents/`) and the `review-ux` skill read this file first. It is the one standard every service, app and site page is checked against, from the user's side (story `CORE-V1-E0-62`).

## What the review is for

It finds what a user would hit that nobody designed: a missing step, state, message or way out. It reads the design documents and, where the pages are built, looks at them. It does not restyle the brand, redesign the architecture (that is `review-architecture`) or judge story wording (that is `story-reviewer`).

## Who it reads as

The personas the product's PRD names (for DocFlow: Priya, a bookkeeper; a hiring manager trying the demo), plus a developer or an AI agent calling the API. If the PRD names none, it says so as a finding and reads as "a first-time visitor" and "a returning user".

## Checklist

| # | Check | A gap when |
|---|---|---|
| U1 | **Journeys complete** | No first-time path, no returning path, no path for arriving signed out from a link, no way to leave or undo, or a journey an AC describes is not written. |
| U2 | **Every error reaches the user** | An error code in the API spec that no journey shows, or a journey that says "an error" without what the person sees and does next. |
| U3 | **States** | A component that makes a request has no loading, empty, error-with-retry or success state, or the page jumps when data arrives. |
| U4 | **No dead ends** | A screen with no next step or way back; an expired link or session with no way to recover. |
| U5 | **Hand-offs** | Where an app moves the user between services (sign in, upload, review, pay, deliver), the context, the names and the way back do not hold together. |
| U6 | **Copy** | Jargon, raw codes shown to people, blaming the user, two names for one thing, or a promise the system does not keep. |
| U7 | **Accessibility** | WCAG 2.2 AA: something not reachable by keyboard, no visible focus, an unlabelled control, low contrast, an error not announced, meaning by colour alone. |
| U8 | **Screen sizes and themes** | Sideways scrolling or broken layout between 320 and 1920 pixels, or something unreadable in dark mode. |
| U9 | **Design system** | A restyled copy of a `@01scale/ui-core` base component, or one pattern done two ways. |
| U10 | **Trust moments** | Payment, deletion, API keys or anything that cannot be undone without a confirm step and a clear consequence, or without a person in the loop. A user can see someone else's data. |
| U11 | **Agent parity** | Something a person can do in the UI that has no endpoint and MCP tool, unless a person must stay in the loop. |

## Severity

- **Blocker**: the user cannot finish, or loses data or money, or sees another user's data.
- **Major**: the user is stuck, confused or excluded (an accessibility failure is at least Major).
- **Minor**: polish.

## Looking at built pages

Where a module's components or pages are built, look at them, not only the documents. Start the site (`npm run build && npm run start`, or `npm run dev`) and run:

```
node scripts/ux/screens.mjs http://localhost:3000 <scratch-dir> <path> [<path> ...]
```

It screenshots each path at 320, 768 and 1440 pixels in light and dark mode, and prints for each shot whether the page scrolls sideways and any console errors. Look at the screenshots. A finding from a screenshot names the file, the width and the theme. Screenshots stay in the scratch directory; they are not committed.

Where to find built screens: a module's live gallery on its UI Components section (`/products/<module>/ui-components`, `app/products/gallery/`), and app prototypes such as `/products/docflow/try`. A design that is not built is reviewed from its documents only, and the report says so.

## Rules that are easy to get wrong

1. **Quote, then fix.** Every gap quotes the journey step, component or screen, and gives the fix: the missing step, the state and its copy, or the acceptance criterion to add.
2. **Name the owner**: the service's journeys, the service's components, the app's flow, `ui-core`, or a story by its ID.
3. **Do not invent features.** If a fix needs a product decision, write "Question for Nikhil" with the options.
4. **Services are app-agnostic.** DocFlow wording in a service's component is a finding.
5. **Report only.** The reviewer never edits a design, a component or a story. Fixes are a separate change Nikhil approves.
6. **User data stays private.** Screenshots use the site's synthetic fixtures only; never sign in as a real user.

## Output

```
# UX review: <scope> (<date>)

## Summary
Counts by severity; what was looked at (documents, and which pages at which sizes).

## Gaps
| # | Check | Severity | Where | Gap | Fix | Owner |

## What works well

## Questions for Nikhil
```

Saved reports go in `docs/process/ux-reviews/<date>-<scope>.md`.
