"""Metrics for DocFlow and every platform service (story 01SCALE-V1-E0-27).

The one place the metrics are written. `npm run site:data` runs this file and writes:
- docs/apps/docflow/v1/METRICS.md and docs/services/<service>/v1/METRICS.md
- app/products/metrics.generated.ts (the Metrics sections on the site)
Never edit a generated file; change this one.

Every metric and target is a proposal until Nikhil approves it (01SCALE-V1-E0-27 AC4).
A target's `source` says where it comes from; "Proposal" means it is in no approved document yet.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATUS = "Drafted by Claude on 1 Dec 2026, awaiting Nikhil's approval (01SCALE-V1-E0-27 AC4)."
PRIVACY = "Every number is an aggregate count or rate across all users; no user's documents, values or personal data are shown (Nikhil's rule)."

# Industry frameworks the metrics follow, checked on 1 Dec 2026.
BASIS = {
    "north-star": {
        "name": "North Star Framework",
        "text": "One metric that best captures the value customers get, plus a few input metrics that drive it.",
        "url": "https://amplitude.com/books/north-star/about-north-star-framework",
    },
    "funnel": {
        "name": "Funnel conversion",
        "text": "The share of people who move from one step of the journey to the next, to find where they drop off.",
        "url": "https://amplitude.com/books/north-star/defining-your-North-Star",
    },
    "idp": {
        "name": "Document-processing accuracy",
        "text": "Field-level precision, recall and F1 against labelled documents, as document-processing products report them.",
        "url": "https://docs.uipath.com/ixp/automation-cloud/latest/user-guide/evaluating-model-performance",
    },
    "stp": {
        "name": "Straight-through processing",
        "text": "How much can skip a person at a guaranteed accuracy, set by the confidence threshold that routes fields to review.",
        "url": "https://arxiv.org/pdf/2609.20110",
    },
    "calibration": {
        "name": "Expected calibration error",
        "text": "The gap between stated confidence and actual accuracy, averaged across confidence bins.",
        "url": "https://arxiv.org/pdf/2311.08298",
    },
    "sre": {
        "name": "SRE golden signals and SLOs",
        "text": "Availability, errors and percentile latency, each with a target (service level objective).",
        "url": "https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html",
    },
}


def m(id, name, definition, target, source, stories):
    return {"id": id, "name": name, "definition": definition, "target": target, "source": source, "stories": stories}


ANALYTICS = "DOCFLOW-V1-E12-07"
MONITORING = "CORE-V1-E0-25"

DOCFLOW = {
    "northStar": {
        "name": "Paid documents delivered per week",
        "definition": "Invoices a person uploaded, reviewed, paid for and received as JSON and CSV, by download or email.",
        "target": "20 in the first two weeks of private beta; 100 in the first month after public launch",
        "source": "Proposal",
        "stories": ["DOCFLOW-V1-E5-13", ANALYTICS],
        "what": "A north-star metric is the one number that best captures the value customers get from the product. If it grows, the product is succeeding; every other metric is an input that explains why it moved.",
        "why": [
            ["It counts value, not activity", "Sign-ups and uploads can grow while the product fails; a paid delivery means the person got what they came for."],
            ["It needs every service to work", "One document counts only if Identity, Upload, Extraction, Review, Payment and Delivery all succeeded, so a drop points to a broken step."],
            ["It includes trust", "People pay only for results they believe, so extraction quality shows up in it."],
            ["It can be counted without anyone's data", "It is a count of documents, never their contents."],
        ],
    },
    "groups": [
        {
            "title": "Funnel",
            "basis": ["funnel"],
            "metrics": [
                m("D1", "Funnel conversion", "Signed up → uploaded → extracted → reviewed → paid → delivered: the share reaching each step from the one before, within 7 days.", "Set per step on each service below", "Proposal", ["DOCFLOW-V1-E5-13", ANALYTICS]),
                m("D2", "Time to first result", "From a person's first upload to their first reviewed document, median.", "Under 5 minutes", "Proposal", ["DOCFLOW-V1-E5-13"]),
            ],
        },
    ],
}

HEALTH = {
    "title": "Service health",
    "basis": ["sre"],
    "metrics": [
        m("H1", "Availability", "Share of minutes in which `/api/health` answers and requests succeed.", "99.5% per month", "Proposal", [MONITORING]),
        m("H2", "Error rate", "Share of requests answered with a server error (5xx).", "Under 1% of requests", "Proposal", [MONITORING]),
        m("H3", "Response time", "API response time, 95th percentile.", "p95 under 500 ms", "Proposal", [MONITORING]),
    ],
}

SERVICES = {
    "identity": {
        "name": "Identity",
        "groups": [
            {"title": "Usage", "basis": ["funnel"], "metrics": [
                m("I1", "Sign-up completion rate", "Of sign-ups started, % that end with an account.", "80% or more", "Proposal", [ANALYTICS]),
                m("I2", "Sign-in success rate", "Of sign-ins started, % that succeed.", "95% or more", "Proposal", [ANALYTICS]),
            ]},
        ],
    },
    "upload": {
        "name": "Upload",
        "groups": [
            {"title": "Usage", "basis": ["funnel"], "metrics": [
                m("U1", "Upload success rate", "Of uploads started, % stored and accepted.", "98% or more", "Proposal", [ANALYTICS]),
                m("U2", "Rejection rate by reason", "Of uploads, % rejected, by reason (file type, size, page count).", "Tracked, no target", "Proposal", [ANALYTICS]),
            ]},
        ],
    },
    "extraction": {
        "name": "LLM Extraction",
        "groups": [
            {"title": "Document level", "basis": ["idp"], "metrics": [
                m("E1", "Document type precision, recall and F1", "Invoice or not: of documents accepted as invoices, % that are (precision); of invoices, % accepted (recall); and their harmonic mean.", "0.98 or more each", "Proposal", ["EXTRACTION-V1-E3-18"]),
                m("E2", "Document-level accuracy", "Of documents, % with every field correct.", "80% or more", "Proposal", ["EXTRACTION-V1-E3-19"]),
            ]},
            {"title": "Field level", "basis": ["idp"], "metrics": [
                m("E3", "Field precision, recall and F1", "Of non-empty values returned, % correct (precision); of values in the document, % returned correctly (recall); overall and per field.", "F1 0.96 or more", "Proposal", ["EXTRACTION-V1-E3-19"]),
                m("E4", "Hallucination rate", "Values whose quote is not in the document, or that are not in the document at all.", "1% or less", "EVALS.md EXT-4", ["EXTRACTION-V1-E0-04"]),
            ]},
            {"title": "Confidence and review routing", "basis": ["stp", "calibration"], "metrics": [
                m("E5", "Straight-through rate", "Of fields, % above the confidence threshold, so not flagged for review.", "90% or more", "Proposal (EVALS.md EXT-6 allows up to 25% flagged today)", ["EXTRACTION-V1-E3-19"]),
                m("E6", "Straight-through accuracy", "Of fields not flagged, % correct, with the number of wrong ones shown.", "99.5% or more", "Proposal", ["EXTRACTION-V1-E3-19"]),
                m("E7", "Flag recall", "Of wrong fields, % that were flagged.", "90% or more", "EVALS.md EXT-5", ["EXTRACTION-V1-E0-04"]),
                m("E8", "Calibration error", "Expected calibration error of the final confidence.", "0.10 or less, tracked", "EVALS.md EXT-9", ["EXTRACTION-V1-E0-04"]),
            ]},
            {"title": "Speed, reliability and cost", "basis": ["sre"], "metrics": [
                m("E9", "Extraction failure rate", "Of jobs, % that end failed.", "Under 2%", "DocFlow PRD §13", ["EXTRACTION-V1-E3-05"]),
                m("E10", "Extraction time", "Time per document of 5 pages or fewer, 95th percentile.", "60 s or less", "DocFlow PRD §12, EXT-7", ["EXTRACTION-V1-E3-05"]),
                m("E11", "LLM cost per document", "Mean model cost per document.", "$0.10 or less", "DocFlow PRD §12, EXT-8", ["EXTRACTION-V1-E3-05"]),
            ]},
        ],
    },
    "review": {
        "name": "Human Review",
        "groups": [
            {"title": "Usage", "basis": ["funnel"], "metrics": [
                m("R1", "Review completion rate", "Of review tasks created, % completed.", "80% or more", "Proposal", [ANALYTICS]),
                m("R2", "Time to complete a review", "From opening a task to completing it, median.", "Under 2 minutes", "Proposal", [ANALYTICS]),
            ]},
            {"title": "Quality in production", "basis": ["idp", "stp"], "metrics": [
                m("R3", "Correction rate per field", "Of fields reviewed, % a person changed, per field, weekly.", "A rise of more than 5 points in a week triggers a review", "Extraction EVALS.md, production monitoring", ["REVIEW-V1-E4-04"]),
                m("R4", "Missed flags", "Of fields a person changed, % that had not been flagged: the production check on straight-through accuracy (E6).", "10% or less", "Mirrors EVALS.md EXT-5", ["REVIEW-V1-E4-04"]),
            ]},
        ],
    },
    "payment": {
        "name": "Payment",
        "groups": [
            {"title": "Usage", "basis": ["funnel"], "metrics": [
                m("P1", "Checkout conversion", "Of people shown the price, % who pay.", "40% or more", "Proposal", [ANALYTICS]),
                m("P2", "Payment success rate", "Of payments started, % confirmed.", "95% or more", "Proposal", [ANALYTICS]),
            ]},
        ],
    },
    "delivery": {
        "name": "Delivery",
        "groups": [
            {"title": "Usage and speed", "basis": ["funnel", "sre"], "metrics": [
                m("V1", "Delivery success rate", "Of paid documents, % downloaded or emailed successfully.", "99% or more", "Proposal", [ANALYTICS]),
                m("V2", "Payment to email time", "From payment confirmed to email sent, 95th percentile.", "p95 under 60 s", "DocFlow PRD §13", [MONITORING]),
            ]},
        ],
    },
}

NEW_STORIES = [
    ["DOCFLOW-V1-E5-13", "Status history for the funnel and the north star", "DocFlow records every status change, so D1, D2 and the north star can be counted."],
    ["EXTRACTION-V1-E3-18", "Recognise documents that are not invoices", "Measures E1, and stops people paying for fields read from a document that is not an invoice."],
    ["EXTRACTION-V1-E3-19", "Field-level and straight-through evals", "Adds E2, E3, E5 and E6 to the eval report."],
]

QUESTIONS = [
    "Is paid documents delivered per week the right north star, or would you rather count paying people?",
    "Are the proposed targets the right bar for a demo?",
    "Straight-through accuracy: 99.5% (gated) with the count of wrong fields shown, or 100%? On a 30-invoice holdout (about 500 fields), one wrong field gives 99.8%, so 100% would turn the release on a single value.",
    "Should the new quality metrics (E1 to E3, E5, E6) gate releases in EVALS.md, or be tracked only?",
]

# ------------------------------------------------------------------------ writers


def md_table(groups):
    out = []
    for group in groups:
        out.append(f"### {group['title']}\n")
        out.append("Based on: " + "; ".join(f"[{BASIS[b]['name']}]({BASIS[b]['url']})" for b in group["basis"]) + ".\n")
        out.append("| ID | Metric | Definition | Target | Target from | Built by |")
        out.append("|---|---|---|---|---|---|")
        for x in group["metrics"]:
            stories = ", ".join(f"`{s}`" for s in x["stories"])
            out.append(f"| {x['id']} | {x['name']} | {x['definition']} | {x['target']} | {x['source']} | {stories} |")
        out.append("")
    return "\n".join(out)


def header(title):
    return f"# {title}\n\n> **Proposal.** {STATUS}\n>\n> {PRIVACY} Generated from `scripts/site/metrics.py` by `npm run site:data`; do not edit by hand.\n"


def docflow_md():
    ns = DOCFLOW["northStar"]
    lines = [header("DocFlow V1 — Metrics"), "## North star\n", ns["what"] + "\n",
             f"**{ns['name']}:** {ns['definition']}\n",
             f"- **Target:** {ns['target']} ({ns['source']}).",
             "- **Built by:** " + ", ".join(f"`{s}`" for s in ns["stories"]) + ".\n",
             "**Why this one:**\n"]
    lines += [f"- **{t}.** {d}" for t, d in ns["why"]]
    lines += ["", f"Based on: [{BASIS['north-star']['name']}]({BASIS['north-star']['url']}).\n",
              "## App metrics\n", md_table(DOCFLOW["groups"]),
              "## Service metrics\n",
              "Each service DocFlow is built on owns its metrics; DocFlow's page shows them all. Each service's own file:\n"]
    lines += [f"- [{SERVICES[k]['name']}](../../../services/{k}/v1/METRICS.md)" for k in SERVICES]
    lines += ["", "## New stories these metrics need\n"]
    lines += [f"- `{i}` {t}: {w}" for i, t, w in NEW_STORIES]
    lines += ["", "## Questions for Nikhil\n"]
    lines += [f"{n}. {q}" for n, q in enumerate(QUESTIONS, 1)]
    return "\n".join(lines) + "\n"


def service_md(key):
    s = SERVICES[key]
    return "\n".join([header(f"{s['name']} V1 — Metrics"),
                      f"What {s['name']} is measured by, whichever app uses it. Health (H1 to H3) applies to every service.\n",
                      md_table(s["groups"] + [HEALTH])]) + "\n"


def main():
    (ROOT / "docs/apps/docflow/v1/METRICS.md").write_text(docflow_md())
    for key in SERVICES:
        (ROOT / f"docs/services/{key}/v1/METRICS.md").write_text(service_md(key))
    data = {"status": STATUS, "privacy": PRIVACY, "basis": BASIS, "docflow": DOCFLOW,
            "health": HEALTH, "services": SERVICES, "newStories": NEW_STORIES}
    ts = ("// Generated by scripts/site/metrics.py (01SCALE-V1-E0-27). Do not edit by hand.\n"
          "export const metrics = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")
    (ROOT / "app/products/metrics.generated.ts").write_text(ts)


if __name__ == "__main__":
    main()
