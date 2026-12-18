# AutoRep V1: decision log

## 2026-11-21 · The agents live inside AutoRep for V1

**Decided by:** Nikhil.

**Options.**
- **In the app (chosen for V1):** the Analyst, Researcher, Writer, Critic, router and Publisher are AutoRep's code.
- **A new agent-orchestration service:** the graph runs in a platform service that apps call.

**Why.** The agents exist to answer reviews; no second app would reuse them today. "Apps are thin" (CLAUDE.md) says logic belongs in a service when a second app could use it, and that is not yet true here. Building a service now would be building for a need we do not have.

**Cost accepted.** AutoRep is a thicker app than DocFlow. The rule is bent on purpose, and recorded in ARCHITECTURE.md §13.

**Future.** When a second app needs agents, the shared parts (the run loop, the trace, the policy checks) move into a service.

## 2026-11-21 · Google Business Profile code lives in AutoRep

**Decided by:** Nikhil.

**Why.** Reading reviews and posting replies is AutoRep's business, not the platform's. The code sits behind a `ReviewSource` interface (list reviews, post a reply) with a demo implementation, so the agents never depend on Google directly.

**Future.** Only the generic part, an OAuth connection to an outside account and its tokens, could become a platform service, once a second app needs to connect outside accounts.

## 2026-11-21 · No vector database in V1

**Decided by:** Nikhil.

**Why.** A business profile fits in the prompt, and outside facts come from Claude's web search, with citations. A vector database would add a store, embeddings and a second provider for no gain in V1. It is listed for AutoRep V2.

## 2026-11-21 · Python LangGraph on AWS Lambda

**Decided by:** Nikhil.

**Options.**
- **Python LangGraph on AWS Lambda (chosen).**
- **TypeScript on Vercel, like the other services.**

**Why.** V1's goal is to showcase multi-agent orchestration with tool use in LangGraph: parallel agents, a tool loop, a reflection loop and `interrupt()` with a Postgres checkpointer. A run can take minutes and wait days for approval, which fits Lambda and a checkpointer better than a short Vercel function. Extraction already moves to Python on Lambda in MVP2, so the platform gains one Python pattern, not two.

**Cost accepted.** The service template (`packages/service-kit`) is TypeScript. Until a Python template exists, AutoRep reproduces its behaviour (token checks, errors, logging, audit) with libraries chosen in `AUTOREP-V1-E1-01`.

**Consequences.** The checkpoints live in Neon, in the `autorep` schema. AutoRep's Architecture & System Design section records this (`AUTOREP-V1-E1-02`).

## 2026-11-21 · Demo mode with recorded reviews; LangSmith off

**Decided by:** Nikhil.

**Why demo mode.** Google approves access to the Business Profile API project by project, and a reply can only be posted by an account that manages the business. A visitor has neither, so demo mode runs AutoRep on recorded reviews; the real API is behind a flag. The recorded reviews are written for the demo, not copied from Google, because they are committed to a public repository (CLAUDE.md: test data is synthetic or public with a clear licence).

**Why LangSmith is off.** Traces would send review text and drafts to a third party. Traces stay in AutoRep's own database (Nikhil's privacy rule).

## 2026-11-21 · AutoRep has its own budget, the same size as DocFlow's

**Decided by:** Nikhil.

**Why.** Each app counts its own Claude spend for now: $5 a month on Opus 5.5, then $5 on Haiku 5.5. With DocFlow and AutoRep, the most Claude can cost is $20 a month, and the Anthropic workspace limit is set to $20. Moving the counting into one platform component is `CORE-V2-E15-02`.

## 2026-11-21 · AutoRep keeps orchestration; the move to events waits for a shared consumer

**Decided by:** Nikhil, on PR #112 ("keep it simple for now").

**Context.** On #13 (`docs/01scale/v1/DECISIONS.md`, ARCHITECTURE.md §12.6), the second app on the platform was named as the trigger to move from orchestration to an event-driven architecture. AutoRep is the second app.

**Options.**
- **Keep orchestration (chosen):** AutoRep, like DocFlow, calls the services in order and receives only the events about work it started.
- **Move to a broker now:** services publish to a broker and apps subscribe.

**Why.** AutoRep consumes no other app's events, and no service event except `identity.user.deleted`, which already goes to everyone. Nothing in V1 needs a broker, so adding one would be cost without a consumer.

**New trigger.** The move to events happens when two apps consume the same events, not when a second app exists. ARCHITECTURE.md §12.6 and §13 say so.

## 2026-11-21 · Answers on PR #112

**Decided by:** Nikhil ("sounds good" to the proposals):
- Human Review is reused as designed; `AUTOREP-V1-E3-02` checks its task screen without a document when picked up.
- Delivery gains the `reply_needs_approval` template first, as the provider's change (`AUTOREP-V1-E3-03`).
- `AUTOREP-V1-E1-01` chooses the Python libraries until a Python service template exists.
- Services V2 stays in the Products menu, for the MVP2 platform modules.

## 2026-12-10 · Only 5★ replies publish on their own (`01SCALE-V1-E19-09`)

**Decided by:** Nikhil, on PR #393: "agent replies for 5 stars, less than that comes to human review."

**Options.**
- **Keep 4★ and above (the earlier rule):** more replies go out without the owner, but a 4★ review often carries a mild complaint that a generic thank-you misses.
- **Approve every reply at first (the article's default):** the safest, but it shows no autonomy in V1.
- **5★ only (chosen):** a clean 5★ review is the lowest-risk reply there is, so the agent publishes it on its own (A3); everything below 5★ waits for the owner (A2).

**Unchanged.** A risk flag from the Analyst, or a draft that still fails after 2 revisions, sends even a 5★ reply to the owner.

## 2026-12-18 · AutoRep is an agentic workflow, not a team of agents (`AUTOREP-V1-E1-06`)

**Decided by:** Nikhil, on 18 Dec 2026, when the agent register (`01SCALE-V1-E19-01`) found AutoRep's documents calling it multi-agent.

**Options.**
- **Correct the wording (chosen):** call AutoRep what its stories design, a fixed LangGraph graph of model steps with one tool-using agent, the Researcher. It shows the same LangGraph work (parallel steps, a tool loop, a critic loop, routing, `interrupt()` with checkpoints), described by the article's own definition.
- **Make it truly multi-agent:** for example, a supervisor model that chooses which step runs next. A design change that, by the article's own argument, usually costs more tokens for no better result.
- **Keep "multi-agent":** the loose way many LangGraph users name every model step. It contradicts the article, which calls multi-agent an architecture choice, not a level, and warns against agent washing.

**Why.** A hiring manager reading both the article and AutoRep should find one definition. The design does not change. The 21 Nov 2026 entries above keep their original words: they are the record of what was decided then.
