"""One-off restructure for story MVP1-E0-44 (CORE-V1-E0-44), run once on 28 Nov 2026.

Applies the naming conventions of CORE-V1-E0-55 to the repository:
1. builds the old -> new ID map (stories and epics) and writes docs/process/id-map.json;
2. moves every product document into docs/<product>/v<N>/ with `git mv`, so history follows;
3. splits the MVP1 and MVP2 epics files and the decision logs by product;
4. rewrites every story ID, epic ID and document path in the living files.

History is not rewritten: merged PRs and commits are untouched, and the dated architecture
review, roadmap versions v1 to v6 (frozen), their scripts, data and views keep the old IDs.
The token ledger keeps its request summaries as recorded; only its story keys change.

Kept in the repository as the record of how the rename was done; never run it again
(the old files it reads are gone). Usage: python3 scripts/repo/restructure_e0_44.py
"""
import json
import os
import re
import subprocess

# ------------------------------------------------------------------ products (Nikhil, 28 Nov 2026)
CORE_E0 = {1, 2, 3, 5, 6, 7, 8, 12, 13, 19, 25, 26, 44, 55}
SITE_E8 = {1, 10, 11}


def product_v1(e, s):
    if e == 0:
        return "CORE" if s in CORE_E0 else "SVC" if s == 4 else "DOCFLOW" if s == 9 else "01SCALE"
    if e == 1:
        return "CORE" if s == 6 else "SVC"
    if e == 2:
        return "DOCFLOW" if s == 5 else "SVC"
    if e in (3, 4, 6):
        return "SVC"
    if e == 5:
        return "DOCFLOW"
    if e == 7:
        return "SVC" if s == 3 else "DOCFLOW"
    if e == 8:
        return "01SCALE" if s in SITE_E8 else "CORE"
    return "DOCFLOW"  # E9 to E16: written for the DocFlow launch


def product_v2(e, s):
    if e == 9:
        return "DOCFLOW" if s in (1, 3) else "SVC"
    if e == 12:
        return "DOCFLOW"
    if e == 15 or (e == 16 and s == 4):
        return "CORE"
    return "SVC"


# An epic-level reference ("MVP1-E3") goes to the product that holds most of its stories.
EPIC_V1 = {0: "CORE", 1: "SVC", 2: "SVC", 3: "SVC", 4: "SVC", 5: "DOCFLOW", 6: "SVC", 7: "SVC", 8: "CORE"}
EPIC_V2 = {9: "SVC", 12: "DOCFLOW", 15: "CORE"}

# Epic titles where an epic is split between products (the main part keeps its title).
SPLIT_TITLES = {
    "SVC-V1-E0": "Eval harness (Extraction)",
    "DOCFLOW-V1-E0": "DocFlow app shell",
    "01SCALE-V1-E0": "01scale.com: the site, product pages and How It's Built",
    "CORE-V1-E1": "Route protection",
    "DOCFLOW-V1-E2": "Documents list",
    "DOCFLOW-V1-E7": "Success page and secure downloads",
    "01SCALE-V1-E8": "Total Cost pages on How It's Built",
    "SVC-V1-E9": "Go-live and operations for developers",
    "DOCFLOW-V2-E9": "Batch upload and status",
    "CORE-V2-E16": "Permission checks in every service",
}
SPLIT_GOALS = {
    "SVC-V1-E0": "the labelled data and the runner that measure Extraction's LLM outputs; it stays with Extraction until a second product needs it (Nikhil, 28 Nov 2026).",
    "DOCFLOW-V1-E0": "DocFlow's own pages and process record, calling the services in order.",
    "01SCALE-V1-E0": "the portfolio site itself: home page, menus, product pages and How It's Built.",
    "CORE-V1-E1": "every route behind the gateway and the service template requires a signed-in user or a valid key.",
    "DOCFLOW-V1-E2": "a person sees the documents they uploaded in DocFlow.",
    "DOCFLOW-V1-E7": "the user gets their files immediately, on a success page with secure downloads.",
    "01SCALE-V1-E8": "the How It's Built pages that show the cost of the work.",
    "SVC-V1-E9": "take the platform services live for developers and agent builders, with their own go-live, operations and business readiness (written by its first story).",
    "DOCFLOW-V2-E9": "DocFlow's side of many documents at once.",
    "CORE-V2-E16": "the service template checks permissions for every service.",
}

FOLDER = {
    ("01SCALE", "V1"): "docs/01scale/v1", ("CORE", "V1"): "docs/platform/core/v1", ("CORE", "V2"): "docs/platform/core/v2",
    ("SVC", "V1"): "docs/services/v1", ("SVC", "V2"): "docs/services/v2",
    ("DOCFLOW", "V1"): "docs/apps/docflow/v1", ("DOCFLOW", "V2"): "docs/apps/docflow/v2", ("AUTOREP", "V1"): "docs/apps/autorep/v1",
}
NAME = {"01SCALE": "01scale", "CORE": "Platform Core", "SVC": "Platform services", "DOCFLOW": "DocFlow", "AUTOREP": "AutoRep"}

# ------------------------------------------------------------------ files that are history (never rewritten)
FROZEN = re.compile(r"^(docs/architecture/reviews/|docs/process/roadmap/v[1-6]/|app/how-its-built/roadmap-v[1-6](-view)?\.tsx?$|"
                    r"scripts/site/roadmap_v[1-6]\.py$|scripts/repo/restructure_e0_44\.py$|docs/process/id-map\.json$|package-lock\.json$)")

STORY = re.compile(r"\b(MVP1|MVP2|AUTOREP)-E(\d+)-(\d+)\b")
EPIC = re.compile(r"\b(MVP1|MVP2|AUTOREP)-E(\d+)\b(?!-\d)")
SHORT = re.compile(r"(?<![-A-Za-z0-9_/.])E(\d{1,2})-(\d{2})(?![-\d])")


def sh(*args):
    subprocess.run(args, check=True)


def git_mv(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    sh("git", "mv", src, dst)


# ------------------------------------------------------------------ 1. the ID map
def headings(path, prefix):
    return [(int(e), int(s)) for e, s in re.findall(rf"^### {prefix}-E(\d+)-(\d+) · ", open(path).read(), re.M)]


stories = {}
for e, s in headings("docs/epics/MVP1-EPICS.md", "MVP1") + [(9, 15)]:  # MVP1-E9-15 (#261) lives in its issue
    stories[f"MVP1-E{e}-{s:02d}"] = f"{product_v1(e, s)}-V1-E{e}-{s:02d}"
stories["MVP1-E9-15"] = "SVC-V1-E9-01"  # Nikhil, 28 Nov 2026: the first story of SVC's go-live epic
for e, s in headings("docs/epics/MVP2-EPICS.md", "MVP2"):
    stories[f"MVP2-E{e}-{s:02d}"] = f"{product_v2(e, s)}-V2-E{e}-{s:02d}"
for e, s in headings("docs/epics/AUTOREP-EPICS.md", "AUTOREP"):
    stories[f"AUTOREP-E{e}-{s:02d}"] = f"AUTOREP-V1-E{e}-{s:02d}"
epics = {}
for old in stories:
    p, e = old.split("-")[0], int(old.split("-")[1][1:])
    key = f"{p}-E{e}"
    if p == "MVP1":
        epics[key] = f"{EPIC_V1.get(e, 'DOCFLOW')}-V1-E{e}"
    elif p == "MVP2":
        epics[key] = f"{EPIC_V2.get(e, 'SVC')}-V2-E{e}"
    else:
        epics[key] = f"AUTOREP-V1-E{e}"
assert len(set(stories.values())) == len(stories)

json.dump({
    "about": "Old story and epic IDs -> new ones (story MVP1-E0-44, now CORE-V1-E0-44; rules in CORE-V1-E0-55). History keeps the old IDs: merged PRs, commits, the dated architecture review and roadmap v1 to v6. Scripts that read frozen data translate it with this map. An old epic split between products maps to the product holding most of its stories; 'epic_parts' lists every part.",
    "stories": stories,
    "epics": epics,
    "epic_parts": {k: sorted({v.rsplit("-", 1)[0] for o, v in stories.items() if o.rsplit("-", 1)[0] == k}) for k in epics},
    "new": {"SVC-V1-E1-10": "API keys for agents, split from MVP1-E0-06 (Nikhil, 28 Nov 2026)"},
}, open("docs/process/id-map.json", "w"), indent=2)
open("docs/process/id-map.json", "a").write("\n")


def rewrite(text, version="V1"):
    def story(m):
        return stories.get(m.group(0), m.group(0))

    def epic(m):
        return epics.get(m.group(0), m.group(0))

    def short(m):
        e, s = int(m.group(1)), int(m.group(2))
        order = ("MVP2", "MVP1") if version == "V2" else ("MVP1", "MVP2")
        for p in order:
            new = stories.get(f"{p}-E{e}-{s:02d}")
            if new:
                return new
        return m.group(0)

    text = STORY.sub(story, text)
    text = EPIC.sub(epic, text)
    return SHORT.sub(short, text)


SERVICES = ["identity", "upload", "extraction", "review", "payment", "delivery"]
MOVES = [
    ("docs/prd/MVP1-PRD.md", "docs/apps/docflow/v1/PRD.md"),
    ("docs/prd/MVP2-PRD.md", "docs/apps/docflow/v2/PRD.md"),
    ("docs/prd/AUTOREP-PRD.md", "docs/apps/autorep/v1/PRD.md"),
    ("docs/epics/MVP1-EPICS.md", "docs/apps/docflow/v1/EPICS.md"),
    ("docs/epics/MVP2-EPICS.md", "docs/services/v2/EPICS.md"),
    ("docs/epics/AUTOREP-EPICS.md", "docs/apps/autorep/v1/EPICS.md"),
    ("docs/decisions/MVP1-E0.md", "docs/01scale/v1/DECISIONS.md"),
    ("docs/decisions/MVP1-E1.md", "docs/services/v1/DECISIONS.md"),
    ("docs/decisions/MVP1-E8.md", "docs/platform/core/v1/DECISIONS.md"),
    ("docs/decisions/AUTOREP-E1.md", "docs/apps/autorep/v1/DECISIONS.md"),
]

PATHS = [
    (r"docs/services/identity/account", "docs/services/identity/v1/account"),
    (r"docs/services/identity/service-access", "docs/services/identity/v1/service-access"),
] + [(rf"docs/services/{s}(?!/v1)\b", f"docs/services/{s}/v1") for s in SERVICES] + [
    (r"docs/services/docflow\b", "docs/apps/docflow/v1"),
    (r"docs/services/gateway\b", "docs/platform/core/gateway/v1"),
    (r"docs/services/service-kit\b", "docs/platform/core/service-kit/v1"),
] + [(re.escape(s), d) for s, d in MOVES if "MVP1-EPICS" not in s] + [
    (r"docs/epics/MVP1-EPICS\.md", "docs/apps/docflow/v1/EPICS.md"),  # the file it was moved to; fixed by hand where another product is meant
    (r"docs/decisions/MVP1-E5\.md", "docs/services/v1/DECISIONS.md"),
]
PATHS = [(re.compile(a), b) for a, b in PATHS]


def apply_paths(text):
    for a, b in PATHS:
        text = a.sub(b, text)
    return text


def convert(text, version):
    """Paths and IDs; the body of MVP1-E0-44 itself keeps the old names it describes."""
    keep = {}
    m = re.search(r"^### MVP1-E0-44 · .*?(?=^### |\Z)", text, re.M | re.S)
    if m:
        head, _, body = m.group(0).partition("\n")
        keep["@@KEEP_STORY@@"] = rewrite(head) + "\n" + body
        text = text[:m.start()] + "@@KEEP_STORY@@" + text[m.end():]
    text = rewrite(apply_paths(text), version)
    for k, v in keep.items():
        text = text.replace(k, v)
    return text


# ------------------------------------------------------------------ 2. split the epics files (read before moving)
def split_epics(path, version, product_of):
    lines = open(path).read().split("\n")
    head, sections, foot, cur = [], [], [], None
    for line in lines:
        if line.startswith("## E"):
            cur = {"header": line, "intro": [], "stories": [], "story": None}
            sections.append(cur)
        elif line.startswith("## ") or (foot and cur is None):
            cur = None
            foot.append(line)
        elif cur is None:
            head.append(line)
        elif line.startswith("### "):
            cur["story"] = [line]
            cur["stories"].append(cur["story"])
        elif cur["story"] is None:
            cur["intro"].append(line)
        else:
            cur["story"].append(line)
    out = {}
    for sec in sections:
        e = int(re.match(r"## E(\d+)", sec["header"]).group(1))
        for st in sec["stories"]:
            s = int(re.match(r"### \w+-E\d+-(\d+)", st[0]).group(1))
            prod = product_of(e, s)
            parts = out.setdefault(prod, {})
            parts.setdefault(e, {"sec": sec, "stories": []})["stories"].append(st)
    return head, out, foot


def strip_trailing(block):
    while block and block[-1].strip() in ("", "---"):
        block = block[:-1]
    return block


def epics_file(prod, version, head, parts, foot, source):
    folder = FOLDER[(prod, version)]
    title = f"# {NAME[prod]} {version} — Epics and stories"
    body = [title, ""]
    rest = [l for l in head[1:]]
    while rest and not rest[0].strip():
        rest = rest[1:]
    rest[0] = f"Source: `{source}`. Evals: `docs/evals/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/v1/EPICS.md`). Moved here from the former `{'MVP1-EPICS.md' if version == 'V1' else 'MVP2-EPICS.md'}` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged."
    body += strip_trailing(rest) + ["", "---", ""]
    for e in sorted(parts):
        sec = parts[e]["sec"]
        epic_id = f"{prod}-{version}-E{e}"
        main = (epics.get(f"{'MVP1' if version == 'V1' else 'MVP2'}-E{e}") == epic_id)
        if main or epic_id not in SPLIT_TITLES:
            body.append(sec["header"])
            body += strip_trailing(sec["intro"])
        else:
            body.append(f"## E{e} · {SPLIT_TITLES[epic_id]}")
            body.append(f"**Goal:** {SPLIT_GOALS[epic_id]}")
        body.append("")
        for st in parts[e]["stories"]:
            body += strip_trailing(st) + [""]
        body += ["---", ""]
    if foot:
        body += strip_trailing(foot) + [""]
    else:
        body = strip_trailing(body) + [""]
    return folder + "/EPICS.md", "\n".join(body)


h1, p1, f1 = split_epics("docs/epics/MVP1-EPICS.md", "V1", product_v1)
h2, p2, f2 = split_epics("docs/epics/MVP2-EPICS.md", "V2", product_v2)
v1_foot = {"DOCFLOW": f1}  # the definition of done for MVP1 is DocFlow V1's release
v2_foot = {"DOCFLOW": f2}
SOURCE = {"01SCALE": "docs/01scale/v1/PRD.md", "CORE": "docs/platform/core/v1/PRD.md", "SVC": "docs/services/v1/PRD.md",
          "DOCFLOW": "docs/apps/docflow/v1/PRD.md"}
new_files = {}
for prod, parts in p1.items():
    path, text = epics_file(prod, "V1", h1, parts, v1_foot.get(prod), SOURCE[prod])
    new_files[path] = convert(text, "V1")
for prod, parts in p2.items():
    path, text = epics_file(prod, "V2", h2, parts, v2_foot.get(prod), "docs/apps/docflow/v2/PRD.md")
    new_files[path] = convert(text, "V2")

# Decision logs, split by entry.
def entries(path):
    text = open(path).read()
    first = text.index("\n## ")
    return [("## " + chunk).rstrip() + "\n" for chunk in text[first + 4:].split("\n## ")]


e0 = entries("docs/decisions/MVP1-E0.md")
core_e0, site_e0 = e0[:2], e0[2:]
e5 = entries("docs/decisions/MVP1-E5.md")

# ------------------------------------------------------------------ 3. moves
for svc in SERVICES:
    for name in sorted(os.listdir(f"docs/services/{svc}")):
        git_mv(f"docs/services/{svc}/{name}", f"docs/services/{svc}/v1/{name}")
for src, dst in [("docflow", "docs/apps/docflow/v1"), ("gateway", "docs/platform/core/gateway/v1"), ("service-kit", "docs/platform/core/service-kit/v1")]:
    for name in sorted(os.listdir(f"docs/services/{src}")):
        git_mv(f"docs/services/{src}/{name}", f"{dst}/{name}")
for src, dst in MOVES:
    git_mv(src, dst)
sh("git", "rm", "-q", "docs/decisions/MVP1-E5.md")

for path, text in new_files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)

def retitle(path, title, extra):
    text = open(path).read()
    first = text.index("\n## ")
    body = text[first + 1:].rstrip() + "\n" + "".join("\n" + x for x in extra)
    open(path, "w").write(f"# {title}: decision log\n\n" + body)


retitle("docs/01scale/v1/DECISIONS.md", "01scale V1", [])
open("docs/01scale/v1/DECISIONS.md", "w").write(
    "# 01scale V1: decision log\n\n" + "\n".join(site_e0))
retitle("docs/platform/core/v1/DECISIONS.md", "Platform Core V1", [])
core = open("docs/platform/core/v1/DECISIONS.md").read()
first = core.index("\n## ")
open("docs/platform/core/v1/DECISIONS.md", "w").write(core[:first + 1] + "\n".join(core_e0) + "\n" + core[first + 1:])
retitle("docs/services/v1/DECISIONS.md", "Platform services V1", e5)
retitle("docs/apps/autorep/v1/DECISIONS.md", "AutoRep V1", [])
open("docs/apps/docflow/v1/DECISIONS.md", "w").write(
    "# DocFlow V1: decision log\n\nNo decision is DocFlow's alone yet. The decisions DocFlow V1 is built on are in the Platform services log "
    "(`docs/services/v1/DECISIONS.md`: results held for the app until it releases them, the daily quota, delegated tokens) "
    "and the Platform Core log (`docs/platform/core/v1/DECISIONS.md`: every call through the gateway, events routed to the app that started the work).\n")

# ------------------------------------------------------------------ 4. paths, then IDs, in every living file


sh("git", "add", "-A", "docs")
files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
changed = 0
for path in files:
    if not path or FROZEN.match(path) or not os.path.isfile(path):
        continue
    try:
        text = open(path, encoding="utf-8").read()
    except UnicodeDecodeError:
        continue
    if path in new_files:
        continue
    new = apply_paths(text)
    if path == "docs/process/token-ledger.json":
        led = json.loads(new)
        led["stories"] = {rewrite(k): rewrite(v) for k, v in led["stories"].items()}
        for r in led["requests"]:
            r["area"] = rewrite(r["area"])
        new = json.dumps(led, indent=2, ensure_ascii=False) + "\n"
    else:
        new = rewrite(new, "V2" if "/v2/" in path else "V1")
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        changed += 1
print(f"{len(stories)} stories, {len(epics)} epics mapped; {changed} files rewritten; {len(new_files)} epics files written")
