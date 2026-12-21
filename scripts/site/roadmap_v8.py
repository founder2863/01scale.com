"""Roadmap v8: build its data from docs/process/roadmap/v8/ROADMAP.md (CORE-V1-E8-19).

v8 = v7 (scripts/site/roadmap_v7.py, frozen 21 Dec 2026) with the agent stories planned upfront;
the rules below are v7's, unchanged.


v7 = v6 (scripts/site/roadmap_v6.py, frozen 28 Nov 2026) on the final story IDs, plus Nikhil's
decisions for CORE-V1-E8-18 (27 to 29 Nov 2026): every story has a product size and an
engineering size; its product work (a product manager) is ready two sprints before its
engineering work (engineers) starts; v6's 10% and 25% add-ons and its owner rule are retired;
and the work done so far is shown, each done story in the week its work was done, before the
plan, which starts on 30 Nov 2026.

Reads:
- docs/process/roadmap/v8/ROADMAP.md  the waves, side tracks and later groups, dependencies,
                                  milestones, team and risks
- every V1 epics file (scripts/costs/products.py)  each story's title, two sizes and status
- docs/process/roadmap/v8/model.json  sprint rules, rates, the Claude Code factor, dates
- docs/process/cost-model.json    the done stories (closed issues, saved by `npm run human-costs`)
- docs/process/token-ledger.json  the measured cost per person-day, and the dates of backfilled work
- GitHub (optional)               the issue number of every story, for direct links

Writes:
- app/how-its-built/roadmap-v8.ts      the data behind /how-its-built/roadmap/v8
- docs/process/roadmap/v8/estimates.csv  one row per planned story

Rules:
- No figure is typed by hand on the page: sizes come from the epics files, days from the model,
  done from the closed issues and the backfilled stories, totals are summed here.
- The day counts typed in ROADMAP.md are checked against the sum of both sizes. A mismatch
  stops the build, as does a story ID that is not in an epics file, a done story in a wave, or
  a V1 story (AutoRep aside) that is neither done nor on the roadmap.

Run from the repo root:  npm run roadmap:v8
Without network:         npm run roadmap:v8 -- --offline
"""
import csv
import json
import math
import os
import random
import re
import subprocess
import sys
from datetime import date
from urllib.parse import quote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "costs"))
import products as PRODUCTS  # noqa: E402  (products, epics files and ID renames, CORE-V1-E0-55)

ROADMAP = "docs/process/roadmap/v8/ROADMAP.md"
EPICS = [path for _prod, path in PRODUCTS.epics_files("V1")]
MODEL = "docs/process/cost-model.json"
V7_MODEL = "docs/process/roadmap/v8/model.json"
# Every module has a read me, an API spec and user journeys; a data model and UI components only
# where it holds data or ships UI (the gateway does neither), so those are not required.
DESIGN_DOCS = ("README.md", "API-SPEC.md", "USER-JOURNEYS.md")
# The Service line of a story names its module; these words map it to its design folder.
SERVICE_FOLDERS = [("identity", "identity"), ("upload", "upload"), ("extraction", "extraction"),
                   ("review", "review"), ("payment", "payment"), ("delivery", "delivery"),
                   ("docflow", "docflow"), ("gateway", "gateway"), ("service template", "service-kit")]
FOLDER_PATH = {"identity": "docs/services/identity/v1", "upload": "docs/services/upload/v1",
               "extraction": "docs/services/extraction/v1", "review": "docs/services/review/v1",
               "payment": "docs/services/payment/v1", "delivery": "docs/services/delivery/v1",
               "docflow": "docs/apps/docflow/v1", "gateway": "docs/platform/core/gateway/v1",
               "service-kit": "docs/platform/core/service-kit/v1"}
OUT = "app/how-its-built/roadmap-v8.ts"
CSV_OUT = "docs/process/roadmap/v8/estimates.csv"
LEDGER = "docs/process/token-ledger.json"
REPO = "founder2863/01scale.com"

HEADING = re.compile(r"^### ([0-9A-Z]+-V\d+-E\d+-\d+) · (.+?)\s*$")
SIZES = re.compile(r"^- \*\*Sizes:\*\* product (XS|S|M|L|none) · engineering (XS|S|M|L|none)\s*$")
BACKFILLED = "**Status: built (backfilled).**"
# v7: full story IDs only (six epics have a story 00, so "E0-00" would not say which).
STORY_REF = re.compile(r"\b([0-9A-Z]+-V\d+-E\d+-\d+)\b")
ISSUE_TITLE = re.compile(r"^\[([0-9A-Z]+-V\d+-E\d+-\d+)\]")
SECTIONS = {"Main path": "main", "Side tracks": "side", "Later": "later"}


def fail(message):
    print(f"roadmap: {message}", file=sys.stderr)
    sys.exit(1)


def parse_epics():
    """Every V1 story: title, its two sizes (CORE-V1-E8-18) and whether it is a backfilled story."""
    stories, current = {}, None
    for path in EPICS:
        for line in open(path, encoding="utf-8").read().splitlines():
            m = HEADING.match(line)
            if m:
                current = m.group(1)
                stories[current] = {"title": m.group(2).strip(), "product": None, "engineering": None, "backfilled": False}
                continue
            if line.startswith("## "):
                current = None
            if not current:
                continue
            s = SIZES.match(line)
            if s:
                stories[current]["product"], stories[current]["engineering"] = s.group(1), s.group(2)
            if BACKFILLED in line:
                stories[current]["backfilled"] = True
    return stories


def story_ids(cell, order):
    """The story IDs in a cell, in order. "CORE-V1-E8-02 to CORE-V1-E8-08" takes every story
    between the two in the epics files."""
    refs = [(m.start(), m.end(), m.group(1)) for m in STORY_REF.finditer(cell)]
    ids, i = [], 0
    while i < len(refs):
        start, end, sid = refs[i]
        if i + 1 < len(refs) and re.fullmatch(r"\s*(?:\([^)]*\)\s*)?to\s*", cell[end:refs[i + 1][0]]) \
                and sid in order and refs[i + 1][2] in order:
            a, b = order.index(sid), order.index(refs[i + 1][2])
            ids.extend(order[a:b + 1])
            i += 2
        else:
            ids.append(sid)
            i += 1
    return ids


def split_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_roadmap(text):
    """The sections of ROADMAP.md: tables of groups, the method bullets and the risks."""
    sections, current = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            current = {"heading": line[3:].strip(), "lines": []}
            sections.append(current)
        elif current is not None:
            current["lines"].append(line)
    return sections


def bullets(lines):
    out = []
    for line in lines:
        if line.startswith("- "):
            out.append(line[2:].strip())
    return out


def table(lines):
    rows = [split_row(l) for l in lines if l.strip().startswith("|")]
    if len(rows) < 3:
        return None, []
    return rows[0], [r for r in rows[2:]]


def stated_days(heading):
    m = re.search(r"(\d+) person-days", heading)
    return int(m.group(1)) if m else None


def fetch_issues():
    """Story ID -> issue number, from every issue in the repository. Needs gh and network."""
    out = subprocess.run(
        ["gh", "api", "-X", "GET", "search/issues", "--paginate",
         "-f", f"q=repo:{REPO} is:issue", "-f", "per_page=100",
         "--jq", ".items[] | [.number, .title] | @tsv"],
        capture_output=True, text=True, check=True, timeout=120,
    ).stdout
    issues = {}
    for line in out.splitlines():
        number, title = line.split("\t", 1)
        m = ISSUE_TITLE.match(title)
        if m:
            issues[m.group(1)] = int(number)
    return issues


def saved_issues():
    """Issue numbers from the last generated file, so an offline run keeps its direct links."""
    try:
        text = open(OUT, encoding="utf-8").read()
    except FileNotFoundError:
        return {}
    return {sid: int(n) for sid, n in re.findall(r'"id": "([0-9A-Z]+-V\d+-E\d+-\d+)",\s*"title": [^\n]*\n(?:\s*"[a-zA-Z]+": [^\n]*\n)*?\s*"issue": (\d+)', text)}


DAYS_PER_MONTH = 20


def story_texts():
    """Each story's text in the epics files, for the readiness check."""
    texts, current = {}, None
    for path in EPICS:
        try:
            lines = open(path, encoding="utf-8").read().splitlines()
        except FileNotFoundError:
            continue
        for line in lines:
            m = HEADING.match(line)
            if m:
                current = m.group(1)
                texts[current] = []
            elif line.startswith("## "):
                current = None
            elif current:
                texts[current].append(line)
    return {k: "\n".join(v) for k, v in texts.items()}


def readiness(story_ids_):
    """Definition of Ready, checked from the repository (v2): the story's module has its design
    documents, and the story has no open questions in its text."""
    texts = story_texts()
    out = {}
    for sid in story_ids_:
        text = texts.get(sid, "")
        service = re.search(r"^- \*\*Service:\*\*\s*(.+)$", text, re.M)
        service = service.group(1).lower() if service else ""
        folder = next((f for word, f in SERVICE_FOLDERS if word in service), None)
        docs = None
        if folder and not service.startswith("site"):
            base = FOLDER_PATH[folder]
            docs = all(os.path.exists(os.path.join(base, d)) for d in DESIGN_DOCS)
        questions = []
        for line in text.splitlines():
            if re.search(r"open questions?\b", line, re.I):
                questions.append(re.sub(r"^- \*\*[^*]+:\*\*\s*", "", line).strip())
        out[sid] = {"module": folder, "designDocs": docs, "openQuestions": questions,
                    "ready": docs is not False and not questions}
    return out


def step_round(x, step):
    """Round to the nearest step (a quarter day); never round real work down to nothing."""
    if x <= 0:
        return 0.0
    return max(step, round(x / step) * step)


def story_estimates(stories, model):
    """The four estimates per story, in person-days (v7, CORE-V1-E8-18): its product work is its
    product size and its development work its engineering size, joint time included; with
    Claude Code both are scaled by the same factor (v6's)."""
    cfg = model["estimates"]
    step, f = cfg["round_to_days"], cfg["with_claude_code_factor"]
    out = {}
    for sid, s in stories.items():
        product, dev = float(s["productDays"]), float(s["engineeringDays"])
        out[sid] = {
            "productWithout": product,
            "productWith": step_round(product * f["product"], step),
            "devWithout": dev,
            "devWith": step_round(dev * f["development"], step),
        }
    return out


def crew_for(days, sprint):
    """Engineers on a story so its development fits a sprint (v2), and how long it then takes."""
    n = min(sprint["max_crew"], max(1, math.ceil(days / sprint["days"] - 1e-9)))
    dur = days if n == 1 else days * (1 + sprint["swarm_overhead"]) / n
    return n, dur


def build_tasks(stories_needed, est, key, done, ready, sprint, factor, extra):
    """Each story as the tasks people do (v7): its product work (a product manager, in sprints),
    then its engineering work (engineers, a crew for a story longer than a sprint). A story with
    one phase has one task. `extra` holds each task's rollovers in a forecast run."""
    tasks, last = {}, {}
    roll = sprint["days"] * sprint["rollover_sprint_fraction"]
    for sid, deps in stories_needed.items():
        if sid in done:
            continue
        e = est[sid]
        product, dev = e[f"product{key}"], e[f"dev{key}"]
        before = [("story", d) for d in deps]
        # Not ready because of an open question: the product manager and an engineer decide it
        # together first.
        if ready[sid]["openQuestions"]:
            days = sprint["decision_days"] * (factor if key == "With" else 1)
            tasks[(sid, "decide")] = {"story": sid, "kind": "joint", "roles": ["pm", "eng"], "dur": days, "deps": list(before)}
            before = before + [("task", (sid, "decide"))]
        if product > 0:
            # The product phase waits only for decisions; a story's design can start before the
            # work it depends on is built, except for product-only stories, which follow their needs.
            pdeps = before if dev <= 0 else [x for x in before if x[0] == "task"]
            tasks[(sid, "product")] = {"story": sid, "kind": "product", "roles": ["pm"],
                                       "dur": product + extra.get((sid, "product"), 0) * roll, "deps": pdeps, "sprint": True}
            last[sid] = (sid, "product")
        if dev > 0:
            crew, dur = crew_for(dev, sprint)
            ddeps = before + ([("task", (sid, "product"))] if product > 0 else [])
            tasks[(sid, "dev")] = {"story": sid, "kind": "dev", "roles": ["eng"] * crew,
                                   "dur": dur + extra.get((sid, "dev"), 0) * roll, "deps": ddeps, "sprint": True}
            last[sid] = (sid, "dev")
    # Point story dependencies at the last task of the story they wait for.
    for t in tasks.values():
        t["deps"] = [last[x] if kind == "story" else x for kind, x in t["deps"] if not (kind == "story" and x in done)]
    # Engineering work starts only when the product work it needs has been ready for two sprints
    # (ten working days): its own story's product work, and a product-only story it waits for.
    lead = sprint["pm_lead_days"]
    for t in tasks.values():
        t["lag"] = {}
        if not all(r == "eng" for r in t["roles"]):
            continue
        for d in t["deps"]:
            if tasks[d]["kind"] == "product":
                t["lag"][d] = lead
    return tasks, last


def parse_team(tables, order, errors):
    team = tables.get("team") or []
    if not team:
        errors.append("no Team table")
    people = []
    for role, count, _does in (r[:3] for r in team):
        is_pm = role.lower().startswith("product")
        for i in range(int(count)):
            people.append({"name": role if int(count) == 1 else f"{role} {i + 1}", "role": "pm" if is_pm else "eng"})
    return people


WAVE_TOKEN = re.compile(r"\bWave (\d+)\b")


def expand_waves(cell, groups, order):
    """Story IDs in a cell; "Wave N" means every story in main-path wave N (v4)."""
    ids = []
    for n in WAVE_TOKEN.findall(cell):
        for g in groups:
            if g["kind"] != "main":
                continue
            for r in g["rows"]:
                if r["name"].split(" ", 1)[0] == n:
                    ids += [s["id"] for s in r["stories"]]
    return ids + story_ids(WAVE_TOKEN.sub("", cell), order)


def story_needs(groups, tables, order, errors, done=()):
    stories = {s["id"]: s for g in groups for r in g["rows"] for s in r["stories"]}
    wave0 = [s["id"] for g in groups if g["kind"] == "main" for r in g["rows"][:1] for s in r["stories"]]
    needs = {}
    for story_cell, needs_cell in ((r[0], r[1]) for r in tables.get("story", [])):
        ids = story_ids(story_cell, order)
        if len(ids) != 1 or ids[0] not in stories:
            errors.append(f"Story dependencies: '{story_cell}' is not one story on the roadmap")
            continue
        deps = expand_waves(needs_cell, groups, order)
        for d in deps:
            # v7: a need that is already done is met (done stories are not in the waves).
            if d not in stories and d not in done:
                errors.append(f"{ids[0]} needs {d}, which is neither done nor on the roadmap")
        needs[ids[0]] = [d for d in deps if d in stories and d != ids[0]]
    for sid, deps in needs.items():
        for d in deps:
            if d not in needs:
                errors.append(f"{sid} needs {d}, which is not planned (add it to Story dependencies)")
    return needs, wave0


def team_plan(groups, tables, order, errors, people, needs, wave0, est, key,
              ready, sprint, factor, extra=None, light=False, early=None):
    """Plan the tasks for the team. Whenever people are free, the most urgent ready task (the one
    with the longest chain of work waiting on it) goes to whoever its roles need; a joint task
    needs the product manager and an engineer free at the same time."""
    stories = {s["id"]: s for g in groups for r in g["rows"] for s in r["stories"]}
    wave_of = {s["id"]: r["name"] for g in groups for r in g["rows"] for s in r["stories"]}
    done = {sid for sid in needs if stories[sid]["done"]}
    tasks, last = build_tasks(needs, est, key, done, ready, sprint, factor, extra or {})
    # Main path first (v2): side tracks and later work take only the time the main path cannot use.
    tier_of = {s["id"]: {"main": 0, "side": 1}.get(g["kind"], 2) for g in groups for r in g["rows"] for s in r["stories"]}
    # Within the main path, earlier steps of the journey first (v2): upload before extraction,
    # extraction before review, and so on, the way a product manager orders a sprint.
    step_of = {s["id"]: i for g in groups for i, r in enumerate(g["rows"]) for s in r["stories"]}
    # v6: the environments and staging are planned with the foundation (Early platform work).
    for sid in early or []:
        step_of[sid] = 1
    sd = sprint["days"]

    def sprint_end(t):
        return (math.floor(t / sd + 1e-9) + 1) * sd

    def can_start(tid, t):
        """Engineers pull a story at sprint planning, or during a sprint only if it can finish by
        the sprint's end (v2)."""
        if not tasks[tid].get("sprint"):
            return True
        at_boundary = abs(t / sd - round(t / sd)) < 1e-9
        return at_boundary or t + tasks[tid]["dur"] <= sprint_end(t) + 1e-9

    waiting = {tid: [o for o, t in tasks.items() if tid in t["deps"]] for tid in tasks}
    urgency = {}

    def chain(tid, seen=()):
        if tid in seen:
            errors.append(f"dependency loop through {tid[0]}")
            return 0
        if tid not in urgency:
            urgency[tid] = tasks[tid]["dur"] + max([tasks[o]["lag"].get(tid, 0) + chain(o, seen + (tid,)) for o in waiting[tid]] or [0])
        return urgency[tid]

    for tid in tasks:
        chain(tid)
    if errors:
        return None

    rank = {sid: i for i, sid in enumerate(stories)}
    start, finish, who = {}, {}, {}

    # Sprint refinement comes first when it is the only thing a story's development waits for:
    # a product manager refines a story as soon as an engineer could start it. They can still
    # hold a story up while in the middle of longer work, and the plan shows where.
    def waiting_only_on_product(tid):
        if tid[1] != "product" or (tid[0], "dev") not in tasks:
            return 0
        deps = [d for d in tasks[(tid[0], "dev")]["deps"] if d != tid]
        return 1 if all(d in finish and finish[d] + tasks[(tid[0], "dev")]["lag"].get(d, 0) <= t for d in deps) else 0
    free_at = [0.0] * len(people)
    todo = set(tasks)
    t = 0.0
    while todo:
        assigned = True
        while assigned:
            assigned = False
            ready = sorted((tid for tid in todo if all(d in finish and finish[d] + tasks[tid]["lag"].get(d, 0) <= t + 1e-9
                                                      for d in tasks[tid]["deps"])),
                           key=lambda x: (-waiting_only_on_product(x), tier_of[x[0]], step_of[x[0]] if tier_of[x[0]] == 0 else 0,
                                          -urgency[x], rank[x[0]], x[1]))
            for tid in ready:
                if not can_start(tid, t):
                    continue
                picked = []
                for role in tasks[tid]["roles"]:
                    free = [i for i, p in enumerate(people) if p["role"] == role and free_at[i] <= t and i not in picked]
                    if not free:
                        break
                    picked.append(min(free, key=lambda i: (free_at[i], i)))
                if len(picked) != len(tasks[tid]["roles"]):
                    continue
                start[tid], finish[tid], who[tid] = t, t + tasks[tid]["dur"], picked
                for i in picked:
                    free_at[i] = finish[tid]
                todo.discard(tid)
                assigned = True
                break
        if todo:
            lagged = [finish[d] + tasks[o]["lag"][d] for o in todo for d in tasks[o]["lag"] if d in finish]
            later = sorted({x for x in list(free_at) + list(finish.values()) + lagged + [sprint_end(t)] if x > t + 1e-9})
            if not later:
                errors.append("tasks that can never start: " + ", ".join(sorted({x[0] for x in todo})))
                return None
            t = later[0]

    def month(day):
        return int(day // DAYS_PER_MONTH) + 1

    if light:
        return {sid: finish[last[sid]] for sid in last}

    # A story's dates are its work, not the product manager's refinement before it (v2).
    story_start = {}
    for tid, st in start.items():
        sid = tid[0]
        if tid[1] == "product" and (sid, "dev") in tasks:
            continue
        story_start[sid] = min(story_start.get(sid, st), st)
    story_end = {sid: finish[last[sid]] for sid in last}

    # Where the product manager held a story up: its development was ready to start (everything it
    # waits for was done) but its sprint product work was not.
    blocked = []
    for sid in last:
        if (sid, "dev") in tasks and (sid, "product") in tasks:
            dev = tasks[(sid, "dev")]
            deps_done = max([finish[d] + dev["lag"].get(d, 0) for d in dev["deps"] if d != (sid, "product")] or [0.0])
            wait = finish[(sid, "product")] + dev["lag"].get((sid, "product"), 0) - deps_done
            if wait > 0.01:
                blocked.append({"id": sid, "days": round(wait, 2)})

    end = max(finish.values() or [0])
    owner_task = {sid: (sid, "dev") if (sid, "dev") in tasks else (sid, "product") for sid in last}
    planned = []
    for sid in sorted(last, key=lambda x: (story_start[x], rank[x])):
        main_people = who[owner_task[sid]]
        planned.append({
            "id": sid,
            "title": stories[sid]["title"],
            "size": stories[sid]["size"],
            "productDays": stories[sid]["productDays"],
            "engineeringDays": stories[sid]["engineeringDays"],
            "href": stories[sid]["href"],
            "issue": stories[sid]["issue"],
            "wave": wave_of[sid],
            "person": people[main_people[0]]["name"],
            "start": int(story_start[sid]) + 1,
            "end": math.ceil(story_end[sid]),
            "startMonth": month(story_start[sid]),
            "endMonth": month(max(story_end[sid] - 0.001, 0)),
        })
    task_rows = []
    for tid in sorted(start, key=lambda x: (start[x], rank[x[0]])):
        if tasks[tid]["dur"] <= 0:
            continue
        for i in who[tid]:
            task_rows.append({"story": tid[0], "kind": tasks[tid]["kind"], "wave": wave_of[tid[0]],
                              "person": people[i]["name"], "start": round(start[tid], 2), "end": round(finish[tid], 2)})
    milestones = []
    for name, when in ((r[0], r[1]) for r in tables.get("milestones", [])):
        ids = expand_waves(when, groups, order)
        missing = [i for i in ids if i not in story_end and i not in done]
        if missing or not ids:
            errors.append(f"milestone '{name}' needs {', '.join(missing) or 'a story'}, not planned")
            continue
        day = math.ceil(max([story_end.get(i, 0) for i in ids]))
        milestones.append({"name": name, "day": day, "month": month(max(day - 1, 0))})
    busy = [round(sum(finish[x] - start[x] for x in start if i in who[x]), 1) for i in range(len(people))]
    return {
        "daysPerMonth": DAYS_PER_MONTH,
        "people": [{"name": p["name"], "pm": p["role"] == "pm", "busyDays": b} for p, b in zip(people, busy)],
        "endDay": math.ceil(end),
        "months": month(math.ceil(end) - 1) if end else 0,
        "stories": planned,
        "tasks": task_rows,
        "crews": [{"id": tid[0], "crew": len(t["roles"]), "days": round(t["dur"], 2),
                   "sprints": math.ceil(t["dur"] / sd - 1e-9)}
                  for tid, t in tasks.items() if t.get("sprint") and len(t["roles"]) > 1],
        "longStories": [{"id": tid[0], "who": "engineers" if tid[1] == "dev" else "product manager",
                         "days": round(t["dur"], 2), "sprints": math.ceil(t["dur"] / sd - 1e-9)}
                        for tid, t in tasks.items()
                        if tid[1] in ("dev", "product") and t["dur"] > sd + 1e-9],
        "pmBlocked": sorted(blocked, key=lambda b: -b["days"]),
        "milestones": milestones,
        "notPlanned": [sid for sid in stories if sid not in needs],
    }


PRICES = "docs/process/api-prices.json"
INPUT_KINDS = ("input", "cache_read", "cache_write")


def input_mix(ledger):
    """The share of each kind of input token (fresh input, cache read, cache write), measured on the
    ledger's sessions whose by-kind charge and rates are recorded for a single model."""
    tot = dict.fromkeys(INPUT_KINDS, 0.0)
    for s in ledger["sessions"]:
        rates = s.get("rates_usd_per_million") or {}
        if len(rates) != 1:
            continue
        rate = next(iter(rates.values()))
        for k in INPUT_KINDS:
            if rate.get(k):
                tot[k] += s["by_kind_usd"][k] / rate[k] * 1e6
    whole = sum(tot.values())
    if not whole:
        fail("no session in the ledger records its tokens by kind, so the input mix cannot be measured")
    return {k: v / whole for k, v in tot.items()}, round(whole)


def token_projection(stories_by_id, needs, epics, model, done):
    """The projected token cost of the remaining planned stories when working with Claude Code
    (CORE-V1-E8-18 PR 3b, Nikhil, 30 Nov 2026): each remaining story's tokens in each phase are the
    average of the done stories with the same size in that phase (their build and rework tokens,
    each ledger request by its own phase), priced at the published API price list, plus the
    overhead for questions and process (kept until CORE-V1-E8-17). A size with no done story yet
    is scaled from the next smaller size by its days (L from M). Output tokens are priced at the
    output price; the rest at the input mix measured in the ledger (fresh input, cache reads,
    cache writes)."""
    import human_costs  # noqa: E402  (scripts/costs: the measured tokens per story and phase)
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    prices_cfg = json.load(open(PRICES, encoding="utf-8"))
    price = prices_cfg["models"][prices_cfg["projection_model"]]
    per = model["person_days_per_size"]
    stories = [{"id": sid, "productDays": per[st["product"]], "engineeringDays": per[st["engineering"]],
                "personDays": per[st["product"]] + per[st["engineering"]]} for sid, st in epics.items()]
    alloc = model.get("token_allocation", {}).get("areas", {})
    m = {(kind, field): human_costs.measured_by_phase(ledger, stories, alloc, field, (kind,))
         for kind in ("build", "rework") for field in ("tokens", "output_tokens")}
    tokens = human_costs.measured_by_phase(ledger, stories, alloc, "tokens")
    mix, mix_tokens = input_mix(ledger)
    input_price = sum(mix[k] * price[k] for k in INPUT_KINDS)

    def usd(toks, out):
        return ((toks - out) * input_price + out * price["output"]) / 1e6

    def got(kind, field, side, sid):
        return (m[(kind, field)][side].get(sid, {}).get("cost") or 0)

    sizes = [z for z in ("XS", "S", "M", "L") if z in per]
    by_size = {}
    for side in ("product", "engineering"):
        rows = {}
        for z in sizes:
            ids = [sid for sid, t in tokens[side].items()
                   if sid in done and (t["cost"] or 0) > 0 and epics[sid][side] == z]
            if not ids:
                continue
            r = {"stories": len(ids), "basis": "average"}
            for kind in ("build", "rework"):
                tk = sum(got(kind, "tokens", side, i) for i in ids) / len(ids)
                out = sum(got(kind, "output_tokens", side, i) for i in ids) / len(ids)
                r[kind] = {"tokens": round(tk), "outputTokens": round(out), "usd": round(usd(tk, out), 4)}
            rows[z] = r
        for i, z in enumerate(sizes):
            if z in rows:
                continue
            smaller = next((y for y in reversed(sizes[:i]) if y in rows and rows[y]["basis"] == "average"), None)
            if not smaller:
                fail(f"no done story with a {side} size of {z} or smaller to project from")
            f = per[z] / per[smaller]
            rows[z] = {"stories": 0, "basis": f"scaled from {smaller}"}
            for kind in ("build", "rework"):
                b = rows[smaller][kind]
                rows[z][kind] = {"tokens": round(b["tokens"] * f), "outputTokens": round(b["outputTokens"] * f),
                                 "usd": round(b["usd"] * f, 4)}
        for r in rows.values():
            r["tokens"] = r["build"]["tokens"] + r["rework"]["tokens"]
            r["outputTokens"] = r["build"]["outputTokens"] + r["rework"]["outputTokens"]
            r["usd"] = round(r["build"]["usd"] + r["rework"]["usd"], 4)
        by_size[side] = rows
    overhead = model["tokens"]["overhead"]
    by_story = {}
    for sid in needs:
        st = epics[sid]
        b = {"usd": {}, "tokens": {}, "build": {}, "rework": {}, "buildTokens": {}, "reworkTokens": {}}
        for side in ("product", "engineering"):
            r = by_size[side][st[side]] if st[side] != "none" else None
            b["tokens"][side] = round(r["tokens"] * (1 + overhead)) if r else 0
            b["buildTokens"][side] = round(r["build"]["tokens"] * (1 + overhead)) if r else 0
            b["reworkTokens"][side] = round(r["rework"]["tokens"] * (1 + overhead)) if r else 0
            b["build"][side] = round(r["build"]["usd"] * (1 + overhead), 2) if r else 0.0
            b["rework"][side] = round(r["rework"]["usd"] * (1 + overhead), 2) if r else 0.0
            b["usd"][side] = round(b["build"][side] + b["rework"][side], 2)
        by_story[sid] = b
    product = sum(b["usd"]["product"] for b in by_story.values())
    engineering = sum(b["usd"]["engineering"] for b in by_story.values())
    so_far = sum((r["cost_usd"] if r["cost_usd"] is not None else 0) for r in ledger["requests"])
    return {"bySize": by_size, "byStory": by_story, "overhead": overhead,
            "prices": {"model": prices_cfg["projection_model"], "asOf": prices_cfg["as_of"],
                       "source": prices_cfg["source"], "perMillion": price},
            "inputMix": {k: round(v, 4) for k, v in mix.items()}, "inputMixTokens": mix_tokens,
            "projectedTokens": sum(b["tokens"]["product"] + b["tokens"]["engineering"] for b in by_story.values()),
            "soFar": round(so_far, 2), "projectedProduct": round(product, 2),
            "projectedEngineering": round(engineering, 2), "projected": round(product + engineering, 2)}


def plan_cost(est, needs, plan, plan_cc, rates, stories_by_id, epics, model, done):
    """The cost of each plan (v5): the work (product days at the product manager rate, engineering
    days at the engineer rate) and the team over the plan's length (everyone paid every working
    day, busy or not), plus, with Claude Code, the projected tokens."""
    pm, eng = rates["product_manager"], rates["engineer"]
    out = {"rates": {"productManager": pm, "engineer": eng},
           "tokens": token_projection(stories_by_id, needs, epics, model, done)}
    for key, p in (("Without", plan), ("With", plan_cc)):
        product = sum(est[s][f"product{key}"] for s in needs)
        dev = sum(est[s][f"dev{key}"] for s in needs)
        people = p["people"]
        n_pm = sum(1 for x in people if x["pm"])
        n_eng = len(people) - n_pm
        out[key] = {
            "productDays": round(product, 2), "devDays": round(dev, 2),
            "work": round(product * pm + dev * eng),
            "team": round((n_pm * pm + n_eng * eng) * p["endDay"]),
            "teamDays": p["endDay"], "productManagers": n_pm, "engineers": n_eng,
        }
    out["Without"]["total"] = out["Without"]["team"]
    out["With"]["total"] = round(out["With"]["team"] + out["tokens"]["projected"])
    return out


def forecast(common, key, ready, sprint, factor, tables, order, wave0, base, early=None):
    """Simulate rollovers (v2): in each run every engineering story rolls over once or twice at
    the stated rates, keeping its crew one more sprint each time. Each milestone gets the day it
    lands on if nothing rolls over, the day half the runs beat (P50) and nine in ten (P90)."""
    groups, tables_, order_, errors, people, needs, wave0_, est = common
    rates = sprint["rollover_rates"]
    rng = random.Random(sprint["seed"] + (0 if key == "Without" else 1))
    stories = list(needs)
    milestones = []
    for name, when in ((r[0], r[1]) for r in tables.get("milestones", [])):
        ids = expand_waves(when, groups, order)
        milestones.append((name, ids))
    runs = {name: [] for name, _ in milestones}
    ends = []
    for _ in range(sprint["runs"]):
        extra = {}
        for sid in stories:
            # v7: each story's product work rolls over by the product manager rule (again and
            # again, v6), its engineering work by the engineering rates.
            k = 0
            while rng.random() < sprint["pm_rollover_rate"]:
                k += 1
            extra[(sid, "product")] = k
            x = rng.random()
            extra[(sid, "dev")] = 2 if x < rates["twice"] else 1 if x < rates["twice"] + rates["once"] else 0
        story_end = team_plan(*common, key, ready, sprint, factor, extra=extra, light=True, early=early)
        if story_end is None:
            return None
        for name, ids in milestones:
            runs[name].append(max(story_end.get(i, 0) for i in ids))
        ends.append(max(story_end.values()))

    def pct(xs, p):
        xs = sorted(xs)
        return math.ceil(xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))])

    def month(day):
        return int(max(day - 1, 0) // DAYS_PER_MONTH) + 1

    out = []
    base_ms = {m["name"]: m for m in base["milestones"]}
    for name, _ in milestones:
        d0 = base_ms[name]["day"]
        p50, p90 = pct(runs[name], 0.5), pct(runs[name], 0.9)
        out.append({"name": name, "day": d0, "month": month(d0), "p50": p50, "p50Month": month(p50),
                    "p90": p90, "p90Month": month(p90)})
    e50, e90 = pct(ends, 0.5), pct(ends, 0.9)
    return {"milestones": out, "end": {"day": base["endDay"], "p50": e50, "p90": e90,
                                       "month": month(base["endDay"]), "p50Month": month(e50), "p90Month": month(e90)},
            "runs": sprint["runs"]}


def done_so_far(epics, cost_model, v7, issues):
    """v7: every done story, in the week its work was done (Nikhil, 29 Nov 2026): a closed issue
    in the week it closed; a backfilled story in the week its work was recorded in the ledger;
    an AutoRep story built without an issue on its stated day."""
    per = v7["person_days_per_size"]
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    last_row = {}
    for r in ledger["requests"]:
        last_row[r["area"]] = max(last_row.get(r["area"], ""), r["ts"][:10])
    out = {}
    for d in cost_model["done"]["stories"]:
        if d["id"] in epics:
            out[d["id"]] = {"date": d["closed"], "how": "issue closed", "issue": d["issue"]}
    for sid, day in v7["done_without_issue"]["stories"].items():
        out[sid] = {"date": day, "how": "built, no issue (AutoRep)", "issue": None}
    areas = v7["backfilled_ledger_areas"]
    pending_00 = []
    for sid, st in epics.items():
        # A backfilled story keeps the date its work was done, even once its issue is closed
        # (its issue was closed after the work, in CORE-V1-E8-18's costs PR).
        if not st["backfilled"] or (sid in out and out[sid]["how"] != "issue closed"):
            continue
        closed_issue = out.get(sid, {}).get("issue")
        if sid in areas["stories"]:
            day = last_row.get(areas["stories"][sid])
        elif sid.endswith("-00"):
            out.pop(sid, None)
            pending_00.append(sid)
            continue
        else:
            day = last_row.get(areas["design"].get(sid.split("-")[0], ""))
        if not day:
            fail(f"{sid} is backfilled but its work has no date in the ledger")
        out[sid] = {"date": day, "how": "backfilled", "issue": closed_issue or issues.get(sid)}
    written = v7["epic_written"]["dates"]
    for sid in pending_00:
        epic = PRODUCTS.epic_of(sid)
        firsts = [v["date"] for k, v in out.items() if PRODUCTS.epic_of(k) == epic]
        days = [x for x in [written.get(epic)] + firsts if x]
        if not days:
            fail(f"{sid}: no date for when its epic was written")
        out[sid] = {"date": min(days), "how": "backfilled", "issue": issues.get(sid)}
    first = date.fromisoformat(v7["dates"]["first_week"])
    start = date.fromisoformat(v7["dates"]["plan_start"])
    weeks = []
    w = first
    while w < start:
        weeks.append({"start": w.isoformat(), "stories": []})
        w = date.fromordinal(w.toordinal() + 7)
    for sid, d in sorted(out.items(), key=lambda kv: (kv[1]["date"], kv[0])):
        st = epics[sid]
        day = date.fromisoformat(d["date"])
        i = min(max((day - first).days // 7, 0), len(weeks) - 1)
        issue = d["issue"]
        weeks[i]["stories"].append({
            "id": sid, "title": st["title"], "size": f"product {st['product']} · engineering {st['engineering']}",
            "productDays": per[st["product"]], "engineeringDays": per[st["engineering"]],
            "date": d["date"], "how": d["how"], "issue": issue,
            "href": f"https://github.com/{REPO}/issues/{issue}" if issue else None,
        })
    for wk in weeks:
        wk["productDays"] = sum(s["productDays"] for s in wk["stories"])
        wk["engineeringDays"] = sum(s["engineeringDays"] for s in wk["stories"])
    allst = [s for wk in weeks for s in wk["stories"]]
    return set(out), {
        "firstWeek": v7["dates"]["first_week"], "planStart": v7["dates"]["plan_start"], "why": v7["dates"]["why"],
        "weeks": weeks,
        "totals": {"stories": len(allst), "productDays": sum(s["productDays"] for s in allst),
                   "engineeringDays": sum(s["engineeringDays"] for s in allst),
                   "byHow": {h: sum(1 for s in allst if s["how"] == h) for h in dict.fromkeys(s["how"] for s in allst)}},
    }


def main(argv):
    model = json.load(open(MODEL, encoding="utf-8"))
    v7 = json.load(open(V7_MODEL, encoding="utf-8"))
    for k in ("person_days_per_size", "estimates", "sprint", "rates", "tokens"):
        model[k] = v7[k]
    per_size = model["person_days_per_size"]
    epics = parse_epics()
    order = list(epics)
    unsized = [sid for sid, s in epics.items() if not s["product"]]
    if unsized:
        fail("stories without a Sizes line: " + ", ".join(unsized))

    issues = saved_issues()
    if "--offline" not in argv:
        try:
            issues.update(fetch_issues())
        except Exception as e:  # no gh, no network: keep the saved numbers
            print(f"Could not read issues ({e}); using saved issue numbers.", file=sys.stderr)
    issues.update({d["id"]: d["issue"] for d in model["done"]["stories"]})
    done, done_data = done_so_far(epics, model, v7, issues)

    method, risks, groups, errors, tables = [], [], [], [], {}
    version = {"id": "v8", "adds": [], "gaps": []}
    early_ids = []
    for section in parse_roadmap(open(ROADMAP, encoding="utf-8").read()):
        heading = section["heading"]
        if heading.startswith("How it was worked out"):
            for item in bullets(section["lines"]):
                m = re.match(r"\*\*(.+?):\*\*\s*(.*)", item)
                method.append({"label": m.group(1), "text": m.group(2)} if m else {"label": "", "text": item})
            continue
        if heading.startswith("Risks"):
            risks = bullets(section["lines"])
            continue
        if heading.startswith("What this version adds"):
            version["adds"] = bullets(section["lines"])
            continue
        if heading.startswith("Gaps found"):
            version["gaps"] = bullets(section["lines"])
            continue
        if heading.startswith("Early platform work"):
            early_ids = story_ids(" ".join(bullets(section["lines"])), order)
            continue
        if heading.startswith(("Team", "Story dependencies", "Milestones")):
            tables[heading.split()[0].lower()] = table(section["lines"])[1]
            continue
        kind = next((v for k, v in SECTIONS.items() if heading.startswith(k)), None)
        if not kind:
            continue
        header, rows = table(section["lines"])
        if not header:
            errors.append(f"section '{heading}' has no table")
            continue
        title = re.sub(r"\s*\(.*\)\s*$", "", heading)
        group = {"kind": kind, "title": title, "reasonLabel": header[-1], "rows": []}
        for cells in rows:
            if len(cells) != len(header):
                errors.append(f"row '{cells[0]}' has {len(cells)} cells, expected {len(header)}")
                continue
            col = {h.lower(): c for h, c in zip(header, cells)}
            name, story_cell, reason = cells[0], cells[1], cells[-1]
            days_cell, value = col.get("days", ""), col.get("value", "")
            stories, seen = [], set()
            for sid in story_ids(story_cell, order):
                if sid in seen:
                    continue
                seen.add(sid)
                story = epics.get(sid)
                if not story:
                    errors.append(f"{sid} in '{name}' is not in an epics file")
                    continue
                if sid in done:
                    errors.append(f"{sid} in '{name}' is done: done stories are shown by week, not in the waves")
                    continue
                pd, ed = per_size[story["product"]], per_size[story["engineering"]]
                issue = issues.get(sid)
                href = (f"https://github.com/{REPO}/issues/{issue}" if issue
                        else f"https://github.com/{REPO}/issues?q={quote(f'is:issue [{sid}]')}")
                stories.append({"id": sid, "title": story["title"],
                                "size": f"product {story['product']} · engineering {story['engineering']}",
                                "productDays": pd, "engineeringDays": ed, "days": pd + ed,
                                "done": False, "issue": issue, "href": href})
            total = sum(s["days"] for s in stories)
            stated = re.match(r"\s*(\d+)", days_cell)
            if stated and int(stated.group(1)) != total:
                errors.append(f"'{name}' says {stated.group(1)} days; its stories' two sizes add up to {total}")
            group["rows"].append({"name": name, "value": value, "reason": reason, "days": total,
                                  "remainingDays": total, "stories": stories})
        group["days"] = sum(r["days"] for r in group["rows"])
        group["remainingDays"] = group["days"]
        group["storyCount"] = sum(len(r["stories"]) for r in group["rows"])
        said = stated_days(heading)
        if said is not None and said != group["days"]:
            errors.append(f"'{heading}' says {said} person-days; its stories add up to {group['days']}")
        groups.append(group)

    all_stories = [s for g in groups for r in g["rows"] for s in r["stories"]]
    ids = [s["id"] for s in all_stories]
    for sid in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"{sid} is listed more than once")
    for sid in order:
        if not sid.startswith("AUTOREP-") and sid not in done and sid not in ids:
            errors.append(f"{sid} is neither done nor on the roadmap")
    if not groups:
        errors.append("no waves or groups found")
    if errors:
        fail("\n  ".join(["ROADMAP.md does not match the epics files:"] + errors))

    stories_by_id = {s["id"]: s for s in all_stories}
    people = parse_team(tables, order, errors)
    needs, wave0 = story_needs(groups, tables, order, errors, done)
    est = story_estimates(stories_by_id, model)
    for sid, s in stories_by_id.items():
        s["estimates"] = est[sid]
    ready = readiness(list(stories_by_id))
    sprint = model["sprint"]
    factor = model["estimates"]["with_claude_code_factor"]["development"]
    plan = plan_cc = None
    common = (groups, tables, order, errors, people, needs, wave0, est)
    if not errors:
        plan = team_plan(*common, "Without", ready, sprint, factor, early=early_ids)
    if not errors:
        plan_cc = team_plan(*common, "With", ready, sprint, factor, early=early_ids)
    forecasts = {}
    if not errors:
        forecasts = {"Without": forecast(common, "Without", ready, sprint, factor, tables, order, wave0, plan, early_ids),
                     "With": forecast(common, "With", ready, sprint, factor, tables, order, wave0, plan_cc, early_ids)}
    if errors:
        fail("\n  ".join(["ROADMAP.md's team plan does not hold together:"] + errors))

    data = {
        "updated": date.today().isoformat(),
        "version": version,
        "source": ROADMAP,
        "personDaysPerSize": per_size,
        "method": method,
        "risks": risks,
        "done": done_data,
        "plan": plan,
        "planWithClaudeCode": plan_cc,
        "forecast": forecasts,
        "cost": plan_cost(est, needs, plan, plan_cc, model["rates"], stories_by_id, epics, model, done),
        "sprint": {k: sprint[k] for k in ("days", "max_crew", "swarm_overhead", "rollover_rates", "runs",
                                           "decision_days", "why", "swarm_why", "rollover_why", "decision_why",
                                           "rollover_sprint_fraction", "pm_lead_days", "pm_lead_why",
                                           "pm_rollover_why")},
        "tokensModel": {"why": model["tokens"]["why"], "overhead": model["tokens"]["overhead"]},
        "readiness": [{"id": sid, **r} for sid, r in ready.items() if not r["ready"] and sid in needs],
        "estimatesModel": {k: model["estimates"][k] for k in ("source", "with_claude_code_factor", "with_claude_code_why")},
        "estimateTotals": {k: sum(e[k] for e in est.values()) for k in
                           ("productWithout", "productWith", "devWithout", "devWith")},
        "groups": groups,
        "totals": {
            "stories": len(all_stories) + done_data["totals"]["stories"],
            "days": sum(s["days"] for s in all_stories) + done_data["totals"]["productDays"] + done_data["totals"]["engineeringDays"],
            "doneStories": done_data["totals"]["stories"],
            "remainingStories": len(all_stories),
            "remainingDays": sum(s["days"] for s in all_stories),
            "remainingProductDays": sum(s["productDays"] for s in all_stories),
            "remainingEngineeringDays": sum(s["engineeringDays"] for s in all_stories),
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// Generated by scripts/site/roadmap_v8.py from docs/process/roadmap/v8/ROADMAP.md (CORE-V1-E8-19).\n")
        f.write("// Do not edit: change ROADMAP.md or the epics files, then run `npm run roadmap:v8`.\n\n")
        f.write("export const roadmap = ")
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
        f.write(" as const;\n")
    when = {s["id"]: s for s in plan["stories"]}
    when_cc = {s["id"]: s for s in plan_cc["stories"]}
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["story", "title", "issue", "product_size", "engineering_size", "wave",
                    "product_days_without_claude_code", "product_days_with_claude_code",
                    "dev_days_without_claude_code", "dev_days_with_claude_code",
                    "month_without_claude_code", "month_with_claude_code"])
        for g in groups:
            for r in g["rows"]:
                for s in r["stories"]:
                    e, st = s["estimates"], epics[s["id"]]
                    a, b = when.get(s["id"]), when_cc.get(s["id"])
                    w.writerow([s["id"], s["title"], s["issue"] or "", st["product"], st["engineering"], r["name"],
                                e["productWithout"], e["productWith"], e["devWithout"], e["devWith"],
                                f"{a['startMonth']}-{a['endMonth']}" if a else "not planned",
                                f"{b['startMonth']}-{b['endMonth']}" if b else "not planned"])
    t = data["totals"]
    print(f"Roadmap v8: {t['stories']} stories, {t['days']} person-days; {t['doneStories']} done, "
          f"{t['remainingStories']} to do ({t['remainingProductDays']} product + {t['remainingEngineeringDays']} engineering days). Wrote {OUT}")
    print(f"Team plan: {len(plan['people'])} people, {plan['months']} months ({plan['endDay']} working days); "
          f"not planned: {', '.join(plan['notPlanned']) or 'none'}")
    for m, mc in zip(plan["milestones"], plan_cc["milestones"]):
        print(f"  without Claude Code month {m['month']} (day {m['day']}), with month {mc['month']} (day {mc['day']}): {m['name']}")
    print(f"With Claude Code: {plan_cc['months']} months ({plan_cc['endDay']} working days). Wrote {CSV_OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
