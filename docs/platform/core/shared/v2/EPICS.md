# Platform Core (shared) V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the Platform Core V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E15 · Platform gateway (MVP2 "h")
**Goal:** move the platform's protections from hosting settings into the gateway service itself.

### CORE-V2-E15-02 · AI usage and budget as a platform component — M
Decided by Nikhil on 21 Nov 2026: in MVP1 each app counts its own Claude budget ($5 on Opus 5.5, then $5 on Haiku 5.5, a month); MVP2 moves the counting into the platform.
As the owner, I want one place that counts every Claude call from every service and app, so budgets are enforced the same way everywhere and no app has to build its own counter.
- **AC1:** A Platform Core component records each Claude call (app, service, model, tokens in and out, cost) and answers, before a call, which model the caller may use: Opus until its budget is used, then Haiku, then none until next month.
- **AC2:** Budgets are configuration per app, not code. The MVP1 values carry over: $5 on Opus and $5 on Haiku a month for each app.
- **AC3:** Extraction (`EXTRACTION-V1-E3-02` AC7) and AutoRep (`AUTOREP-V1-E6-02`) stop counting their own spend and use this component; their behaviour for a person does not change.
- **AC4:** It records numbers only, never prompts, documents, reviews or replies (Nikhil's privacy rule).
- **AC5:** The Costs page shows each app's spend this month against its budget.
- **Service:** Platform (service template and a shared usage store)
- **API design:** Designed in the story when it is picked up: a check before a call and a record after it, callable only with a service token.
- **Database design:** Designed in the story: one table of usage rows (app, service, model, tokens, cost, created_at) in the component's own schema.

---

## E17 · Build agents (V2): the build agents deferred from V1
**Goal:** build the agents designed in `01SCALE-V2-E19`, under the charter of `CORE-V1-E17-01`. Moved from V1 on 8 Dec 2026 (Nikhil).

### CORE-V2-E17-03 · Story conformance reviewer agent
As a product leader, I want every code PR checked against its story and the repository rules before I review it, so I spend my review on judgement, not on checking lists.
- **AC1:** *Goal.* Say whether a PR builds exactly its story. It checks that every acceptance criterion is met, the endpoints and tables match the story's API and database design, every new endpoint has its MCP tool (`CORE-V1-E0-06` AC3, `CORE-V1-E0-60`), no service imports another's code or reads another's schema, audit entries exist where the rules require them, no user data or secret is committed, and token costs are recorded (`CLAUDE.md` step 7).
- **AC2:** *Trigger.* Before a code PR is marked ready for review, starting with `SERVICEKIT-V1-E0-07`. The main session starts it with the PR's story ID.
- **AC3:** *Permissions.* It may read the repository and run read-only commands: `git diff`, `git log`, `npm run schema:check`, `npm run links:check` and the test command that CI adds (`SERVICEKIT-V1-E0-03`). It writes only its report, to the scratch folder of the session, which the main session posts to the PR after Nikhil asks. It cannot edit code, push or comment on GitHub.
- **AC4:** *Boundaries.* It fixes nothing, and it never marks a PR ready, approves or merges. When the story is ambiguous it raises a question rather than choosing an answer (`CLAUDE.md`: spec first). It reviews only the PR it was given.
- **AC5:** *Guardrails.* Each finding names the acceptance criterion or rule and the file and line. The planted-instruction test (`CORE-V2-E17-01` AC4) runs on it. It never prints the contents of an environment file or a fixture marked private.
- **AC6:** *Output.* A checklist: each acceptance criterion and rule, marked met, not met or not checkable, then the findings, then a verdict.
- **AC7:** *Proof.* Each finding the agent raised and Nikhil accepted is counted per PR, for the Agents tab (`01SCALE-V1-E19-12`).
- **Design:** persona, will do, will never do and maturity in `01SCALE-V2-E19-03`.
- **Sizes:** product S · engineering M
- **Service:** Platform Core (`.claude/agents/story-reviewer.md`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: not started.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### CORE-V2-E17-04 · Cost recorder agent
As a product leader, I want token costs recorded and classified by an agent with one job, so every PR carries its costs (my rule) without filling the main session's context.
- **AC1:** *Goal.* Record the session's requests in the token ledger and give each new row its phase and class under Nikhil's rules (`CORE-V1-E8-16`, `CORE-V1-E8-18` AC6), then refresh the generated cost data. When a story's issue is to close, draft the closing comment `CLAUDE.md` step 8 asks for: the PRs, the token cost from the ledger and the human-cost figure from `npm run human-costs`.
- **AC2:** *Trigger.* At the end of a working session and before a PR is marked ready for review, started by the main session following the `record-token-costs` skill.
- **AC3:** *Permissions.* It may run `npm run costs`, `npm run human-costs`, `npm run total-cost`, `npm run test:costs` and `scripts/costs/extract_session.py`. It may write only `docs/process/token-ledger.json`, `docs/process/token-classes.json`, `docs/process/TOKEN-COSTS.md` and the generated files under `app/how-its-built/` that those commands write. It cannot comment on or close issues.
- **AC4:** *Boundaries.* It never computes a cost itself: every figure comes from the scripts. It never types a cost that the tool did not record (pending stays pending, `CORE-V1-E0-13` AC5). It never changes the classification rules.
- **AC5:** *Guardrails.* A row it cannot place with confidence is marked unclassified and listed for Nikhil, so `npm run costs` stops on it by design. `npm run test:costs` must pass before it reports. Totals before and after are in its report, so any change is visible.
- **AC6:** *Output.* The rows it added, their classes, the rows it could not place, the new totals and, when asked, the draft closing comment for Nikhil to post.
- **AC7:** *Honesty about scope.* The Agents tab describes it as a small agent wrapped around fixed scripts. The judgement is the classification and knowing when to ask; if the rules become mechanical, it becomes a skill again.
- **Design:** persona, will do, will never do and maturity in `01SCALE-V2-E19-06`.
- **Sizes:** product S · engineering S
- **Service:** Platform Core (`.claude/agents/cost-recorder.md`, `scripts/costs/`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: not started.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### CORE-V2-E17-05 · Eval analyst agent
As a product leader, I want every prompt or model change to come with an eval report written the same way, so extraction quality is judged on evidence, not on a few examples.
- **AC1:** *Goal.* Run the evals for a change to an extraction prompt or model, compare the results with the thresholds in `docs/services/extraction/v1/EVALS.md`, and write the report the PR must include.
- **AC2:** *Trigger.* On demand, and on PRs labelled `evals` (`CLAUDE.md` step 9). It is never run on every PR, because evals cost money.
- **AC3:** *Permissions.* It may run `npm run eval` (the harness of `EXTRACTION-V1-E0-04`, not built yet) against the recorded fixtures and datasets in `evals/datasets/`. It writes only `evals/reports/<date>-<prompt>-v<N>.md`. It cannot edit prompts, datasets or thresholds.
- **AC4:** *Boundaries.* It never changes a prompt to make an eval pass, never moves a threshold and never drops a failing case. A regression is reported as a regression.
- **AC5:** *Guardrails.* Datasets are synthetic or public with a licence (`CLAUDE.md`: user data stays private); the agent checks each dataset's licence note and stops if it is missing. It quotes no field values beyond the synthetic dataset. Its spend per run is capped in its file, and a run that would go over stops and asks.
- **AC6:** *Output.* The report: each metric against its threshold, the change from the last report, the failing cases by ID, and a verdict (`pass`, `regression` or `blocked`).
- **Design:** persona, will do, will never do and maturity in `01SCALE-V2-E19-05`.
- **Sizes:** product S · engineering S
- **Service:** Platform Core (`.claude/agents/eval-analyst.md`), for LLM Extraction (`EXTRACTION-V1-E0-04`, `EXTRACTION-V1-E3-02`)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: not started.** Build with `EXTRACTION-V1-E3`.

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

