"""One-off restructure for story CORE-V1-E0-57, run once on 28 Nov 2026 (Nikhil's review on PR #275).

Applies the amended naming rules of CORE-V1-E0-55: every platform service and every core
component with a design is a product of its own, with its own prefix and its own v1/ and v2/.
1. maps SVC-… and CORE-… IDs to their final product (IDENTITY, UPLOAD, EXTRACTION, REVIEW,
   PAYMENT, DELIVERY, GATEWAY, SERVICEKIT; SVC and CORE stay for what is shared) and folds the
   result into docs/process/id-map.json, so every old ID maps to its final one;
2. splits docs/services/v1|v2 and docs/platform/core/v1|v2 into one folder per product
   (epics by story, decision logs by entry), moves docs/architecture to docs/platform/architecture
   and splits docs/evals/EVALS.md by owner, all with `git mv` where a file moves whole;
3. drafts a PRD for each service and core component from its README, and a README in every
   v2/ that is not designed yet;
4. rewrites IDs and paths in the living files (history is never rewritten).

Kept as the record of how it was done; never run it again. Usage: python3 scripts/repo/restructure_e0_57.py
"""
import json
import os
import re
import subprocess

SERVICES = ["identity", "upload", "extraction", "review", "payment", "delivery"]
FOLDER = {
    "IDENTITY": "docs/services/identity", "UPLOAD": "docs/services/upload", "EXTRACTION": "docs/services/extraction",
    "REVIEW": "docs/services/review", "PAYMENT": "docs/services/payment", "DELIVERY": "docs/services/delivery",
    "SVC": "docs/services/shared", "GATEWAY": "docs/platform/core/gateway", "SERVICEKIT": "docs/platform/core/service-kit",
    "CORE": "docs/platform/core/shared",
}
NAME = {"IDENTITY": "Identity", "UPLOAD": "Upload", "EXTRACTION": "LLM Extraction", "REVIEW": "Human Review",
        "PAYMENT": "Payment", "DELIVERY": "Delivery", "SVC": "Platform services (shared)", "GATEWAY": "Gateway",
        "SERVICEKIT": "Service kit", "CORE": "Platform Core (shared)"}
SVC_EPIC = {0: "EXTRACTION", 1: "IDENTITY", 2: "UPLOAD", 3: "EXTRACTION", 4: "REVIEW", 6: "PAYMENT", 7: "DELIVERY", 9: "SVC"}


def target(prefix, version, e, s):
    """The final product of a story, by Nikhil's rules of 28 Nov 2026 (CORE-V1-E0-57 AC2)."""
    if prefix == "SVC" and version == 1:
        return SVC_EPIC[e]
    if prefix == "CORE" and version == 1:
        if (e, s) in {(0, 8), (1, 6)}:
            return "GATEWAY"
        if e == 0 and s in {1, 2, 3, 5, 7}:
            return "SERVICEKIT"
        return "CORE"
    if prefix == "SVC" and version == 2:
        if e == 8 or e == 16:
            return "IDENTITY"
        if e == 9:
            return "EXTRACTION" if s == 2 else "UPLOAD"
        if e in (10, 11):
            return "EXTRACTION" if s in (1, 2) and e == 10 or (e == 11 and s == 1) else "REVIEW"
        return {13: "PAYMENT", 14: "DELIVERY"}[e]
    if prefix == "CORE" and version == 2:
        return {(15, 1): "GATEWAY", (16, 4): "SERVICEKIT"}.get((e, s), "CORE")
    raise ValueError((prefix, version, e, s))


EPIC_MAIN = {("SVC", 2, 9): "EXTRACTION", ("SVC", 2, 10): "EXTRACTION", ("SVC", 2, 11): "EXTRACTION",
             ("CORE", 2, 15): "CORE", ("CORE", 2, 16): "SERVICEKIT", ("CORE", 1, 0): "CORE", ("CORE", 1, 1): "GATEWAY",
             ("CORE", 1, 8): "CORE"}

FROZEN = re.compile(r"^(docs/architecture/reviews/|docs/platform/architecture/reviews/|docs/process/roadmap/v[1-6]/|"
                    r"app/how-its-built/roadmap-v[1-6](-view)?\.tsx?$|scripts/site/roadmap_v[1-6]\.py$|"
                    r"scripts/repo/restructure_e0_(44|57)\.py$|docs/process/id-map\.json$|package-lock\.json$)")
STORY = re.compile(r"\b(SVC|CORE)-V([12])-E(\d+)-(\d+)\b")
EPIC = re.compile(r"\b(SVC|CORE)-V([12])-E(\d+)\b(?!-\d)")
SOURCES = {1: ["docs/services/v1/EPICS.md", "docs/platform/core/v1/EPICS.md"],
           2: ["docs/services/v2/EPICS.md", "docs/platform/core/v2/EPICS.md"]}


def sh(*args):
    subprocess.run(args, check=True)


def git_mv(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    sh("git", "mv", src, dst)


# ------------------------------------------------------------------ 1. the map
stories, epics = {}, {}
for version, paths in SOURCES.items():
    for path in paths:
        for prefix, e, s in re.findall(r"^### (SVC|CORE)-V\d-E(\d+)-(\d+) · ", open(path).read(), re.M):
            e, s = int(e), int(s)
            old = f"{prefix}-V{version}-E{e}-{s:02d}"
            stories[old] = f"{target(prefix, version, e, s)}-V{version}-E{e}-{s:02d}"
for old in list(stories):
    prefix, v, e = old.split("-")[0], int(old.split("-")[1][1:]), int(old.split("-")[2][1:])
    key = f"{prefix}-V{v}-E{e}"
    main = EPIC_MAIN.get((prefix, v, e)) or (SVC_EPIC.get(e) if prefix == "SVC" and v == 1 else None)
    if main is None:
        parts = sorted({n.split("-")[0] for o, n in stories.items() if o.startswith(key + "-")})
        main = parts[0] if len(parts) == 1 else parts[0]
    epics[key] = f"{main}-V{v}-E{e}"

idmap = json.load(open("docs/process/id-map.json"))
for table in ("stories", "epics"):
    for k, v in idmap[table].items():
        idmap[table][k] = stories.get(v) or epics.get(v) or v
idmap["epic_parts"] = {k: sorted({idmap["stories"][o].rsplit("-", 1)[0] for o in idmap["stories"] if o.rsplit("-", 1)[0] == k})
                       for k in idmap["epics"]}
idmap["second_rename"] = {"about": "28 Nov 2026, afternoon (CORE-V1-E0-57): each service and core component became a product of its own. These IDs lived for half a day.",
                          "stories": stories, "epics": epics}
idmap["new"] = {stories.get(k, k): v for k, v in idmap.get("new", {}).items()}
idmap["about"] = idmap["about"].replace("(story MVP1-E0-44, now CORE-V1-E0-44; rules in CORE-V1-E0-55)",
                                        "(stories CORE-V1-E0-44 and CORE-V1-E0-57; rules in CORE-V1-E0-55)")
json.dump(idmap, open("docs/process/id-map.json", "w"), indent=2)
open("docs/process/id-map.json", "a").write("\n")


def rewrite(text):
    text = STORY.sub(lambda m: stories.get(m.group(0), m.group(0)), text)
    return EPIC.sub(lambda m: epics.get(m.group(0), m.group(0)), text)


# ------------------------------------------------------------------ 2. split the epics files
def split(path):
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
    return head, sections, foot


def trim(block):
    while block and block[-1].strip() in ("", "---"):
        block = block[:-1]
    return block


out = {}  # (product, version) -> list of (epic number, header lines, stories)
feet = {}
for version, paths in SOURCES.items():
    for path in paths:
        head, sections, foot = split(path)
        for sec in sections:
            e = int(re.match(r"## E(\d+)", sec["header"]).group(1))
            for st in sec["stories"]:
                new = stories[re.match(r"### (\S+) ·", st[0]).group(1)]
                prod = new.split("-")[0]
                bucket = out.setdefault((prod, version), {})
                bucket.setdefault(e, {"sec": sec, "stories": []})["stories"].append(st)
        if foot:
            feet[path] = foot

new_files = {}
for (prod, version), parts in out.items():
    folder = f"{FOLDER[prod]}/v{version}"
    body = [f"# {NAME[prod]} V{version} — Epics and stories", "",
            f"Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. "
            f"Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the {'services' if prod in SVC_EPIC.values() or prod == 'SVC' else 'Platform Core'} "
            f"V{version} epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.",
            "", "---", ""]
    for e in sorted(parts):
        sec = parts[e]["sec"]
        body.append(sec["header"])
        body += trim(sec["intro"])
        body.append("")
        for st in parts[e]["stories"]:
            body += trim(st) + [""]
        body += ["---", ""]
    new_files[f"{folder}/EPICS.md"] = rewrite("\n".join(trim(body)) + "\n")

# Decision logs, by entry.
def entries(path):
    text = open(path).read()
    first = text.index("\n## ")
    return [("## " + c).rstrip() + "\n" for c in text[first + 4:].split("\n## ")]


svc_dec = entries("docs/services/v1/DECISIONS.md")      # delegated tokens, hold, quota
core_dec = entries("docs/platform/core/v1/DECISIONS.md")  # gateway, events, then cost entries
evals = open("docs/evals/EVALS.md").read()

# ------------------------------------------------------------------ 3. moves
MOVES = [
    ("docs/services/v1/PRD.md", "docs/services/shared/v1/PRD.md"),
    ("docs/services/v1/DECISIONS.md", "docs/services/shared/v1/DECISIONS.md"),
    ("docs/services/v1/EPICS.md", "docs/services/identity/v1/EPICS.md"),
    ("docs/services/v2/EPICS.md", "docs/services/identity/v2/EPICS.md"),
    ("docs/platform/core/v1/PRD.md", "docs/platform/core/shared/v1/PRD.md"),
    ("docs/platform/core/v1/DECISIONS.md", "docs/platform/core/shared/v1/DECISIONS.md"),
    ("docs/platform/core/v1/EPICS.md", "docs/platform/core/shared/v1/EPICS.md"),
    ("docs/platform/core/v2/EPICS.md", "docs/platform/core/shared/v2/EPICS.md"),
    ("docs/evals/EVALS.md", "docs/services/extraction/v1/EVALS.md"),
]
for src, dst in MOVES:
    git_mv(src, dst)
sh("git", "mv", "docs/architecture", "docs/platform/architecture")

for path, text in new_files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(text)
for path in ["docs/services/identity/v2/EPICS.md", "docs/platform/core/shared/v2/EPICS.md"]:
    if path not in new_files:
        sh("git", "rm", "-q", path)


def decisions(path, title, items):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = "\n".join(items) if items else "No decisions recorded yet.\n"
    open(path, "w").write(f"# {title}: decision log\n\n" + body)


decisions("docs/services/identity/v1/DECISIONS.md", "Identity V1", [svc_dec[0]])
decisions("docs/services/shared/v1/DECISIONS.md", "Platform services V1 (shared)", [svc_dec[1]])
decisions("docs/services/extraction/v1/DECISIONS.md", "LLM Extraction V1", [svc_dec[2]])
decisions("docs/platform/core/gateway/v1/DECISIONS.md", "Gateway V1", core_dec[:2])
decisions("docs/platform/core/shared/v1/DECISIONS.md", "Platform Core V1 (shared)", core_dec[2:])
for prod in ["UPLOAD", "REVIEW", "PAYMENT", "DELIVERY", "SERVICEKIT"]:
    decisions(f"{FOLDER[prod]}/v1/DECISIONS.md", f"{NAME[prod]} V1", [])

# Evals, by owner.
cut = lambda a, b: evals[evals.index(a): evals.index(b) if b else None]
ext_v1 = evals[: evals.index("## MVP2 metrics")] + cut("## Production monitoring (after launch)", None)
ext_v1 = ext_v1.replace("# Eval plan — LLM outputs in DocFlow", "# LLM Extraction V1 — eval plan", 1)
ext_v2 = ("# LLM Extraction V2 — eval plan\n\nThe runner, datasets and matching rules are in V1's [`EVALS.md`](../v1/EVALS.md). "
          "Split from the former `docs/evals/EVALS.md` by `CORE-V1-E0-57`.\n\n" + cut("### Multi-document pipeline — E9", "### Chat correction — E11"))
rev_v2 = ("# Human Review V2 — eval plan\n\nThe runner, datasets and matching rules are Extraction's ([`EVALS.md`](../../extraction/v1/EVALS.md)). "
          "Split from the former `docs/evals/EVALS.md` by `CORE-V1-E0-57`.\n\n" + cut("### Chat correction — E11", "## Production monitoring (after launch)"))
open("docs/services/extraction/v1/EVALS.md", "w").write(ext_v1)
open("docs/services/extraction/v2/EVALS.md", "w").write(ext_v2)
open("docs/services/review/v2/EVALS.md", "w").write(rev_v2)
open("docs/apps/docflow/v1/EVALS.md", "w").write(
    "# DocFlow V1 — evals\n\nDocFlow has no LLM output of its own: it relies on LLM Extraction and Human Review, "
    "whose evals it uses.\n\n- [LLM Extraction V1](../../../services/extraction/v1/EVALS.md): the runner, datasets, matching rules, "
    "extraction metrics and thresholds, questions over my documents, production monitoring.\n"
    "- [LLM Extraction V2](../../../services/extraction/v2/EVALS.md) and [Human Review V2](../../../services/review/v2/EVALS.md): for DocFlow V2.\n")

# PRDs drafted from each module's README (CORE-V1-E0-57 AC4).
def section(readme, heading):
    m = re.search(r"^## " + re.escape(heading) + r"\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    return m.group(1).strip() if m else ""


MODULES = {"IDENTITY": "identity", "UPLOAD": "upload", "EXTRACTION": "extraction", "REVIEW": "review",
           "PAYMENT": "payment", "DELIVERY": "delivery", "GATEWAY": "gateway", "SERVICEKIT": "service-kit"}
for prod, slug in MODULES.items():
    folder = f"{FOLDER[prod]}/v1"
    readme = open(f"{folder}/README.md").read()
    shared = "[services shared PRD](../../shared/v1/PRD.md), " if prod in SVC_EPIC.values() else ""
    core = "../../shared/v1/PRD.md" if prod in ("GATEWAY", "SERVICEKIT") else "../../../platform/core/shared/v1/PRD.md"
    extra = "\n| Evals | [`EVALS.md`](EVALS.md) |" if os.path.exists(f"{folder}/EVALS.md") else ""
    parts = " Identity's later parts have their own documents: [account management](account/README.md) and [service access](service-access/README.md)." if prod == "IDENTITY" else ""
    prd = f"""# PRD — {NAME[prod]} V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links{extra} |
| Built on | {shared}[Platform Core shared PRD]({core}) |

## What it is
{section(readme, "What this service is")}{parts}

## Why it exists
{section(readme, "Why it exists")}

## What is in this version
{section(readme, "What is in this version")}
"""
    open(f"{folder}/PRD.md", "w").write(prd)

# Every product's v2/: a PRD stub where V2 has stories, a README where it has nothing yet.
V2_PRD = "../../../apps/docflow/v2/PRD.md"
for prod in FOLDER:
    folder = f"{FOLDER[prod]}/v2"
    if os.path.exists(f"{folder}/EPICS.md"):
        up = "../../../../apps/docflow/v2/PRD.md" if FOLDER[prod].startswith("docs/platform") else V2_PRD
        open(f"{folder}/PRD.md", "w").write(
            f"# PRD — {NAME[prod]} V2\n\n**Not written yet.** V2's stories are in [`EPICS.md`](EPICS.md); the requirements they come from "
            f"are in [DocFlow V2's PRD]({up}) (§4), written before each service had its own PRD. Decisions: [`DECISIONS.md`](DECISIONS.md).\n")
        open(f"{folder}/DECISIONS.md", "w").write(f"# {NAME[prod]} V2: decision log\n\nNo decisions recorded yet.\n")
    else:
        os.makedirs(folder, exist_ok=True)
        open(f"{folder}/README.md", "w").write(f"# {NAME[prod]} V2\n\nNot designed yet.\n")
for folder, name in [("docs/01scale/v2", "01scale"), ("docs/apps/autorep/v2", "AutoRep")]:
    os.makedirs(folder, exist_ok=True)
    open(f"{folder}/README.md", "w").write(f"# {name} V2\n\nNot designed yet.\n")

# ------------------------------------------------------------------ 4. paths, then IDs
PATHS = [(re.compile(a), b) for a, b in [
    (r"docs/services/v1/EPICS\.md", "docs/services/identity/v1/EPICS.md"),  # fixed by hand where another service is meant
    (r"docs/services/v2/EPICS\.md", "docs/services/identity/v2/EPICS.md"),
    (r"docs/services/v1/(PRD|DECISIONS)\.md", r"docs/services/shared/v1/\1.md"),
    (r"docs/services/v1/", "docs/services/shared/v1/"),
    (r"docs/platform/core/v([12])/", r"docs/platform/core/shared/v\1/"),
    (r"docs/evals/EVALS\.md", "docs/services/extraction/v1/EVALS.md"),
    (r"docs/architecture/", "docs/platform/architecture/"),
    (r"docs/architecture\b", "docs/platform/architecture"),
]]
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
    new = text
    for a, b in PATHS:
        new = a.sub(b, new)
    if path == "docs/process/token-ledger.json":
        led = json.loads(new)
        led["stories"] = {rewrite(k): rewrite(v) for k, v in led["stories"].items()}
        for r in led["requests"]:
            r["area"] = rewrite(r["area"])
        new = json.dumps(led, indent=2, ensure_ascii=False) + "\n"
    else:
        # The story that did the first rename keeps the IDs it describes.
        m = re.search(r"^### CORE-V1-E0-44 · .*?(?=^### |\Z)", new, re.M | re.S)
        if m:
            new = rewrite(new[:m.start()]) + m.group(0) + rewrite(new[m.end():])
        else:
            new = rewrite(new)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
        changed += 1
print(f"{len(stories)} stories, {len(epics)} epics renamed; {changed} files rewritten; {len(new_files)} epics files written")
