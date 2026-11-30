"""CORE-V1-E8-18, PR 2a (29 Nov 2026): put the approved two-phase sizes into the V1 epics files.

One-off, kept as the record like restructure_e0_44.py: never re-run it on files it has already changed.

Reads docs/process/two-phase/sizes-proposal.csv (merged unchanged in PR #281, so approved by Nikhil) and:
1. gives every existing V1 story a line `- **Sizes:** product M · engineering S` (before its Service line)
   and removes the old single size from its heading;
2. replaces each file's size note with the two-phase scale;
3. writes the 86 new stories: a 00 "PRD and epic" story at the top of every V1 epic, a design story
   per document per product (backfilled), CORE-V1-E0-58 and -59 (backfilled) and the nine MCP design
   stories (not started). Story text and acceptance criteria already written are not changed.

  python3 scripts/repo/two_phase_sizes.py            write the files
  python3 scripts/repo/two_phase_sizes.py --issues docs/process/two-phase/new-issues.json
                                                      add "Issue #N." to the new stories, once created
"""
import csv
import json
import re
import sys

CSV = "docs/process/two-phase/sizes-proposal.csv"
HEADING = re.compile(r"^(### ([0-9A-Z]+-V\d+-E\d+-\d+) · .+?)(?: — [SML])?\s*$")
OLD_NOTE = re.compile(r"Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15")
NEW_NOTE = ("Sizes (`CORE-V1-E8-18`, 29 Nov 2026): every story has a **product** size (up to ready to develop, the technical "
            "design included) and an **engineering** size (build, tests and release), in person-days for a human team, joint "
            "time included: XS ≈ 1, S ≈ 3, M ≈ 8, L ≈ 15, or none")
BACKFILLED = "Backfilled on 29 Nov 2026 (`CORE-V1-E8-18`): the work was done before this story existed."


def sizes_line(r):
    return f"- **Sizes:** product {r['product_size']} · engineering {r['engineering_size']}"


DOCS = {  # document: (file, skill, what it holds)
    "API spec": ("API-SPEC.md", "design-api-spec", "every endpoint with its inputs, constraints, behaviour, responses, error codes and a sample request and response"),
    "Data model": ("DATA-MODEL.md", "design-data-model", "its entities, how they relate, the life of each record, what every field means and the business rules"),
    "Schema": ("SCHEMA.md", "design-schema", "its tables, named constraints, indexes, grants, sample rows and common queries, matching the data model and checked with PGlite"),
    "User journeys": ("USER-JOURNEYS.md", "design-user-journey", "each journey step by step, what the person sees and what the system does, with what happens when something goes wrong"),
    "UI components": ("UI-COMPONENTS.md", "design-ui-components", "each component it ships for apps: its purpose, inputs, states and the endpoint it calls"),
    "Read Me": ("README.md", "design-readme", "what it is, why it exists, what is in and out of this version, how it works, a quick start and its configuration"),
}
DISPLAY = {"API spec": "API spec", "Data model": "data model", "Schema": "schema", "User journeys": "user journeys", "UI components": "UI components", "Read Me": "Read Me"}
FOLDERS = {"Identity": "docs/services/identity/v1", "Upload": "docs/services/upload/v1", "Extraction": "docs/services/extraction/v1",
           "Human Review": "docs/services/review/v1", "Payment": "docs/services/payment/v1", "Delivery": "docs/services/delivery/v1",
           "DocFlow": "docs/apps/docflow/v1", "AutoRep": "docs/apps/autorep/v1"}
MCP_PATH = {"Identity": "identity", "Upload": "upload", "Extraction": "extraction", "Human Review": "review", "Payment": "payment",
            "Delivery": "delivery", "DocFlow": "docflow", "AutoRep": "autorep"}
NEVER = {  # what an agent may never do, from each product's API spec and the principles in CLAUDE.md
    "Identity": "create or revoke API keys, change the password or delete the account (session only)",
    "Upload": "reach another user's files, or skip the checks that make a file ready",
    "Extraction": "read another user's jobs, or go past the person's quota and spend cap",
    "Human Review": "complete a review task for the person without their approval",
    "Payment": "complete a payment or a refund: an agent only gets a checkout address to hand to the person",
    "Delivery": "send an email: sending is never offered to agents",
    "DocFlow": "pay, or unlock results that are not paid for",
    "AutoRep": "publish a risky reply without the owner's approval",
}


def design_story(r, name, doc):
    fn, skill, what = DOCS[doc]
    path = f"{FOLDERS[name]}/{fn}"
    extra = ("It is written last, from the other design documents, and links to them."
             if doc == "Read Me" else "It matches the stories' API and database designs and the platform rules in `docs/platform/architecture/`.")
    return [
        f"### {r['story']} · Design: {name} {DISPLAY[doc]}",
        f"As a product manager, I want {name}'s {DISPLAY[doc]} written before any of it is built, so engineering starts from a design that is agreed and ready to develop.",
        f"- **AC1:** [`{fn}`]({fn}) holds {what}, following `docs/process/DESIGN-RULES.md` and written with the `{skill}` skill.",
        f"- **AC2:** {extra}",
        f"- **AC3:** It is published on {name}'s product page by `npm run site:data`.",
        f"- **Service:** {name} (design document; no code)",
        "- **API design:** No endpoints: it documents them." if doc == "API spec" else "- **API design:** No endpoints.",
        "- **Database design:** No tables: it documents them." if doc in ("Data model", "Schema") else "- **Database design:** No tables.",
        sizes_line(r),
        "",
        f"{BACKFILLED} Its token cost is its share of the epic's design rows in the ledger, by product size. **Status: built (backfilled).**",
    ]


def mcp_story(r, name):
    folder = FOLDERS[name]
    return [
        f"### {r['story']} · Design: {name} MCP tools",
        f"As someone building an AI agent, I want {name}'s MCP tools designed before they are built, so an agent knows what it may do for a person and what always needs the person.",
        f"- **AC1:** `{folder}/MCP.md` lists every tool on {name}'s MCP server: its name, the operation it maps to (`operationId`), its scope, its inputs and outputs (from the API spec), whether it needs the person's approval, and a sample call.",
        f"- **AC2:** It says what an agent may never do through {name}: {NEVER[name]}.",
        "- **AC3:** It follows the rules of `CORE-V1-E0-60` and is written with the `design-mcp` skill; the MCP section of the product page reads it (`01SCALE-V1-E0-16`).",
        "- **AC4:** Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). A change it needs to an endpoint is proposed in that endpoint's story.",
        f"- **Service:** {name}",
        f"- **API design:** No new endpoints: the tools map to the endpoints in the API spec and are served at `POST /api/{MCP_PATH[name]}/mcp` (`CORE-V1-E0-06`). Building them stays with `CORE-V1-E0-06` and each endpoint's story.",
        "- **Database design:** No tables.",
        sizes_line(r),
        "",
        "**Status: not started.**",
    ]


def core_story(r):
    sid = r["story"]
    if sid == "CORE-V1-E0-58":
        body = [
            f"### {sid} · Design every module with the design skills",
            "As a product leader, I want every MVP1 story to carry its own API and database design for the services architecture, so each service is designed from its stories before any code is written.",
            "- **AC1:** Every MVP1 story names its service and has an **API design** and a **Database design**, redone for independent services behind a gateway.",
            "- **AC2:** The endpoint index (`docs/platform/architecture/API-DESIGN.md`) and the table index (`docs/platform/architecture/DATABASE-DESIGN.md`) list every endpoint and table by service.",
            "- **AC3:** The MVP1 stories are GitHub issues, and the APIs page lists the endpoints.",
            "- **Service:** Platform Core (docs and GitHub issues; no code)",
            "- **API design:** No endpoints: it designs them in the stories.",
            "- **Database design:** No tables: it designs them in the stories.",
            sizes_line(r), "",
            f"{BACKFILLED} Its token cost is the ledger's DESIGN-ALL rows. **Status: built (backfilled).**",
        ]
    elif sid == "CORE-V1-E0-59":
        body = [
            f"### {sid} · Architecture review of the whole design",
            "As a product leader, I want the whole design reviewed end to end by an architect before building, so the services, their contracts and the stories hang together.",
            "- **AC1:** The `review-architecture` skill checks every service's API spec, data model, schema, journeys and components against each other, the stories and `ARCHITECTURE.md`.",
            "- **AC2:** The findings report is in `docs/platform/architecture/reviews/2026-11-17-mvp1.md`.",
            "- **AC3:** Every finding is fixed in the documents, the stories and the site, or recorded as a decision.",
            "- **Service:** Platform Core (docs and `.claude/skills/`; no code)",
            "- **API design:** No endpoints.",
            "- **Database design:** No tables.",
            sizes_line(r), "",
            f"{BACKFILLED} Its token cost is the ledger's ARCH-REVIEW rows. **Status: built (backfilled).**",
        ]
    else:  # CORE-V1-E0-60
        body = [
            f"### {sid} · MCP fundamentals",
            "As a platform product leader, I want the rules for every MCP server on the platform designed once, so each product's tools are consistent, safe and testable before any of them is built.",
            "- **AC1:** *Naming and descriptions.* A tool is named after its `operationId` on its service's server and `<service>.<operationId>` on the gateway's combined server. Every tool has a description written for an agent: what it does, when to use it and what it never does.",
            "- **AC2:** *Contract.* A tool's inputs and outputs are its endpoint's zod schemas from the OpenAPI document; its errors are the endpoint's problem+json codes; lists page with the same cursor; writes take an idempotency key.",
            "- **AC3:** *Access.* Streamable HTTP; authentication with an API key (`IDENTITY-V1-E1-10`) or a session; each tool has a scope. Tools that move money or change account security keep a person in the loop: the agent gets an address for the person, never the action.",
            "- **AC4:** *Versioning.* Tools are versioned with their service's API; a breaking change is a new tool, and the old one is deprecated with notice.",
            "- **AC5:** *Combined server.* How the gateway combines every service's tools at `POST /api/mcp`: discovery, scopes and rate limits.",
            "- **AC6:** *Evals.* Each product has a set of agent tasks that checks tool choice and arguments; thresholds go in its `EVALS.md`.",
            "- **AC7:** *Skill.* A `design-mcp` skill (`.claude/skills/`, following `docs/process/DESIGN-RULES.md`) writes a product's `MCP.md` from its API spec; `design-module` runs it after the API spec, and `npm run site:data` publishes it to the MCP section.",
            "- **Service:** Platform Core (docs, the gateway and service template rules, `.claude/skills/`)",
            "- **API design:** No new endpoints: the rules apply to every `POST /api/{service}/mcp` (`CORE-V1-E0-06`) and the gateway's `POST /api/mcp` (`GATEWAY-V1-E0-08`).",
            "- **Database design:** No tables.",
            sizes_line(r), "",
            "Product and engineering design it together, with equal effort (Nikhil, 28 Nov 2026). **Status: not started.**",
        ]
    return body


def story_00(r, epic_title, product_file, n_stories):
    return [
        f"### {r['story']} · PRD and epic",
        f"As a product manager, I want this epic's goal, scope and stories written, and its part of the PRD, so engineering starts from stories that are ready to develop (`CORE-V1-E8-18` AC3).",
        f"- **AC1:** The epic \"{epic_title}\" has a goal and a scope here and an epic issue whose body states them.",
        f"- **AC2:** Each of its stories has a user story, acceptance criteria, its service, its API design, its database design and its two sizes, and is a sub-issue of the epic issue (AutoRep: in this file only).",
        f"- **AC3:** The product's PRD ([`PRD.md`](PRD.md)) covers the epic.",
        "- **Service:** docs and GitHub issues (product only; no code)",
        "- **API design:** No endpoints.",
        "- **Database design:** No tables.",
        sizes_line(r), "",
        f"{BACKFILLED} Story number 00 is reserved for it (`CORE-V1-E0-55`). **Status: built (backfilled).**",
    ]


def new_story_lines(r):
    sid, title = r["story"], r["title"]
    if sid.endswith("-00"):
        return None  # written with its epic
    if sid in ("CORE-V1-E0-58", "CORE-V1-E0-59", "CORE-V1-E0-60"):
        return core_story(r)
    m = re.match(r"Design: (.+) MCP tools", title)
    if m:
        return mcp_story(r, m.group(1))
    m = re.match(r"Design: (.+?) (API spec|Data model|Schema|User journeys|UI components|Read Me) \(", title)
    return design_story(r, m.group(1), m.group(2))


def write_files(rows):
    by_file = {}
    for r in rows:
        by_file.setdefault(r["epics_file"], []).append(r)
    for path, frows in by_file.items():
        sized = {r["story"]: r for r in frows if not r["state"].startswith("new")}
        new = [r for r in frows if r["state"].startswith("new")]
        lines = open(path, encoding="utf-8").read().split("\n")
        out, cur = [], None
        for line in lines:
            m = HEADING.match(line)
            if m:
                cur = m.group(2) if m.group(2) in sized else None
                out.append(m.group(1) if cur else line)
                continue
            if cur and line.startswith("- **Service:**"):
                out.append(sizes_line(sized.pop(cur)))
            out.append(OLD_NOTE.sub(NEW_NOTE, line))
        missing = [s for s in sized]
        assert not missing, f"{path}: no Service line for {missing}"
        # the new stories, epic by epic
        text = "\n".join(out)
        epic_re = re.compile(r"^## (E\d+) · (.+)$", re.M)
        heads = list(epic_re.finditer(text))
        pieces, last = [], 0
        for i, h in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            section = text[h.start():end]
            epic = h.group(1)
            prefix = next((r["story"].rsplit("-", 1)[0] for r in new if r["story"].endswith("-00") and r["story"].split("-")[2] == epic), None)
            if prefix is None:
                pieces.append(text[last:end]); last = end
                continue
            pieces.append(text[last:h.start()])
            r00 = next(r for r in new if r["story"] == prefix + "-00")
            n_stories = len(re.findall(r"^### ", section, re.M))
            first = re.search(r"^### ", section, re.M)
            head, body = section[:first.start()], section[first.start():]
            title = re.sub(r"\s*\(MVP\d \"[a-g]\"\)", "", h.group(2)).replace(" — `llm`", "")
            added = [r for r in new if not r["story"].endswith("-00") and r["story"].startswith(prefix + "-")]
            tail = ""
            m_end = re.search(r"\n(---\s*\n?)\s*$", body)
            if m_end:
                body, tail = body[:m_end.start()], "\n" + m_end.group(1)
            body = body.rstrip("\n")
            for r in added:
                body += "\n\n" + "\n".join(new_story_lines(r))
            pieces.append(head + "\n".join(story_00(r00, title, path, n_stories)) + "\n\n" + body + "\n" + (tail if tail else "\n"))
            last = end
            for r in [r00] + added:
                new.remove(r)
        pieces.append(text[last:])
        assert not new, f"{path}: not placed {[r['story'] for r in new]}"
        open(path, "w", encoding="utf-8").write("".join(pieces))


def add_issues(issues):
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    for path in dict.fromkeys(r["epics_file"] for r in rows):
        lines = open(path, encoding="utf-8").read().split("\n")
        cur = None
        for i, line in enumerate(lines):
            m = HEADING.match(line)
            if m:
                cur = m.group(2)
            elif cur in issues and (line.startswith("**Status") or line.startswith(BACKFILLED) or line.startswith("Product and engineering design it together")):
                lines[i] = f"Issue #{issues[cur]}. " + line
                issues.pop(cur)
                cur = None
        open(path, "w", encoding="utf-8").write("\n".join(lines))
    assert not issues, f"not found: {sorted(issues)}"


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--issues":
        add_issues(json.load(open(sys.argv[2])))
    else:
        write_files(list(csv.DictReader(open(CSV, encoding="utf-8"))))
