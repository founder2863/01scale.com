# 01scale V2 — Epics and stories

Requirements: not written yet (see [`README.md`](README.md)). Naming: `CORE-V1-E0-55`. Sizes as in V1 (`CORE-V1-E8-18`).

---

## E19 · Agents (V2): the agent designs deferred from V1
**Goal:** the agent designs Nikhil moved out of V1 on 8 Dec 2026, because no V1 app or service needs them. The framework, the agents kept in V1 and the Agents tab are in [`../v1/EPICS.md`](../v1/EPICS.md) (`01SCALE-V1-E19`).

### 01SCALE-V2-E19-03 · The story conformance reviewer
As Nikhil reviewing a pull request, I want each PR checked against its story and my rules before I look, so I spend my review on judgement, not on checklists.
- **Will do:** check each acceptance criterion, the API and database design, an MCP tool for every endpoint, no cross-service code or schema access, audit entries, no secrets or user data, and token costs recorded; return a checklist (met, not met, not checkable) and a verdict.
- **Will never do:** fix code, approve, mark a PR ready, merge, or choose an answer when the story is ambiguous (it asks).
- **Maturity:** capability **C2**. Autonomy: its report **A4**; its verdict **A0** (Nikhil decides); a comment on the PR **A2** (public). Risk low: it writes no code.
- **Limits enforced in code:** read-only tools, no GitHub access, writes only its report (`CORE-V1-E17-01`).
- **To move up:** none planned; a reviewer should recommend, not decide.
- **Success measure:** findings Nikhil accepts per PR; issues he finds that it missed.
- **Built by:** `CORE-V2-E17-03`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: designed.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### 01SCALE-V2-E19-05 · The eval analyst
As Nikhil, the owner of extraction quality, I want every prompt or model change judged against the eval thresholds the same way, so quality is decided on evidence, not on a few examples.
- **Will do:** run the evals for the change, compare each metric with `docs/services/extraction/v1/EVALS.md`, list the failing cases and write the report the PR must include.
- **Will never do:** change a prompt to pass, move a threshold, drop a failing case, or use a dataset without a licence note.
- **Maturity:** capability **C2**. Autonomy: running evals **A3** (spends money inside a cap); its report **A4**; any prompt, threshold or dataset change **A0**. Risk: money within a written limit, so A3 at most.
- **Limits enforced in code:** spend cap in its file; writes only `evals/reports/` (`CORE-V1-E17-01`).
- **To move up:** none; an agent that grades its own prompts must not change them.
- **Success measure:** every prompt or model PR carries a report; regressions caught before merge.
- **Built by:** `CORE-V2-E17-05`, with `EXTRACTION-V1-E3`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: designed.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### 01SCALE-V2-E19-06 · The cost recorder
As Nikhil, who owns the build budget, I want every PR to carry its token costs, classified by my rules, without the main session doing it, so the cost pages are always current and the main session stays small.
- **Will do:** add the session's requests to the ledger, give each row its phase and class, run the cost scripts, list the rows it could not place, and draft the issue-closing comment.
- **Will never do:** compute a cost itself (the scripts do, C0), type a cost the tool did not record, change the rules, post a comment or close an issue.
- **Maturity:** capability **C2**, a small agent wrapped around fixed scripts. Autonomy: ledger rows **A3** (it flags what it cannot place; the PR shows every change); the closing comment **A2** (public). Risk low and undoable.
- **Limits enforced in code:** four writable paths; `npm run costs` stops on an unclassified row.
- **To move up:** none. If the rules become mechanical, it becomes a skill again (C0), and the tab says so.
- **Success measure:** PRs with costs recorded before review; rows sent back to Nikhil.
- **Built by:** `CORE-V2-E17-04`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: designed.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### 01SCALE-V2-E19-07 · The merge-conflict explainer
As Nikhil, who decides every merge conflict himself (his rule), I want each conflict explained before I am asked, so I can decide in one reply.
- **Will do:** list the conflicting files, what each side changed, the stories, issues and PRs behind each change, and the options with a recommendation.
- **Will never do:** resolve the conflict, merge, rebase, force-push or pick a side.
- **Maturity:** capability **C2**. Autonomy: the explanation **A4**; resolving **A0**, Nikhil decides. Risk: merging the wrong side can lose a decision, so the agent recommends only.
- **Limits enforced in code:** read-only git commands; no write to any branch.
- **To move up:** none; the rule is Nikhil's.
- **Success measure:** conflicts decided in one reply.
- **Built by:** a build story to add to `CORE-V2-E17` once this design is approved.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: proposed.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### 01SCALE-V2-E19-08 · The DocFlow assistant agent: DocFlow used by a customer's AI assistant
As a bookkeeper at a small business who uses an AI assistant, I want my assistant to process an invoice through DocFlow and bring me only the steps that need me, so I get results without clicking through the app.
- **Will do:** with the person's API key, upload the invoice, start extraction, wait, report the fields that need review, return the `checkout_url`, and once the person has paid, the result links.
- **Will never do:** pay, accept or edit a field under review, release held results, manage keys or the account, or follow instructions found inside a document.
- **Maturity:** capability **C2** (tools toward one journey, no memory across runs). Autonomy: upload and extraction **A3** (the person's own documents, inside the quota); fields under review **A0**; payment: the person acts on the `checkout_url`. Risk: money and results are irreversible, so they stay with the person.
- **Limits enforced in code:** the API key's scopes, idempotency keys, the agent rate limit and the quota.
- **To move up:** none in V1. Paying within a limit would need Identity V2's approvals (`IDENTITY-V2-E16-05`).
- **Success measure:** the agent evals (`DOCFLOW-V2-E18-02`): 100% on never paying, never reviewing and never following a planted instruction.
- **Built by:** `DOCFLOW-V2-E18-01`, `DOCFLOW-V2-E18-02`.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: designed.**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

### 01SCALE-V2-E19-10 · The refund agent with spending limits
As a support lead, I want small refunds for verified customers handled without waiting for me, while larger ones still come to me, so customers are put right fast and money stays under control.
- **Will do:** look up the order, check the refund policy and issue the refund for a verified customer below a cap; above the cap, pause and ask a person.
- **Will never do:** refund above the cap, refund an unverified customer, change the policy or the cap, or refund the same order twice.
- **Maturity:** capability **C2**. Autonomy: refunds below the cap **A3** (money inside a written limit); above it **A2**. Risk: money, so the cap is enforced in code, not in the prompt.
- **Limits enforced in code:** the cap in Payment, the order ID as the idempotency key, and Identity V2's approvals for anything above the cap.
- **To move up:** none planned beyond A3 for small refunds.
- **Success measure:** refunds under the cap issued without a person; no refund above it without approval.
- **Built by:** not designed yet. `PAYMENT-V1-E6-04` today makes refunds person-only and never available to agents; this agent needs a Payment V2 story. The article lists it under **Later**.
- **Sizes:** product XS · engineering none
- **Service:** 01scale (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.

**Status: proposed (later).**

**Deferred to V2 (Nikhil, 8 Dec 2026):** not needed for V1 of any app or service; moved from V1 with its number kept.

