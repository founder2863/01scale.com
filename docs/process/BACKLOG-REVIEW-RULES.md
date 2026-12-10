# Backlog review rules: shared by the epic and story reviewers

The `epic-reviewer` and `story-reviewer` agents (`.claude/agents/`) and the `review-backlog` skill read this file first. It is the one standard every epic and story is checked against, so the reviewers do not drift apart (story `CORE-V1-E0-61`).

## What the review is for

A good epic or story says **what** is wanted, **why**, and **for whom**, and how we will **know it is done**. It leaves the **how** to the people building it. The review checks exactly that, against common industry practice: the user story format ("As a … I want … so that …"), the INVEST criteria, testable acceptance criteria (Given/When/Then where it fits) and a clear definition of ready.

## What is out of scope

In this repository each story also carries a **Service**, an **API design**, a **Database design** and its **Sizes** (`CLAUDE.md`, "Design lives in the story"; `CORE-V1-E8-18`). Those sections are the design, on purpose. The reviewers do not flag them as "too much how", and do not review their technical content: that is `review-architecture`'s job. They check only that the sections are present.

The reviewers judge the writing, not the decisions. A scope Nikhil chose is not a finding. A missing reason for it is.

## Epic checklist

| # | Check | Passes when |
|---|---|---|
| E1 | **What** | A goal in one or two sentences, saying what changes for the user or the business. |
| E2 | **Why** | The problem or opportunity, and why now. |
| E3 | **Who** | The primary persona (and secondary, if any), named the same way as in the product's PRD. |
| E4 | **Scope** | What is in and what is out, including what is left for a later version. |
| E5 | **Success** | How we will know it worked: a metric, a target or an observable outcome. |
| E6 | **Stories add up** | The stories together deliver the goal: no gap (part of the goal no story covers), no overlap (two stories doing the same thing), nothing outside the scope. |
| E7 | **Story 00** | The epic has its "PRD and epic" story (`CORE-V1-E0-55`). |
| E8 | **Not too much how** | Goal and scope describe outcomes, not implementation (no libraries, tables or endpoints in the goal). |

## Story checklist

| # | Check | Passes when |
|---|---|---|
| S1 | **Persona** | A real role who gets the value ("a new user", "a reviewer", "an agent acting for a user", "the owner"), not "the system" or "a developer" unless the story really serves one. |
| S2 | **What** | One capability, stated as what the persona can do or see. |
| S3 | **Why** | A "so that" with a real benefit, not a restatement of the what. |
| S4 | **Acceptance criteria** | Each one can be tested with a yes or no answer; Given/When/Then where behaviour is described; no vague words ("fast", "easy", "user-friendly", "properly", "etc."); numbers where a limit matters. |
| S5 | **Unhappy paths** | At least the main failure or edge case is covered (wrong input, no permission, the other service is down, empty state), where the story has one. |
| S6 | **INVEST** | Independent (or its dependency is named), Negotiable, Valuable, Estimable, Small (fits the sizes; an L story says why it is not split), Testable. |
| S7 | **Ready** | Service, API design, Database design and Sizes are present (content not reviewed), and open questions are written down, not hidden. |
| S8 | **Not too much how** | The user story and ACs say what must be true, not how to build it. Flag a component name, library, file path or code detail in an AC **unless** it is the thing being delivered (a story whose output is a script, a skill or a document may name it). |

A story with no "As a …" line is not automatically a failure: an infrastructure or design story may open differently. It must still say who benefits and why. If it doesn't, the story fails S1 and S3.

## Ratings

- **Pass**: meets the check.
- **Needs work**: there, but weak (a vague "so that", an AC that is hard to test).
- **Missing**: not there at all.
- **N/A**: does not apply, with the reason in a few words.

Each story and epic gets an overall verdict: **Ready** (no Missing, at most one Needs work), **Nearly ready** (no Missing in S1 to S4 or E1 to E3) or **Not ready**.

## Rules that are easy to get wrong

1. **Quote, then propose.** Every finding quotes the words it is about (or says what is missing) and gives a concrete rewrite. "Make the AC testable" is not a proposal. The rewritten AC is.
2. **Do not invent requirements.** A rewrite makes what is already meant clearer; it does not add scope. If the intent is unclear, write "Question for Nikhil" with the options.
3. **Respect the house style.** Plain language, present tense, Nikhil's decisions in the first person ("I chose"). Story IDs and the two-size line stay as they are.
4. **Done stories are reviewed too, but labelled.** A finding on a built story is a lesson for the next one, not a request to rewrite history.
5. **Report only.** Reviewers never edit epics files or issues. Fixes are a separate change Nikhil approves.
6. **User data stays private.** Never copy issue comments or anything from a real user into a report.

## Output

Every review follows this shape:

```
# Backlog review: <scope> (<date>)

## Summary
| Item | Verdict | Missing | Needs work |
...one row per epic and story...

## Epic <ID> · <title>
| Check | Rating | Finding | Proposal |

## <Story ID> · <title>
| Check | Rating | Finding | Proposal |
(only checks rated Needs work or Missing; "All checks pass" otherwise)

## Patterns
The two or three problems that repeat across stories, with how to avoid them next time.

## Questions for Nikhil
```

Saved reports go in `docs/process/backlog-reviews/<date>-<scope>.md`.
