"""The Agents tab's data (story 01SCALE-V1-E19-12): every agent's card and the register, generated.

`npm run site:data` runs this file and writes app/how-its-built/agents-design.generated.ts. Nothing on the
tab is typed into the page (AC5): the framework and the register come from docs/01scale/v1/AGENTS.md
(01SCALE-V1-E19-01), and each card from its agent's design story in an EPICS.md file. Never edit the
generated file; change the design story or AGENTS.md, then run `npm run site:data`.

AC6 (runs and cost) is counted here from the repository: an agent's runs are the reports it left in its
reports folder. The ledger does not separate what a review run cost from the story that built the agent,
so no cost per run is shown until it does.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS_MD = ROOT / "docs/01scale/v1/AGENTS.md"
OUT = ROOT / "app/how-its-built/agents-design.generated.ts"
REPO = "https://github.com/founder2863/01scale.com/blob/main"

# One card per V1 agent, in the order of 01SCALE-V1-E19-12 AC3. Where each one's design story is, the
# story that builds it (if any), its agent files, and the folder its run reports go to (AC6).
CARDS = [
    {"design": "CORE-V1-E22-01", "file": "docs/platform/core/shared/v1/EPICS.md", "build": None,
     "agentFiles": [], "reports": None, "runsNote": "Every pull request since Nov 2026 is one of its runs; its tokens are the whole ledger on Token Costs."},
    {"design": "CORE-V1-E18-01", "file": "docs/platform/core/shared/v1/EPICS.md", "build": "CORE-V1-E18-02",
     "agentFiles": [], "reports": None, "runsNote": None},
    {"design": "AUTOREP-V1-E3-05", "file": "docs/apps/autorep/v1/EPICS.md", "build": None,
     "agentFiles": [], "reports": None, "runsNote": None},
    {"design": "01SCALE-V1-E19-11", "file": "docs/01scale/v1/EPICS.md", "build": None,
     "agentFiles": [], "reports": None, "runsNote": "Runs outside this repository; its first three weeks are reported in the article."},
    {"design": "CORE-V1-E20-01", "file": "docs/platform/core/shared/v1/EPICS.md", "build": "CORE-V1-E20-02",
     "agentFiles": ["epic-reviewer", "story-reviewer"], "reports": "docs/process/backlog-reviews", "runsNote": None},
    {"design": "CORE-V1-E21-01", "file": "docs/platform/core/shared/v1/EPICS.md", "build": "CORE-V1-E21-02",
     "agentFiles": ["ux-reviewer"], "reports": "docs/process/ux-reviews", "runsNote": None},
]

FIELDS = {"Will do": "willDo", "Will never do": "willNever", "Maturity": "maturity",
          "Limits enforced in code": "limits", "To move up": "moveUp", "Success measure": "success", "Built by": "builtBy"}


def story_block(path, sid):
    text = (ROOT / path).read_text(encoding="utf-8")
    m = re.search(rf"^### {re.escape(sid)} · (.+?)\n(.*?)(?=^### |^---\n|^## |\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(f"agents: story {sid} not found in {path}")
    return m.group(1).strip(), m.group(2)


def status_line(body):
    m = re.search(r"\*\*Status: ([^*]+)\*\*", body)
    return m.group(1).strip().rstrip(".").lower() if m else ""


def plain(text):
    """Markdown inline to plain text for the cards: drop bold and code marks, keep the words."""
    return re.sub(r"\*\*|`", "", text).strip()


def card(spec):
    title, body = story_block(spec["file"], spec["design"])
    persona = next((l for l in body.split("\n") if l.startswith("As ")), "")
    fields = {}
    for line in body.split("\n"):
        m = re.match(r"^- \*\*([^*:]+):\*\* (.*)$", line)
        if m and m.group(1) in FIELDS:
            fields[FIELDS[m.group(1)]] = plain(m.group(2))
    for key in FIELDS.values():
        if key not in fields:
            raise SystemExit(f"agents: {spec['design']} has no '{key}' line; every design story follows AGENTS.md §8")
    maturity = fields["maturity"]
    cap = re.search(r"capability C([0-4])", maturity)
    autonomy = [int(a) for a in re.findall(r"\bA([0-4])\b", maturity)]
    if not cap or not autonomy:
        raise SystemExit(f"agents: {spec['design']}'s Maturity line names no capability or autonomy")
    design_status = status_line(body)
    build_status = status_line(story_block(spec["file"], spec["build"])[1]) if spec["build"] else ""
    # In use: the design or the build says so. Designed: a design with no build yet. Proposed: a draft (AC5:
    # no agent shows higher than its design, and a designed agent never shows as in use).
    if "in use" in design_status or build_status.startswith(("built", "done")):
        status = "In use"
    elif design_status.startswith(("designed", "done", "built")):
        status = "Designed"
    else:
        status = "Proposed"
    name = re.sub(r"^Design: ", "", title)
    name = name[0].upper() + name[1:]
    runs = []
    if spec["reports"]:
        folder = ROOT / spec["reports"]
        runs = [{"name": p.stem, "href": f"{REPO}/{spec['reports']}/{p.name}"} for p in sorted(folder.glob("*.md"))]
    return {
        "id": spec["design"],
        "name": name,
        "persona": plain(persona),
        **fields,
        "capability": int(cap.group(1)),
        "highestAutonomy": max(autonomy),
        "status": status,
        "designHref": f"{REPO}/{spec['file']}",
        "build": spec["build"],
        "agentFiles": [{"id": a, "href": f"{REPO}/.claude/agents/{a}.md"} for a in spec["agentFiles"]],
        "runs": runs,
        "runsNote": spec["runsNote"],
    }


def unquote(block):
    return "\n".join(re.sub(r"^> ?", "", l) for l in block.split("\n"))


def section(text, number):
    m = re.search(rf"^## {number}\. .*?\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(f"agents: AGENTS.md has no section {number}")
    return m.group(1)


def tables(md):
    """Every Markdown table in a block, as {header, rows}."""
    out, cur = [], []
    for line in md.split("\n") + [""]:
        if line.startswith("|"):
            cur.append(line)
        elif cur:
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in cur]
            out.append({"header": cells[0], "rows": [r for r in cells[2:]]})
            cur = []
    return out


def main():
    text = AGENTS_MD.read_text(encoding="utf-8")
    definition = tables(section(text, 1))[0]
    capability = tables(unquote(section(text, 3)))[0]
    autonomy = tables(unquote(section(text, 4)))[0]
    ceiling_md = unquote(section(text, 5))
    ceiling = tables(ceiling_md)[0]
    questions = [plain(l[2:]) for l in ceiling_md.split("\n") if l.startswith("- ")]
    exception = next(l for l in section(text, 5).split("\n") if l.startswith("**One exception"))
    reg_md = section(text, 9)
    groups = []
    for m in re.finditer(r"^### (.+?)\n(.*?)(?=^### |\Z)", reg_md, re.M | re.S):
        t = tables(m.group(2))
        if t:
            note = next((l for l in m.group(2).split("\n") if l.strip() and not l.startswith("|")), "")
            groups.append({"title": m.group(1).strip(), "note": plain(note), **t[0]})
    data = {
        "source": f"{REPO}/docs/01scale/v1/AGENTS.md",
        "definition": definition,
        "capability": capability,
        "autonomy": autonomy,
        "questions": questions,
        "ceiling": ceiling,
        "exception": plain(exception),
        "cards": [card(c) for c in CARDS],
        "register": groups,
    }
    header = ("// Generated by scripts/site/agents.py (`npm run site:data`, story 01SCALE-V1-E19-12) from\n"
              "// docs/01scale/v1/AGENTS.md and each agent's design story. Never edit this file.\n")
    body = json.dumps(data, indent=2, ensure_ascii=False)
    OUT.write_text(header + "export const agentsDesign = " + body + " as const;\n", encoding="utf-8")
    print(f"agents: {len(data['cards'])} cards, {sum(len(g['rows']) for g in groups)} register rows")


if __name__ == "__main__":
    main()
