# Agents: what an agent is, how mature it is, and every use of a model here

Story `01SCALE-V1-E19-01` (issue #401), epic `01SCALE-V1-E19`. The source is Nikhil's article *Agents Don't Have One Level: Capability, Autonomy and Risk* (8 Dec 2026), [`content/articles/agents-dont-have-one-level.md`](../../../content/articles/agents-dont-have-one-level.md). Every block marked as a quote is the article's text, word for word; nothing in it is paraphrased. The Agents tab on How It's Built (`01SCALE-V1-E19-12`) is generated from this file and the agents' design stories.

**Contents:** 1. What an agent is · 2. Two scales and a ceiling · 3. Capability · 4. Autonomy · 5. The risk ceiling · 6. What is not a level · 7. Five rules · 8. The agent design story template · 9. The register · 10. Sources

## 1. What an agent is

Built from epic `01SCALE-V1-E19` ("What an agent is", `docs/01scale/v1/EPICS.md`); the table is this document's layout of it.

| Term | What it is |
|---|---|
| **Agent** | A model running in a loop toward a goal. It decides its own next step, acts through tools and decides when it is done. |
| **Workflow** | A fixed sequence of steps decided in advance. A fixed workflow is not an agent, even when a model sits inside it. |
| **Tool** | Something an agent calls to act or to read. A script is a tool. |
| **Playbook** | Written steps an agent follows. A skill is a playbook. |

So a single model call checked against a schema is not an agent, and neither is a graph whose order of steps is fixed in code. One step inside such a graph can be an agent, if that step chooses its own tools in a loop and decides when it is done.

## 2. Two scales and a ceiling

> Agents don't have one level. The frameworks published since mid-2025 rate an agent on two separate scales, then use risk to cap how far each action may go:
>
> 1. Capability: what the agent can do.
> 2. Autonomy: how much it does before a person looks.
> 3. Risk: how bad a mistake would be. Risk sets the highest autonomy an action may reach.

## 3. Capability: what the agent can do

> Capability sets the upper bound on what an agent could do. It says nothing about what it should be allowed to do alone.

> | Level | Name | What it can do | Example |
> |---|---|---|---|
> | C0 | Rules | Follows a fixed workflow, with no model | Routing rules, robotic process automation |
> | C1 | Answers | A model answers or drafts, with no tools | A chat assistant drafting an email |
> | C2 | Tools | Calls tools and systems to finish a defined task | A support agent that looks up an order and replies |
> | C3 | Goals | Plans its own steps toward a goal, keeps memory, recovers from errors | A coding agent that takes an issue to a pull request |
> | C4 | Operations | Runs an ongoing operation and improves its own methods against automated checks | AlphaEvolve, whose scheduling rule recovers 0.7% of Google's worldwide compute |

## 4. Autonomy: what the person does

> Autonomy is defined by the person's role, not the agent's intelligence. It is set per action, not per agent: the same support agent can answer questions at A3 and issue refunds at A2.

> | Level | Name | The person | Typical control |
> |---|---|---|---|
> | A0 | Recommend | Takes every action; the agent only suggests | Accuracy checks |
> | A1 | Collaborate | Steers step by step and can take over at any point | A shared view of progress |
> | A2 | Approve | Approves each output before it takes effect | An approval gate |
> | A3 | Exceptions only | Sees only the cases the agent flags as risky or uncertain | Written policy, limits, confidence thresholds, audit trail |
> | A4 | Monitor | Watches results and can shut the agent off | Monitoring and a kill switch |

In this repository, autonomy is written for each action an agent takes, in its design story's **Maturity** line, never once for the whole agent.

## 5. The ceiling: risk decides how far each action may go

> Three questions set the highest autonomy an action may reach:
>
> - Can it be undone? A wrong reply can be corrected. A deleted database or a sent payment may not come back.
> - Who does it touch? Internal records, a customer, the public or money.
> - How far does it reach? One record, or every record.

> | Kind of action | Usual ceiling today |
> |---|---|
> | Reads only, or reversible internal changes | A3 to A4 |
> | Customer answers from approved content | A3, with an easy hand-off to a person |
> | Money inside written limits | A3, under caps and a written policy |
> | Production code, money above limits, anything public or irreversible | A2 |

**One exception here, by Nikhil's decision on 10 Dec 2026:** AutoRep's reply to a 5★ review with no risk flag is public, yet it posts on its own at A3. Every other reply waits for the owner (A2), and replies to negative reviews always do (`docs/apps/autorep/v1/DECISIONS.md`; `AUTOREP-V1-E3-05`).

## 6. What is not a level: agent washing and multi-agent

> Two things often sold as levels are not:
>
> - Rules sold as agents. Gartner calls this agent washing and estimated that only about 130 of thousands of agentic vendors offer real agents.
> - Multi-agent orchestration. It is an architecture choice at C3 or C4, not a level above them. Anthropic found that teams often matched an elaborate multi-agent build with a better-prompted single agent, at a third to a tenth of the tokens. It pays off for broad work that splits into parallel threads, such as research.

## 7. Five rules for building agents

> 1. Rate capability and autonomy separately. A model upgrade should never raise an agent's autonomy on its own.
> 2. Set autonomy per action. Decide it by whether the action can be undone and how far it reaches.
> 3. Start at Recommend and earn each step. Ramp's Policy Agent starts in review-only mode, and each company decides when it may approve in-policy expenses itself.
> 4. Enforce limits in code and infrastructure, not prompts. GitHub's agent cannot approve or merge its own pull requests. Replit's agent could reach a live production database during development, and deleted it.
> 5. Govern at the level you run. The Cloud Security Alliance found organizations running agents at Levels 3 to 4 while governing them at Levels 0 to 1.

How this repository applies them: rule 1 is `CORE-V1-E17-01` AC9 (a model upgrade never raises an agent's autonomy; a raise is its own change, approved by Nikhil); rule 2 is the per-action **Maturity** line in every design story; rule 3 is the **To move up** line; rule 4 is the **Limits enforced in code** line and the charter's deny rules (`CORE-V1-E17-01` AC2 and AC3); rule 5 is the charter itself, epic `CORE-V1-E17`.

## 8. The agent design story template

Every agent is its own epic in the product that owns it (Nikhil, 11 Dec 2026; `docs/platform/core/shared/v1/DECISIONS.md`), and its design is story `-01` of that epic. Copy this template; every line is required. Where a line does not apply, say why.

```markdown
### <PRODUCT>-V<N>-E<epic>-01 · Design: <the agent's name>
As <persona>, I want <what the agent does for them>, so <why it matters to them>.
- **Will do:** <the actions it takes, as verbs; the playbook or skill it follows>.
- **Will never do:** <what it must not do, including what is someone else's decision>.
- **Maturity:** capability **C<0-4>** (<one line on why>). Autonomy, per action: <action> **A<0-4>**; <action> **A<0-4>**. Risk: <can it be undone, who does it touch, how far does it reach>, so the ceiling is A<n>.
- **Limits enforced in code:** <tool allow-list, writable paths, caps, deny rules; never only the prompt>.
- **To move up:** <the evidence that would raise an action's autonomy, and who decides; or why it stays>.
- **Success measure:** <what is counted, and against what>.
- **Built by:** `<build story ID>` <or: in use, no build story, and why>.
- **Sizes:** product XS · engineering none
- **Service:** <the owning product> (docs only)
- **API design:** No endpoints.
- **Database design:** No tables.
```

## 9. The register: every use of a model in this repository's designs

Each row is one place a design calls a model, rated on the scales above. **Agent** means it meets the definition in §1; **not an agent** means a model call inside a fixed workflow, or a workflow around model calls. Autonomy is per action; "—" means the step takes no action of its own (its output goes to another step). Ratings of agents come from their design stories; ratings of the rest are this document's, from the stories named. Last checked 18 Dec 2026 against every `EPICS.md` and `PRD.md` in `docs/`.

### Agents that build 01scale (Platform Core)

| Use | Where | Agent? | Capability | Autonomy | Why |
|---|---|---|---|---|---|
| Builder's agent: the Claude Code session that builds 01scale | `CORE-V1-E22-01` | Agent (in use) | C3 | Planning A1; files in its branch A3; code reaching `main` A2 | Plans its own steps toward a story, keeps memory in CLAUDE.md, STATUS.md and notes, and recovers from errors. Production code caps it at A2. |
| Architecture reviewer | `CORE-V1-E18-01`, built by `CORE-V1-E18-02` | Agent (designed) | C2 | Its review file A4; every finding A0 | Uses read tools to finish one defined review and decides when it is done. |
| Epic and story reviewers | `CORE-V1-E20-01`, built by `CORE-V1-E20-02` | Agent (in use) | C2 | Its report A4; every finding and rewrite A0 | Two reviewers in parallel, for independent contexts: an architecture choice, not a higher level (§6). |
| UX reviewer | `CORE-V1-E21-01`, built by `CORE-V1-E21-02` | Agent (in use) | C2 | Its report A4; every gap and fix A0 | Drives a browser and runs commands to finish a defined review. |
| Story conformance reviewer (V2) | `01SCALE-V2-E19-03`, `CORE-V2-E17-03` | Agent (designed, V2) | C2 | Its report A4; its verdict A0; a PR comment A2 | A comment on GitHub is public, so A2. |
| Eval analyst (V2) | `01SCALE-V2-E19-05`, `CORE-V2-E17-05` | Agent (designed, V2) | C2 | Running evals A3; its report A4; any prompt, threshold or dataset change A0 | Spends money inside a written cap, so A3 at most. |
| Cost recorder (V2) | `01SCALE-V2-E19-06`, `CORE-V2-E17-04` | Agent (designed, V2) | C2 | Ledger rows A3; the closing comment A2 | A small agent around fixed scripts; it flags what it cannot place. |
| Merge-conflict explainer (V2) | `01SCALE-V2-E19-07` | Agent (designed, V2) | C2 | The explanation A4; resolving A0 | Merging the wrong side can lose a decision, so it recommends only. |

### Agents outside the repository

| Use | Where | Agent? | Capability | Autonomy | Why |
|---|---|---|---|---|---|
| Nightly job search agent | `01SCALE-V1-E19-11` | Agent (in use, outside this repository) | C2 | Adding roles and marking postings expired A4; applying or messaging: not allowed | Searches, verifies and scores with tools every night; its writes are internal and undoable. |

### Products: DocFlow and its services (V1)

| Use | Where | Agent? | Capability | Autonomy | Why |
|---|---|---|---|---|---|
| Invoice extraction, with OCR when a page has no text and the check for documents that are not invoices | `EXTRACTION-V1-E3-02`, `EXTRACTION-V1-E3-18` | Not an agent | C1 | Fields A3: a person sees only the fields that confidence or the rule checks flag (`EXTRACTION-V1-E3-03`, Human Review) | A single call forced into a schema, by choice: no tools, no loop. The one repair attempt on a schema failure is fixed in code, not chosen by the model. |
| Ask questions about my documents (RAG) | `EXTRACTION-V1-E3-06` | Not an agent | C1 | The answer A4: shown to its owner, changes nothing, and every quote is checked in code | Retrieval is fixed code and runs first; one call answers from the retrieved passages. The embeddings model only turns text into vectors (provider still open). |
| Joint marketing AI agent with partners | `DOCFLOW-V1-E11-03` | Not rated yet | — | — | Called an agent, but it has no design story yet: no persona, will do, will never do or maturity. It is rated when designed with the template in §8. |

### Products: AutoRep (V1)

| Use | Where | Agent? | Capability | Autonomy | Why |
|---|---|---|---|---|---|
| AutoRep as a whole: the review-response agent | `AUTOREP-V1-E3-05` | A fixed workflow with one agent step (the Researcher) | C2 | Replies to 5★ reviews with no risk flag A3; every other reply A2 | The LangGraph graph fixes the order of steps; only the Researcher chooses its own next step. Public replies, so A3 only for the lowest-risk reply (§5). |
| Analyst | `AUTOREP-V1-E2-02` | Not an agent | C1 | — | One call into a schema, retried once by code. |
| Researcher | `AUTOREP-V1-E2-03` | Agent | C2 | — (read-only tools; its facts go to the Writer) | Chooses among four read-only tools in a loop until it has what the reply needs or reaches its call limit. |
| Writer | `AUTOREP-V1-E2-04` | Not an agent | C1 | — | Drafts from the Analyst's points and the Researcher's facts only. |
| Critic and the reflection loop | `AUTOREP-V1-E2-05` | Not an agent | C1, with C0 rules (`check_policy`) | — | The loop back to the Writer, at most 2 times, is fixed in the graph; the Critic does not decide it. |

### Products: DocFlow and its services (V2)

| Use | Where | Agent? | Capability | Autonomy | Why |
|---|---|---|---|---|---|
| Batch pipeline (once called the "orchestrator") | `EXTRACTION-V2-E9-02`; DocFlow V2 PRD §B | Not an agent | C0 workflow with C1 calls inside | Fields as in V1: A3 | Plan, extract, validate, judge and aggregate run in a fixed order, fanned out per document. No model decides the next step. |
| LLM as judge | `EXTRACTION-V2-E10-01` | Not an agent | C1 | Its verdict A3: it only changes which fields a person reviews | One call per batch of fields, with its own prompt and model. |
| Vendor research agent (enrichment) | `EXTRACTION-V2-E11-01` | Agent | C2 | Enrichment values A2: each is accepted or rejected by the person before it reaches the output (`REVIEW-V2-E11-02`) | Searches the web with a tool, from an allow-list of fields, and drops any value without a source. |
| Chat correction agent | `REVIEW-V2-E11-03` | Agent | C2 | Proposed changes A2: nothing changes without Apply; each can be undone | Its only write tools propose changes; it refuses requests outside its scope. |
| DocFlow assistant agent: DocFlow used by a customer's AI assistant | `01SCALE-V2-E19-08`, built by `DOCFLOW-V2-E18-01` | Agent (designed, V2) | C2 | Upload and extraction A3; fields under review A0; payment: the person acts on the `checkout_url` | Tools toward one journey through MCP, with no memory across runs. Money and results stay with the person. |
| Refund agent with spending limits | `01SCALE-V2-E19-10` | Agent (designed, V2) | C2 | Refunds below the cap A3; above it A2 | Money inside a written limit, enforced in code, not in the prompt. |

### Where a document overclaims

These documents described a workflow in agent words. AutoRep's were corrected on 18 Dec 2026 by `AUTOREP-V1-E1-06` (Nikhil chose to correct the wording, not redesign AutoRep; `docs/apps/autorep/v1/DECISIONS.md`), and the "orchestrator" wording the same day by `EXTRACTION-V2-E9-05` (`docs/services/extraction/v2/DECISIONS.md`).

| Document | What it said | What the design shows | Corrected by |
|---|---|---|---|
| AutoRep PRD §1 (`docs/apps/autorep/v1/PRD.md`) | "a team of AI agents analyses it" | A fixed workflow with one agent step, the Researcher (`AUTOREP-V1-E3-05`). | `AUTOREP-V1-E1-06` |
| AutoRep PRD §3 | "multi-agent orchestration with tool use in LangGraph: agents running in parallel" | The same; multi-agent is an architecture choice, not a level (§6), and here only one step is an agent. | `AUTOREP-V1-E1-06` |
| AutoRep epics, Architecture (`docs/apps/autorep/v1/EPICS.md`), epic E2 "The agents", and `ARCHITECTURE.md` §13 | "its own multi-agent graph"; "a team of AI agents" | The same. | `AUTOREP-V1-E1-06` |
| AutoRep's diagram on its product page (`app/products/autorep-diagram.tsx`) | "A multi-agent AI system with LangGraph orchestration" | The same. | `AUTOREP-V1-E1-06` |
| DocFlow V2 PRD §B and `EXTRACTION-V2-E9-02`'s title | "orchestrator" | A C0 workflow with C1 calls inside; no model orchestrates anything. | `EXTRACTION-V2-E9-05` |

## 10. Sources

Every outside figure quoted above, with its source. Figures a company states about its own product are **reported by the vendor**, not independently checked. The links come from `01SCALE-V1-E19-12`'s source list; Nikhil confirms each before the Agents tab publishes them.

| Figure (in §) | Source | Kind |
|---|---|---|
| AlphaEvolve's scheduling rule "recovers 0.7% of Google's worldwide compute" (§3) | Google DeepMind, AlphaEvolve: https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/ | Reported by the vendor |
| "only about 130 of thousands of agentic vendors offer real agents" (§6) | Gartner, agent washing: https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027 | Analyst estimate |
| A better-prompted single agent "at a third to a tenth of the tokens" (§6) | Anthropic, Building multi-agent systems: https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them | Reported by the vendor |
| Organizations "running agents at Levels 3 to 4 while governing them at Levels 0 to 1" (§7, rule 5) | Cloud Security Alliance, post-incident assessment: https://labs.cloudsecurityalliance.org/research/autonomy-levels-framework-update-assessment-v1-csa-styled/ (labelled "Unofficial AI-assisted Research") | Industry body |

The other sources the quoted text names, with no figure: University of Washington (https://arxiv.org/abs/2506.12469), ExxonMobil (https://arxiv.org/abs/2607.23438), the Cloud Security Alliance's framework (https://labs.cloudsecurityalliance.org/research/agentic-ai-autonomy-levels-control-framework-v2-csa-styled/), Gartner on uniform governance (https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure), GitHub (https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations), Microsoft (https://learn.microsoft.com/en-us/defender-xdr/phishing-triage-agent), Anthropic on autonomy (https://www.anthropic.com/research/measuring-agent-autonomy), Ramp's Policy Agent (https://support.ramp.com/policy-agent-overview) and Replit (https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/).
