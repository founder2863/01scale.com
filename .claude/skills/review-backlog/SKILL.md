---
name: review-backlog
description: Review 01scale epics and user stories against industry practice (what, why, persona, testable acceptance criteria, INVEST, not too much how) by running the epic-reviewer and story-reviewer agents, then save their report. Use when asked to review, check or critique an epic, a story, a backlog or an EPICS.md file, or "are these stories ready to develop". Argument - an epic ID (IDENTITY-V1-E1), a story ID (IDENTITY-V1-E1-02), a product version (identity v1) or a file path.
---

# Review the backlog

Runs the two backlog reviewers and brings their findings together. The reviewers are agents, not inline steps, so they read the epics without the reasoning of whoever wrote them, and their reading does not fill this session. They only report; nothing is changed until Nikhil says so.

## Steps

1. **Resolve the scope** from the argument:
   - a story ID: that story only, run `story-reviewer`;
   - an epic ID: the epic and all its stories, run `epic-reviewer` and `story-reviewer` in parallel;
   - a product version or an `EPICS.md` path: every epic in the file. Run one `epic-reviewer` for the file, and one `story-reviewer` per epic, all in parallel (keep it under ten agents; group small epics together).
   If the argument is missing or matches nothing, ask which epic or story.
2. **Brief each agent** with the scope (IDs and the file path) and nothing else: not your own opinion of the stories, so the review is independent.
3. **Merge the reports** into one, in the format in `docs/process/BACKLOG-REVIEW-RULES.md`: one summary table, the epic sections, the story sections in ID order, the patterns and the questions. Remove duplicate findings; keep the more specific one.
4. **Save** it as `docs/process/backlog-reviews/<YYYY-MM-DD>-<scope>.md` (for example `2026-12-09-identity-v1.md`), unless asked for a quick check only.
5. **Tell Nikhil** the verdict counts (Ready, Nearly ready, Not ready), the top three patterns and the questions, and ask which fixes to make.

## Rules that are easy to get wrong

- Do not fix the stories in the same change as the review. Fixes are a separate change, after Nikhil approves them; a story whose design changes also needs its product page data updated (`CLAUDE.md`, workflow step 4).
- Do not ask the reviewers to judge the API or database design; that is `review-architecture`.
- Reviews cost tokens: record them against story `CORE-V1-E20-02` while it is open, then against the story whose epic was reviewed, as product work (`record-token-costs`).
