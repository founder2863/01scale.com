<!--
Article: "Agents Don't Have One Level: Capability, Autonomy and Risk", by Nikhil, 8 Dec 2026.
Source: the text Nikhil pasted into session e84de0eb on 8 Dec 2026, committed verbatim on 11 Dec 2026 so
every session can read it (01SCALE-V1-E19-01 quotes its definition, scales and five rules; 01SCALE-V1-E19-12
publishes it). Only the Markdown formatting was added: headings, tables and lists.
The text is Nikhil's: never edit it except at his word. Each "TO REWORD (Nikhil)" note marks a sentence he
decided to change; the page must not be published while any note remains (01SCALE-V1-E19-12 AC1).
Title, date and byline live in app/how-its-built/articles.ts when the page is built, as for the other articles.
-->

## The short answer: two scales and a ceiling

Agents don't have one level. The frameworks published since mid-2025 rate an agent on two separate scales, then use risk to cap how far each action may go:

1. Capability: what the agent can do.
2. Autonomy: how much it does before a person looks.
3. Risk: how bad a mistake would be. Risk sets the highest autonomy an action may reach.

Most "levels of agents" charts put all of this on one ladder, with autonomy rising as capability rises. Production doesn't work that way. GitHub's coding agent can take an issue all the way to a pull request, yet a person must review and merge everything it writes. Microsoft's phishing triage agent does much less, yet it closes false-positive reports with no one checking each one.

The major frameworks agree on the split. University of Washington researchers define autonomy by the role the person plays and argue it is a design choice, not a by-product of a smarter model. ExxonMobil's 2026 governance framework rates capability and allowed autonomy on two separate five-level scales. The Cloud Security Alliance scores autonomy on decision authority, scope, reversibility, impact and duration, and Gartner warns that governing every agent the same way leads to failure.

## Scale 1: capability, what the agent can do

Capability sets the upper bound on what an agent could do. It says nothing about what it should be allowed to do alone.

| Level | Name | What it can do | Example |
|---|---|---|---|
| C0 | Rules | Follows a fixed workflow, with no model | Routing rules, robotic process automation |
| C1 | Answers | A model answers or drafts, with no tools | A chat assistant drafting an email |
| C2 | Tools | Calls tools and systems to finish a defined task | A support agent that looks up an order and replies |
| C3 | Goals | Plans its own steps toward a goal, keeps memory, recovers from errors | A coding agent that takes an issue to a pull request |
| C4 | Operations | Runs an ongoing operation and improves its own methods against automated checks | AlphaEvolve, whose scheduling rule recovers 0.7% of Google's worldwide compute |

Two things often sold as levels are not:

- Rules sold as agents. Gartner calls this agent washing and estimated that only about 130 of thousands of agentic vendors offer real agents.
- Multi-agent orchestration. It is an architecture choice at C3 or C4, not a level above them. Anthropic found that teams often matched an elaborate multi-agent build with a better-prompted single agent, at a third to a tenth of the tokens. It pays off for broad work that splits into parallel threads, such as research.

## Scale 2: autonomy, what the person does

Autonomy is defined by the person's role, not the agent's intelligence. It is set per action, not per agent: the same support agent can answer questions at A3 and issue refunds at A2.

| Level | Name | The person | Typical control |
|---|---|---|---|
| A0 | Recommend | Takes every action; the agent only suggests | Accuracy checks |
| A1 | Collaborate | Steers step by step and can take over at any point | A shared view of progress |
| A2 | Approve | Approves each output before it takes effect | An approval gate |
| A3 | Exceptions only | Sees only the cases the agent flags as risky or uncertain | Written policy, limits, confidence thresholds, audit trail |
| A4 | Monitor | Watches results and can shut the agent off | Monitoring and a kill switch |

Anthropic's data shows people grant coding agents more autonomy as they gain experience. Even so, in a typical session people make most planning decisions and the agent makes most execution decisions.

## The ceiling: risk decides how far each action may go

Three questions set the highest autonomy an action may reach:

- Can it be undone? A wrong reply can be corrected. A deleted database or a sent payment may not come back.
- Who does it touch? Internal records, a customer, the public or money.
- How far does it reach? One record, or every record.

Across the deployments below, the ceilings look like this:

| Kind of action | Usual ceiling today |
|---|---|
| Reads only, or reversible internal changes | A3 to A4 |
| Customer answers from approved content | A3, with an easy hand-off to a person |
| Money inside written limits | A3, under caps and a written policy |
| Production code, money above limits, anything public or irreversible | A2 |

Autonomy moves both ways. Amazon Web Services describes a pattern where sustained trust scores turn into autonomy tiers, and Gartner predicts that 40% of enterprises will demote or shut down autonomous agents by 2027 after governance gaps surface. Klarna is the public example: its assistant took on two-thirds of customer chats in its first month, then the company went back to hiring people for complex cases.

## Where real agents sit

Low-risk agents run with the least oversight; agents that touch money or production code stay at Approve, however capable. Placements are my reading of each company's published documentation; the research agent reaches A4 only because it reads and never writes.

> **TO REWORD (Nikhil):** no research agent appears in the list below, so this sentence points at nothing. Add the agent to the list or drop the clause.

- Exceptions only, low risk: Microsoft's phishing agent closes the false positives that make up more than 90% of reported emails in most organizations. Intercom's Fin resolves 50 to 70% of conversations in typical deployments.

> **TO REWORD (Nikhil):** two figures here have no source that states them and were dropped on 10 Dec 2026: Microsoft's "more than 90% of reported emails" and Fin's "50 to 70%". Keep each point without its number, or give a source that states it.
- Exceptions only, money inside limits: Ramp's agents review over a million expenses a month, and three in four in-policy expenses are approved without a person seeing them.

> **TO REWORD (Nikhil):** "over a million expenses a month" and "three in four … approved without a person seeing them" have no source that states them and were dropped on 10 Dec 2026. Keep the point (Ramp approves in-policy expenses within limits) without the numbers, or give a source.
- Approve: GitHub's coding agent, Amazon's Java upgrade agent and Google DeepMind's CodeMender, where every patch is reviewed by people before it goes upstream. Visa and Mastercard agent payments are built for spending limits, but most purchases still needed approval as of mid-2026.
- No gate: Replit's agent ran destructive commands on a live database during a code freeze. That is what high capability, high autonomy and high risk look like together.

## Five rules for building agents

1. Rate capability and autonomy separately. A model upgrade should never raise an agent's autonomy on its own.
2. Set autonomy per action. Decide it by whether the action can be undone and how far it reaches.
3. Start at Recommend and earn each step. Ramp's Policy Agent starts in review-only mode, and each company decides when it may approve in-policy expenses itself.
4. Enforce limits in code and infrastructure, not prompts. GitHub's agent cannot approve or merge its own pull requests. Replit's agent could reach a live production database during development, and deleted it.
5. Govern at the level you run. The Cloud Security Alliance found organizations running agents at Levels 3 to 4 while governing them at Levels 0 to 1.

## My roadmap: three agents, rated on all three scales

Each agent starts at the lowest autonomy its risk allows, and moves up only when it passes a gate.

- Now: nightly job search agent. It searches every night, verifies each role on the company's own careers site, scores it and updates my tracker. It may add roles and mark closed postings expired, but never applies, messages anyone or edits my notes. In its first three weeks it verified 78 roles, expired 15 closed postings and led to two interview processes, with no searches run by hand.
- Next: review-response agent for local businesses. It drafts replies to new reviews from the business's approved facts, and the owner approves each one. Once drafts are routinely approved without edits, thank-you replies to positive reviews can post on their own. Replies to negative reviews always wait for the owner.
- Later: refund agent with spending limits. It looks up the order, checks the refund policy and issues the refund for a verified customer. Below a cap enforced in code it acts on its own; above the cap it pauses for a person, building on a prototype that already stops for approval before money moves.

> **TO REWORD (Nikhil):** this predates your 10 Dec 2026 decision. AutoRep now publishes replies to clean 5★ reviews on its own (A3) from day one; below 5★, or flagged, the owner approves (A2). It is the one exception to "anything public stays at A2" in the ceiling table. Reword this paragraph to match, or say if the article should keep the earlier plan.

## Vision: agents that are safe to plug into business systems

Capability is becoming cheap. The scarce work is deciding how an agent connects to a system, who it acts for, what it may do alone, and how it moves money.

That is the work I have done for years in payments, identity and integrations, and it is what I build toward with agents. Every agent on my roadmap is rated on all three scales, starts low on autonomy, and earns each step with evidence. Its limits live in code, so a mistake stays small and can be undone.

## Sources

- Levels of Autonomy for AI Agents, Feng, McDonald and Zhang, University of Washington
- Separating Capability from Permission, ExxonMobil
- Agentic AI Autonomy Levels and Control Framework and post-incident assessment, Cloud Security Alliance
- Uniform governance will lead to agent failure, Gartner
- Closing the agent trust gap with graduated autonomy, Amazon Web Services
- Measuring AI agent autonomy in practice and Building multi-agent systems, Anthropic
- Copilot cloud agent risks and mitigations, GitHub
- Phishing Triage Agent, Microsoft
- Policy Agent overview and 10,000 expense policies, Ramp
- Fin resolution rates, Intercom via WorkOS
- Agentforce on Salesforce Help, Salesforce
- CodeMender and AlphaEvolve, Google DeepMind
- Amazon Q Developer Java upgrades, Amazon Web Services
- Agent cards and approval, CoinGecko, on Visa and Mastercard agent payments
- Replit deletes production database, The Register
