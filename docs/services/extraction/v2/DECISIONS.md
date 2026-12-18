# LLM Extraction V2: decision log

## 2026-12-18 · The batch pipeline is a workflow, not an orchestrator (`EXTRACTION-V2-E9-05`)

**Decided by:** Nikhil, on 18 Dec 2026, when the agent register (`01SCALE-V1-E19-01`) listed "orchestrator" in DocFlow V2 and `EXTRACTION-V2-E9-02` as agent words for a workflow.

**Options.**
- **Correct the wording (chosen):** call it a batch pipeline, a fixed LangGraph graph (plan, extract fanned out per document, validate, judge, aggregate) in which no model chooses the next step.
- **Keep "orchestrator":** a common name for a workflow engine, and not wrong in itself. Next to AutoRep's corrected wording and the article, though, it reads as a model that orchestrates, which the design does not have.

**Why.** One definition across the article, the register and the designs, as for AutoRep (`AUTOREP-V1-E1-06`). The design does not change. "Orchestration" where an app calls services in order (`ARCHITECTURE.md` §12) keeps its name: it is about services, not models.

**Also renamed, at Nikhil's word the same day:** Extraction's V2 step on its evolution path, from "Orchestration" to "Batch pipeline", in `ARCHITECTURE.md`, `README.md` and the site, so the version label matches the story.
