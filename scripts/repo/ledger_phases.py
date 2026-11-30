"""One-off (CORE-V1-E8-18, PR 3a, 30 Nov 2026): tag every past token-ledger request with its phase.

Kept as the record of how the 333 past requests were tagged. Never re-run it: new requests are
tagged by hand when they are recorded (the record-token-costs skill), and later re-tags are edits
to the ledger, named in their PR.

The rules (story AC2 and AC6, Nikhil, 27 to 30 Nov 2026):
- product: everything up to ready to develop. Requirements, stories and acceptance criteria,
  questions, proposals and recommendations, decisions, plans, estimates and roadmaps, articles
  and other non-technical writing, UX, and the technical design (API spec, data model, schema,
  architecture, sequence diagrams, architecture review).
- engineering: the build, tests and release. Code, site pages and tabs, scripts and generators,
  components, cloud and tool set-up.
- mixed: a request that did both, split evenly (productShare 0.5), with what each part was in
  its phaseNote.
- Rework counts to the phase that does it: a fix or change to a built page or script is
  engineering rework, even when a requirement changed; a change to a story, design or plan is
  product rework.
- Pre-requisites (kind scaffolding) keep their classification by subject from
  docs/process/token-classes.json as it stood before this PR (its 'stories', 'requests' and
  'prerequisiteDefaults', removed by the same PR): 1 is product, 0 engineering, anything between
  is mixed with that share.

Each story area has a default phase; the requests below it override it one by one, from their
summaries.
"""
import json

LEDGER = "docs/process/token-ledger.json"
CLASSES = "docs/process/token-classes.json"

P, E, M = "product", "engineering", "mixed"

# Story areas whose requests are product by default: design, stories, decisions, plans, articles.
PRODUCT_AREAS = {
    "DESIGN-ALL", "ARCH", "ARCH-REVIEW", "DECISIONS-1117", "IDENTITY-V1-E1", "IDENTITY-V1-E1-05",
    "UPLOAD-V1-E2", "EXTRACTION-V1-E3", "EXTRACTION-V1-E3-06", "EXTRACTION-V1-E3-08-E5-05",
    "EXTRACTION-V1-E3-09", "REVIEW-V1-E4", "DOCFLOW-V1-E5", "PAYMENT-V1-E6", "DELIVERY-V1-E7",
    "SERVICEKIT-V1-E0-07", "01SCALE-V1-E0-14-16", "01SCALE-V1-E0-18-21", "01SCALE-V1-E0-22-30",
    "01SCALE-V1-E0-56", "APPS-AUTOREP", "MVP2-STORIES", "CORE-V1-E8", "CORE-V1-E8-18",
    "CORE-V1-E0-44", "CORE-V1-E0-57", "CORE-V1-E8-12",
}
# Every other story area is engineering by default: site code, components, scripts, set-up.

# Requests whose phase differs from their area's default, read from their summaries, with why.
OVERRIDES = {
    # 01scale site stories: questions, proposals and story writing are product.
    "fdd431bb#36": (P, "product name: keep the alternative name (a decision)"),
    "fdd431bb#95": (P, "write the token yield dashboard story"),
    "fdd431bb#143": (P, "confirm Market Outlook stays first"),
    "fdd431bb#138": (M, "record the Claude budget (product), build the Costs tab (engineering)"),
    "fdd431bb#153": (M, "rename a module (engineering), add the AutoRep module page story (product)"),
    "fdd431bb#163": (P, "propose layouts and questions for the home sections"),
    "fdd431bb#164": (P, "read the résumés for conflicts and ask questions"),
    "fdd431bb#167": (M, "shorten the degree (content), try to fetch logos (engineering)"),
    "fdd431bb#179": (P, "recommend rewrites of the snapshot cards (copy)"),
    "fdd431bb#180": (P, "revise one snapshot card (copy)"),
    "fdd431bb#196": (M, "write and build the total tokens tile"),
    "fdd431bb#198": (P, "propose names and a format for a lessons tab"),
    "fdd431bb#199": (M, "write and build the Expensive Mistakes tab and four articles"),
    "fdd431bb#201": (P, "ask questions on adding a published article"),
    "fdd431bb#202": (P, "recommend the lowest-cost way to add the article"),
    "cd3f30e4#193": (M, "story, issue and article page"),
    "cd3f30e4#194": (M, "article text, restructured page"),
    "cd3f30e4#195": (P, "the rest of the article text, wording fixes"),
    "fdd431bb#203": (P, "propose a side menu for app pages"),
    "fdd431bb#205": (M, "write and build the app side menu"),
    "fdd431bb#206": (P, "propose a phone section menu"),
    "fdd431bb#207": (M, "write and build the Sections button"),
    "ba2ff2e6#1": (P, "write stories E0-50 and E0-51"),
    "ba2ff2e6#2": (P, "write stories E0-50 and E0-51 (after the split)"),
    "ab8f0638#1": (M, "write story E0-53 and build the switch"),
    "c5c5ca89#1": (P, "product planning: order the open stories"),
    "c5c5ca89#2": (P, "commit the roadmap document, write story E0-54"),
    "c5c5ca89#4": (M, "plan change (wave 0) and the timeline view"),
    "c5c5ca89#5": (M, "plan change (business steps) and new columns and lanes"),
    "c5c5ca89#6": (P, "plan change: documentation within a month"),
    "c5c5ca89#7": (M, "team plan and dependencies (product), scheduler and view (engineering)"),
    "3837e261#11": (E, "total tokens in the article's cost line (code)"),
    "310b4d6f#18": (M, "collapsible sections (engineering), story and decisions comment (product)"),
    # Architecture: the documents are product, the site page is engineering.
    "fdd431bb#27": (E, "split the pull request; Architecture page on the site"),
    "fdd431bb#177": (P, "ask for the missing reference image"),
    # Skills and cost tooling: recommendations and wording are product.
    "fdd431bb#44": (P, "how to showcase skills and agents: recommendation"),
    "fdd431bb#45": (P, "one skill per design document: recommendation"),
    "fdd431bb#46": (M, "build the design skills, story and How It's Built page"),
    "fdd431bb#72": (P, "cost baseline wording"),
    # Naming (CORE-V1-E0-44, CORE-V1-E0-57): decided as product, built by script.
    "3837e261#4": (M, "rename by script, fix generators, draft three PRDs"),
    "3837e261#9": (M, "rename by script, folders, PRD drafts"),
    "fdd431bb#182": (M, "write the E8 epic (product), build the tab rename and split (engineering)"),
    # Roadmaps (CORE-V1-E8-12 to E8-15): the plan is product, the generator and view engineering.
    "c5c5ca89#12": (E, "freeze the roadmap as v1: folder, script, data and view"),
    "c5c5ca89#13": (M, "epic E9 stories and roadmap v3"),
    "c5c5ca89#14": (M, "six business readiness epics and roadmap v4"),
    "c5c5ca89#16": (M, "second product manager, PM stories and roadmap v5"),
    "c5c5ca89#20": (M, "PM work two sprints ahead and roadmap v6"),
    "c5c5ca89#26": (M, "product management and cost tooling planned and priced, tab changes"),
    # Token Costs by side (CORE-V1-E8-16): the review answers were product.
    "bca467e6#1": (M, "classification rules (product), split in the script and tab (engineering)"),
    "bca467e6#2": (P, "weigh in on a table by epic, no build"),
    "bca467e6#3": (P, "answer whether pre-requisite work has stories; plan the table"),
    # Two phases (CORE-V1-E8-18): roadmap v7 and the cost scripts were built.
    "310b4d6f#13": (M, "PR 2b: roadmap v7 plan (product), script, model and view (engineering)"),
    "310b4d6f#14": (E, "PR 2c: human cost and Total Cost scripts on two sizes"),
    # Site set-up questions.
    "fdd431bb#12": (P, "theme: questions about the brand colour"),
}


def phase_of_share(share):
    return P if share == 1 else E if share == 0 else M


def main():
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    classes = json.load(open(CLASSES, encoding="utf-8"))
    used = set()
    for r in ledger["requests"]:
        key = f"{r['session']}#{r['n']}"
        if r["kind"] == "scaffolding":
            entry = classes["requests"].get(key) or classes["prerequisiteDefaults"][r["area"]]
            share = entry["product"]
        else:
            phase, note = OVERRIDES.get(key) or (P if r["area"] in PRODUCT_AREAS else E, None)
            if key in OVERRIDES:
                used.add(key)
            share = {P: 1, E: 0, M: 0.5}[phase]
        r["phase"] = phase_of_share(share)
        if r["phase"] == M:
            r["productShare"] = share
            r["phaseNote"] = note or "pre-requisite shared by subject"
    missing = set(OVERRIDES) - used
    if missing:
        raise SystemExit(f"overrides that match no story request: {sorted(missing)}")
    with open(LEDGER, "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    main()
