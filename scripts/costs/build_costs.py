"""Roll the token ledger up into the cost table on the site and in the docs.

Reads docs/process/token-ledger.json and writes:
- app/how-its-built/costs.ts      the data behind "Token Costs" on How It's Built
- docs/process/TOKEN-COSTS.md     the same table as a document

Definitions
- Build: work that produced something kept.
- Rework: work that changed or fixed something already delivered for the same
  story, because a requirement changed or a mistake was found.
- Scaffolding: work tied to no story: questions, discovery, tooling, process.
- Token yield (per story): build tokens divided by build plus rework tokens.
  100% means everything spent on the story was kept the first time.

Product and Engineering (CORE-V1-E8-16; by phase since CORE-V1-E8-18, 30 Nov 2026): every ledger
request carries its phase, product, engineering or mixed (with its productShare), and counts toward
that side. docs/process/token-classes.json only places areas that name no epic on a row. So far comes
from the ledger; projected comes from the latest roadmap's cost by story, read from
app/how-its-built/total-cost.ts (each remaining story's product and engineering tokens, from roadmap v7).
Scaffolding is shown as "pre-requisites" under each side.

Run from the repo root:  npm run costs   (after `npm run total-cost` when the roadmap changes)
"""
import json
import os
import re
import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import products  # noqa: E402  (naming rules: CORE-V1-E0-55)

LEDGER = "docs/process/token-ledger.json"
CLASSES = "docs/process/token-classes.json"
TOTAL_COST = "app/how-its-built/total-cost.ts"
SIDES = ("product", "engineering")


def split_shared(rows, names, story_days, story_titles):
    """A ledger entry that names several stories ("IDENTITY-V1-E1-09, EXTRACTION-V1-E3-07, …", built
    together in one request) is shared over them by their two sizes, each share on its own story and
    so in its own epic (Nikhil on PR #363); the rows' totals do not change. Returns the rows to roll
    up by story and the story names for the shares; each share keeps its request's phase. Pure: the ledger is not changed."""
    import human_costs  # noqa: E402  (same folder: the parser of a ledger entry's story IDs)
    known = list(story_days)
    names = dict(names)
    out = []
    for r in rows:
        ids = [] if r["kind"] == "scaffolding" else human_costs.ledger_story_ids(names.get(r["area"], ""), known)
        if len(ids) < 2:
            out.append(r)
            continue
        weights = [story_days[i] or 0 for i in ids]
        if not sum(weights):
            weights = [1] * len(ids)
        for sid, w in zip(ids, weights):
            share = w / sum(weights)
            out.append({**r, "area": sid, "tokens": r["tokens"] * share,
                        "cost_usd": None if r["cost_usd"] is None else r["cost_usd"] * share, "sharedFrom": r["area"]})
            # A share takes its story's own name, also where the entry's key is one of its stories.
            if sid not in names or sid == r["area"]:
                names[sid] = f"{sid} · {story_titles.get(sid, '')}".rstrip(" ·")
    return out, names


def money(x):
    return None if x is None else round(x, 2)


PHASES = ("product", "engineering", "mixed")


def product_share(row):
    """The Product share (0 to 1) of a ledger request, from its phase (CORE-V1-E8-18 AC6); Engineering
    gets the rest. A mixed request carries its productShare (0.5, or a pre-requisite's share by subject).
    Stops on a request with no phase."""
    phase = row.get("phase")
    if phase not in PHASES:
        raise SystemExit(f"costs: request {row['session']}#{row['n']} has no phase (product, engineering or mixed) in {LEDGER}")
    if phase == "mixed":
        share = row.get("productShare")
        if share is None or not 0 < share < 1:
            raise SystemExit(f"costs: mixed request {row['session']}#{row['n']} needs a productShare between 0 and 1")
        return share
    return 1.0 if phase == "product" else 0.0


def side_tokens(b, side):
    """A remaining story's projected tokens on one side: per phase since roadmap v7
    (CORE-V1-E8-18, `tokensBySide`), else all of it on its owner's side (roadmaps up to v6)."""
    if "tokensBySide" in b:
        return b["tokensBySide"].get(side, 0)
    return b["tokens"] if b.get("owner") == side else 0


def by_side(rows, names, overhead, projected):
    """Product and Engineering, each so far (stories and pre-requisites) and projected. Each request
    counts toward a side by its own phase, so one story can sit on both sides. Pure."""
    out = {}
    for side in SIDES:
        def part(r):
            p = product_share(r)
            return p if side == "product" else 1 - p

        stories = []
        for key, name in names.items():
            mine = [(r, part(r)) for r in rows if r["area"] == key and r["kind"] != "scaffolding"]
            mine = [(r, w) for r, w in mine if w > 0]
            if not mine:
                continue
            def tot(kind, field):
                return sum((r[field] or 0) * w for r, w in mine if r["kind"] == kind)
            bt, rt = tot("build", "tokens"), tot("rework", "tokens")
            bc, rc = tot("build", "cost_usd"), tot("rework", "cost_usd")
            stories.append({
                "key": key, "name": name,
                "tokens": round(bt + rt), "buildCost": money(bc),
                "reworkCost": money(rc), "totalCost": money(bc + rc),
                "yield": round(100 * bt / (bt + rt)) if bt + rt else None,
                "pending": any(r["cost_usd"] is None for r, _ in mine),
                "raw": bc + rc,
            })
        prereq = []
        for area in dict.fromkeys(r["area"] for r in rows if r["kind"] == "scaffolding"):
            mine = [(r, part(r)) for r in rows if r["area"] == area and r["kind"] == "scaffolding"]
            mine = [(r, w) for r, w in mine if w > 0]
            if mine:
                prereq.append({"name": area, "requests": len(mine),
                               "tokens": round(sum(r["tokens"] * w for r, w in mine)),
                               "cost": sum((r["cost_usd"] or 0) * w for r, w in mine)})
        out[side] = {"stories": stories, "prereq": prereq}

    # Tool overhead belongs to no request: it is shared in proportion to what each side measured.
    measured = {side: sum(s["raw"] for s in out[side]["stories"]) + sum(a["cost"] for a in out[side]["prereq"])
                for side in SIDES}
    whole = sum(measured.values())
    for side in SIDES:
        o = out[side]
        if overhead:
            o["prereq"].append({"name": "Tool overhead (background calls), shared in proportion", "requests": 0,
                                "tokens": 0, "cost": overhead * measured[side] / whole if whole else 0})
        story_cost = sum(s.pop("raw") for s in o["stories"])
        prereq_cost = sum(a["cost"] for a in o["prereq"])
        for a in o["prereq"]:
            a["cost"] = money(a["cost"])
        remaining = sorted((b for b in projected if side_tokens(b, side) > 0), key=lambda b: b["id"])
        o["storyTotals"] = {"tokens": sum(s["tokens"] for s in o["stories"]), "cost": money(story_cost),
                            "buildCost": money(sum(s["buildCost"] for s in o["stories"])),
                            "reworkCost": money(sum(s["reworkCost"] for s in o["stories"])),
                            "pending": any(s["pending"] for s in o["stories"])}
        o["prereqTotals"] = {"requests": sum(a["requests"] for a in o["prereq"]),
                             "tokens": sum(a["tokens"] for a in o["prereq"]), "cost": money(prereq_cost)}
        o["projected"] = [{"id": b["id"], "title": b["title"], "size": b["size"], "issue": b["issue"],
                           "cost": side_tokens(b, side)} for b in remaining]
        o["soFar"] = money(story_cost + prereq_cost)
        o["projectedCost"] = money(sum(side_tokens(b, side) for b in remaining))
        o["projectedStories"] = len(remaining)
        o["total"] = money(story_cost + prereq_cost + sum(b["tokens"] for b in remaining))
    return out


EXTRA_ROWS = {"AUTOREP": "AutoRep V1", "MVP2": "V2 stories"}


def epic_of(area, classes):
    """The Token Costs row of a story area: the first epic its key names (SERVICEKIT-V1-E0-07 -> CORE-V1-E0;
    AutoRep's stories share one row), else the 'epics' map."""
    epic = products.epic_of(area)
    if epic:
        return "AUTOREP" if epic.startswith("AUTOREP-") else epic
    entry = classes.get("epics", {}).get(area)
    if entry is None:
        raise SystemExit(f"costs: story area {area!r} names no epic; add it under 'epics' in {CLASSES}")
    return entry["epic"]


def by_epic(rows, classes, sides, projected, epic_names):
    """One row per epic (CORE-V1-E8-16, Nikhil's layout of 27 Nov 2026): for Product and Engineering,
    actuals (tokens, build, rework, total) and projected (total, and since roadmap v7 its tokens, build
    and rework, CORE-V1-E8-18 PR 3b), then a grand total. A cell with no data is None ("—" on the page). The
    pre-requisites are one row, with no build/rework split and no projection. Pure."""
    def blank():
        return {"tokens": 0.0, "build": 0.0, "rework": 0.0, "any": False}

    acc, proj = {}, {}
    for r in rows:
        if r["kind"] == "scaffolding":
            continue
        epic, p = epic_of(r["area"], classes), product_share(r)
        for side, w in (("product", p), ("engineering", 1 - p)):
            if w == 0:
                continue
            a = acc.setdefault((epic, side), blank())
            a["tokens"] += r["tokens"] * w
            a[r["kind"]] += (r["cost_usd"] or 0) * w
            a["any"] = True
    detail = {}
    for b in projected:
        for side in SIDES:
            if side_tokens(b, side) > 0:
                proj[(b["epic"], side)] = proj.get((b["epic"], side), 0) + side_tokens(b, side)
                # Tokens, build and rework of the projection (roadmap v7 on, CORE-V1-E8-18 PR 3b).
                d = b.get("tokenDetail", {}).get(side)
                if d:
                    acc_d = detail.setdefault((b["epic"], side), {"tokens": 0, "build": 0.0, "rework": 0.0})
                    for k in acc_d:
                        acc_d[k] += d[k]

    def cell(epic, side):
        a = acc.get((epic, side))
        actual = None if not a else {"tokens": round(a["tokens"]), "build": money(a["build"]),
                                     "rework": money(a["rework"]), "total": money(a["build"] + a["rework"])}
        projected_total = money(proj[(epic, side)]) if (epic, side) in proj else None
        d = detail.get((epic, side))
        parts = None if not d else {"tokens": round(d["tokens"]), "build": money(d["build"]), "rework": money(d["rework"])}
        return {"actual": actual, "projected": projected_total, "projectedParts": parts}

    def grand(row):
        actual = [row[s]["actual"]["total"] for s in SIDES if row[s]["actual"]]
        projected_ = [row[s]["projected"] for s in SIDES if row[s]["projected"] is not None]
        a = money(sum(actual)) if actual else None
        p = money(sum(projected_)) if projected_ else None
        return {"actual": a, "projected": p, "total": money((a or 0) + (p or 0))}

    keys = {e for e, _ in acc} | {e for e, _ in proj}
    order = sorted((k for k in keys if products.epic_of(k) and k not in EXTRA_ROWS), key=products.epic_sort_key)
    order += [k for k in EXTRA_ROWS if k in keys]
    out = []
    for epic in order:
        row = {"key": epic, "name": EXTRA_ROWS.get(epic) or f"{epic} · {epic_names.get(epic, '')}".rstrip(" ·")}
        for side in SIDES:
            row[side] = cell(epic, side)
        row["grand"] = grand(row)
        out.append(row)

    prereq = {"key": "PREREQ", "name": "Pre-requisites"}
    for side in SIDES:
        t = sides[side]["prereqTotals"]
        prereq[side] = {"actual": {"tokens": t["tokens"], "build": None, "rework": None, "total": t["cost"]},
                        "projected": None, "projectedParts": None}
    prereq["grand"] = grand(prereq)

    total = {"key": "TOTAL", "name": "Total"}
    for side in SIDES:
        rows_ = out + [prereq]
        acts = [x[side]["actual"] for x in rows_ if x[side]["actual"]]
        projs = [x[side]["projected"] for x in rows_ if x[side]["projected"] is not None]
        st = sides[side]
        # From the unrounded side totals, so the line adds up to the cent.
        total[side] = {"actual": {"tokens": sum(a["tokens"] for a in acts),
                                  "build": st["storyTotals"]["buildCost"],
                                  "rework": st["storyTotals"]["reworkCost"],
                                  "total": st["soFar"]},
                       "projected": money(sum(projs)) if projs else None}
        parts = [x[side]["projectedParts"] for x in rows_ if x[side].get("projectedParts")]
        total[side]["projectedParts"] = None if not parts else {
            "tokens": sum(p["tokens"] for p in parts), "build": money(sum(p["build"] for p in parts)),
            "rework": money(sum(p["rework"] for p in parts))}
    total["grand"] = grand(total)
    return {"rows": out, "prereq": prereq, "total": total}


def projection_notes(total_cost, grid):
    """The figures behind the projection notes on Token Costs: the price list, the input mix, the
    overhead, how many done stories each size's average rests on, and the share of rework, actual
    and projected, on each side. Pure."""
    m = total_cost["projected"].get("tokenModel")
    if not m:
        return None
    t = grid["total"]
    share = {}
    for side in SIDES:
        a, p = t[side]["actual"], t[side].get("projectedParts")
        share[side] = {
            "actual": round(100 * a["rework"] / (a["build"] + a["rework"])) if a and (a["build"] or 0) + (a["rework"] or 0) else None,
            "projected": round(100 * p["rework"] / (p["build"] + p["rework"])) if p and p["build"] + p["rework"] else None,
        }
    sizes = {side: [{"size": z, "stories": r["stories"], "basis": r["basis"], "tokens": r["tokens"]}
                    for z, r in m["bySize"][side].items()] for side in SIDES}
    details = [d for b in total_cost["projected"]["byStory"] for d in b.get("tokenDetail", {}).values()]
    bt = sum(d.get("buildTokens", 0) for d in details)
    rt = sum(d.get("reworkTokens", 0) for d in details)
    totals = {"cost": money(sum(d["build"] + d["rework"] for d in details)), "tokens": bt + rt,
              "buildCost": money(sum(d["build"] for d in details)), "reworkCost": money(sum(d["rework"] for d in details)),
              "storyYield": round(100 * bt / (bt + rt)) if bt + rt else None}
    return {"totals": totals, "prices": m["prices"], "inputMix": m["inputMix"], "inputMixTokens": m["inputMixTokens"],
            "overhead": m["overhead"], "projectedTokens": m["projectedTokens"], "projected": m["projected"],
            "reworkShare": share, "sizes": sizes}


def read_ts(path):
    """The JSON object in a generated TypeScript data file."""
    text = open(path, encoding="utf-8").read()
    body = text[text.index("= ") + 2:]
    return json.loads(body[: body.rindex("}") + 1])


def main():
    ledger = json.load(open(LEDGER))
    rows = ledger["requests"]
    classes = json.load(open(CLASSES, encoding="utf-8"))
    # Every V1 story's days (both sizes) and title, to share combined ledger entries by size.
    import human_costs  # noqa: E402
    cm = json.load(open("docs/process/cost-model.json", encoding="utf-8"))
    parsed = [s for path in cm["scope"]["epics_files"] for s in human_costs.parse_epics(open(path, encoding="utf-8").read())]
    per = cm["person_days_per_size"]
    story_days = {s["id"]: (sum(0 if x == "none" else per[x] for x in s["sizes"].values()) if s.get("sizes")
                            else per.get(s["size"] or "", 0)) for s in parsed}
    story_rows, names = split_shared(rows, ledger["stories"], story_days,
                                              {s["id"]: s["title"] for s in parsed})

    stories = []
    for key, name in names.items():
        mine = [r for r in story_rows if r["area"] == key]
        if not mine:
            continue
        build = [r for r in mine if r["kind"] == "build"]
        rework = [r for r in mine if r["kind"] == "rework"]
        bt = sum(r["tokens"] for r in build)
        rt = sum(r["tokens"] for r in rework)
        pending = any(r["cost_usd"] is None for r in mine)
        bc = sum(r["cost_usd"] or 0 for r in build)
        rc = sum(r["cost_usd"] or 0 for r in rework)
        stories.append({
            "key": key,
            "name": name,
            "requests": len(mine),
            "buildTokens": bt,
            "reworkTokens": rt,
            "buildCost": money(bc),
            "reworkCost": money(rc),
            "totalCost": money(bc + rc),
            "yield": round(100 * bt / (bt + rt)) if bt + rt else None,
            "pending": pending,
            # Built together with other stories in one ledger entry, shared by size (Nikhil on PR #363).
            "sharedFrom": sorted({ledger["stories"].get(r["sharedFrom"], r["sharedFrom"]).split(" · ")[0]
                                  for r in mine if r.get("sharedFrom")}),
        })

    areas = []
    for area in dict.fromkeys(r["area"] for r in rows if r["kind"] == "scaffolding"):
        mine = [r for r in rows if r["area"] == area and r["kind"] == "scaffolding"]
        areas.append({
            "name": area,
            "requests": len(mine),
            "tokens": sum(r["tokens"] for r in mine),
            "cost": money(sum(r["cost_usd"] or 0 for r in mine)),
        })

    overhead = round(sum(sess.get("overhead_usd", 0) for sess in ledger["sessions"]), 2)
    if overhead:
        areas.append({"name": "Tool overhead (background calls)", "requests": 0, "tokens": 0, "cost": overhead})

    def total(kind=None):
        sel = [r for r in rows if kind is None or r["kind"] == kind]
        return sum(r["tokens"] for r in sel), sum(r["cost_usd"] or 0 for r in sel)

    all_t, all_c = total()
    b_t, b_c = total("build")
    r_t, r_c = total("rework")
    s_t, s_c = total("scaffolding")
    totals = {
        "requests": len(rows),
        "tokens": all_t,
        "cost": money(all_c + overhead),
        "buildCost": money(b_c),
        "reworkCost": money(r_c),
        "scaffoldingCost": money(s_c + overhead),
        "storyYield": round(100 * b_t / (b_t + r_t)) if b_t + r_t else None,
        "overallYield": round(100 * b_t / all_t) if all_t else None,
        "pendingRequests": sum(1 for r in rows if r["cost_usd"] is None),
        # Upper-bound estimate for rows never priced by the tool (PR #158); kept out of every measured total.
        "pendingEstimate": round(sum(r.get("estimated_usd") or 0 for r in rows if r["cost_usd"] is None), 2),
        "pendingEstimated": sum(1 for r in rows if r["cost_usd"] is None and r.get("estimated_usd") is not None),
    }
    # The Total line under each table (Nikhil's request on PR #136).
    story_totals = {
        "requests": sum(s["requests"] for s in stories),
        "tokens": b_t + r_t,
        "buildCost": money(b_c),
        "reworkCost": money(r_c),
        "cost": money(b_c + r_c),
        "yield": totals["storyYield"],
        "pending": any(s["pending"] for s in stories),
    }
    scaffolding_totals = {
        "requests": sum(a["requests"] for a in areas),
        "tokens": sum(a["tokens"] for a in areas),
        "cost": money(s_c + overhead),
    }

    by_kind = {}
    for session in ledger["sessions"]:
        for k, v in session.get("by_kind_usd", {}).items():
            by_kind[k] = round(by_kind.get(k, 0) + v, 2)
    expensive = sorted((r for r in rows if r["cost_usd"]), key=lambda r: r["cost_usd"], reverse=True)[:5]

    # Figures for the Expensive Mistakes tab (01SCALE-V1-E0-46), worked out here so no number on it is typed by hand.
    def story_split(key):
        mine = [r for r in rows if r["area"] == key]
        build = sum(r["cost_usd"] or 0 for r in mine if r["kind"] == "build")
        rework = sum(r["cost_usd"] or 0 for r in mine if r["kind"] == "rework")
        reload = sum(r["cost_usd"] or 0 for r in mine if r["kind"] == "rework" and "after a long break" in r["summary"])
        return {"build": money(build), "rework": money(rework), "reworkAfterBreak": money(reload),
                "reworkRequests": sum(1 for r in mine if r["kind"] == "rework"),
                "yield": round(100 * build / (build + rework)) if build + rework else None}

    def renaming():
        """Both renames (article 01SCALE-V1-E0-56): deciding the first (CORE-V1-E0-44, 22 Nov 2026), doing it
        (28 Nov, morning), and the second, which made every service and core component a product
        (CORE-V1-E0-57, 28 Nov, afternoon). Measured cost only; requests not priced yet are counted in 'pending'."""
        first = [r for r in rows if r["area"] == "CORE-V1-E0-44"]
        second = [r for r in rows if r["area"] == "CORE-V1-E0-57"]
        decide = [r for r in first if r["ts"] < "2026-11-28"]
        build = [r for r in first if r["ts"] >= "2026-11-28"]
        cost = lambda rs: money(sum(r["cost_usd"] or 0 for r in rs))
        both = first + second
        return {"decide": cost(decide), "decideAfterBreak": cost([r for r in decide if "after a long break" in r["summary"]]),
                "first": cost(build), "second": cost(second), "total": cost(both),
                "tokens": sum(r["tokens"] or 0 for r in both), "pending": sum(1 for r in both if r["cost_usd"] is None)}

    def pipeline_before_shipping():
        """The intro video's publishing pipeline, built before the video had shipped once (article
        01SCALE-V1-E0-59). The automation is every row tagged "mistake": "pipeline-before-shipping",
        times its mistakeShare (0.5 when a request did both, as with productShare); the video is the rest
        of 01SCALE-V1-E0-58. Measured cost only; requests not priced yet are counted in 'pending'."""
        tag = "pipeline-before-shipping"
        share = lambda r: (r.get("mistakeShare", 1) if r.get("mistake") == tag else 0)
        tagged = [r for r in rows if r.get("mistake") == tag]
        video = [r for r in rows if r["area"] == "01SCALE-V1-E0-58"]
        auto_cost = sum((r["cost_usd"] or 0) * share(r) for r in tagged)
        video_cost = sum((r["cost_usd"] or 0) * (1 - share(r)) for r in video)
        return {"cost": money(auto_cost), "tokens": round(sum((r["tokens"] or 0) * share(r) for r in tagged)),
                "requests": len(tagged),
                "afterBreak": money(sum((r["cost_usd"] or 0) * share(r) for r in tagged if "after a long break" in r["summary"])),
                "video": money(video_cost), "story": money(sum(r["cost_usd"] or 0 for r in video)),
                "pending": sum(1 for r in tagged if r["cost_usd"] is None)}

    priced = [r for r in rows if r["cost_usd"] is not None]
    after_break = [r["cost_usd"] for r in priced if "after a long break" in r["summary"]]
    others = sorted(r["cost_usd"] for r in priced if "after a long break" not in r["summary"])
    typical = others[len(others) // 2] if others else 0
    late = [r for r in rows if "merged too late" in r["summary"]]
    mistakes = {
        "designRedo": story_split("DESIGN-ALL"),
        "homePage": story_split("01SCALE-V1-E0-36-42"),
        "reloads": {
            "requests": len(after_break),
            "cost": money(sum(after_break)),
            "share": round(100 * sum(after_break) / (all_c + overhead)) if all_c else None,
            "median": money(sorted(after_break)[len(after_break) // 2]) if after_break else None,
            "typical": money(typical),
            "extra": money(sum(after_break) - typical * len(after_break)),
        },
        "mergedTooSoon": {"requests": len(late), "cost": money(sum(r["cost_usd"] or 0 for r in late))},
        "namedByPhase": renaming(),
        "pipelineBeforeShipping": pipeline_before_shipping(),
    }

    # Product and Engineering, so far and projected (CORE-V1-E8-16).
    total_cost = read_ts(TOTAL_COST) if os.path.exists(TOTAL_COST) else None
    projected = total_cost["projected"]["byStory"] if total_cost else []
    sides = by_side(story_rows, names, overhead, projected)
    grid = by_epic(story_rows, classes, sides, projected, products.epic_names())
    # Each story's Product and Engineering share, on the Total Cost tab's story table (Nikhil on
    # PR #363): the same figures as the Token Costs table, by each request's phase (CORE-V1-E8-18).
    for s in stories:
        s["epic"] = epic_of(s["key"], classes)  # the epic row it rolls up to (Nikhil on PR #363)
        for side in SIDES:
            mine = next((x for x in sides[side]["stories"] if x["key"] == s["key"]), None)
            s[f"{side}Tokens"] = mine["tokens"] if mine else 0
            s[f"{side}Cost"] = mine["totalCost"] if mine else 0
    side_scaffolding = {side: {"tokens": sides[side]["prereqTotals"]["tokens"], "cost": sides[side]["prereqTotals"]["cost"]}
                        for side in SIDES}
    side_totals = {side: {"tokens": sides[side]["storyTotals"]["tokens"] + sides[side]["prereqTotals"]["tokens"],
                          "cost": sides[side]["soFar"]} for side in SIDES}
    split = {
        **grid,
        "roadmap": total_cost["version"] if total_cost else None,
        "tokensWhy": total_cost["projected"]["tokensWhy"] if total_cost else "",
        # The projection's assumptions, shown as notes under the table (CORE-V1-E8-18 PR 3b).
        "projection": projection_notes(total_cost, grid) if total_cost else None,
    }

    data = {
        "updated": max(r["ts"] for r in rows)[:10],
        "sessions": len(ledger["sessions"]),
        "stories": stories,
        "storyTotals": story_totals,
        "scaffolding": areas,
        "scaffoldingTotals": scaffolding_totals,
        "totals": totals,
        "scaffoldingBySide": side_scaffolding,
        "epicNames": {**products.epic_names(), **EXTRA_ROWS},
        "totalsBySide": side_totals,
        "byKind": by_kind,
        "mistakes": mistakes,
        "split": split,
        "mostExpensive": [{"summary": r["summary"], "cost": money(r["cost_usd"]), "tokens": r["tokens"], "outputTokens": r["output_tokens"]} for r in expensive],
    }
    with open("app/how-its-built/costs.ts", "w") as f:
        f.write("// Generated by scripts/costs/build_costs.py from docs/process/token-ledger.json. Do not edit by hand.\n")
        f.write("export const costs = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")

    def m(x):
        return "pending" if x is None else f"${x:,.2f}"

    lines = [
        "# Token costs",
        "",
        "What it costs to build 01scale with Claude Code, per story. Generated from `docs/process/token-ledger.json` by `npm run costs`; do not edit by hand.",
        "",
        f"Updated {data['updated']}. {totals['requests']} requests across {data['sessions']} session(s). Total **{m(totals['cost'])}** for {all_t / 1e6:,.1f} million tokens.",
        "",
        "## Per story",
        "",
        "| Story | Requests | Tokens | Build cost | Rework cost | Total | Token yield |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in stories:
        lines.append(f"| {s['name']} | {s['requests']} | {(s['buildTokens'] + s['reworkTokens']) / 1e6:.2f}M | {m(s['buildCost'])} | {m(s['reworkCost'])} | {m(s['totalCost'])}{' (part pending)' if s['pending'] else ''} | {s['yield']}% |")
    st = story_totals
    lines.append(f"| **Total** | **{st['requests']}** | **{st['tokens'] / 1e6:.2f}M** | **{m(st['buildCost'])}** | **{m(st['reworkCost'])}** | **{m(st['cost'])}**{' (part pending)' if st['pending'] else ''} | **{st['yield']}%** |")
    lines += ["", "## Scaffolding (not tied to a story)", "", "| Area | Requests | Tokens | Cost |", "|---|---|---|---|"]
    for a in areas:
        lines.append(f"| {a['name']} | {a['requests']} | {a['tokens'] / 1e6:.2f}M | {m(a['cost'])} |")
    sc = scaffolding_totals
    lines.append(f"| **Total** | **{sc['requests']}** | **{sc['tokens'] / 1e6:.2f}M** | **{m(sc['cost'])}** |")
    def d(x):
        return "—" if x is None else m(x)

    def tk(x):
        return "—" if x is None else f"{x / 1e6:.1f}M"

    lines += ["", "## By epic: Product and Engineering", "",
              "Each ledger request counts toward Product, Engineering or both by its phase: product up to ready to develop (requirements, UX and the technical design), engineering for the build, tests and release, a mixed request split evenly (rules in `docs/platform/core/shared/v1/DECISIONS.md`, CORE-V1-E8-18). Projected: the remaining stories of the latest roadmap, each story's product phase on the Product side and its engineering phase on the Engineering side (CORE-V1-E8-18); each remaining story's tokens, build and rework are the averages of done stories of the same size in that phase, priced at the published API list (CORE-V1-E8-18 PR 3b).", "",
              "| Epic | Product tokens | Product build | Product rework | Product actual | Product projected | Engineering tokens | Engineering build | Engineering rework | Engineering actual | Engineering projected | Actual | Projected | Total |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in grid["rows"] + [grid["prereq"], grid["total"]]:
        cells = []
        for side in SIDES:
            a = r[side]["actual"] or {}
            cells += [tk(a.get("tokens")), d(a.get("build")), d(a.get("rework")), d(a.get("total")), d(r[side]["projected"])]  # tokens, build and rework of the projection are on the page
        g = r["grand"]
        cells += [d(g["actual"]), d(g["projected"]), d(g["total"])]
        name = f"**{r['name']}**" if r["key"] == "TOTAL" else r["name"]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Totals",
        "",
        f"- Build {m(totals['buildCost'])}, rework {m(totals['reworkCost'])}, scaffolding {m(totals['scaffoldingCost'])}.",
        f"- Token yield across stories (build ÷ build + rework): {totals['storyYield']}%.",
        *([f"- {totals['pendingEstimated']} pending request(s) were never priced by the tool; estimated at about ${totals['pendingEstimate']:,.2f} from their measured tokens at list prices (an upper bound), not included in the totals above."] if totals['pendingEstimated'] else []),
        f"- Share of all tokens that went into kept story work: {totals['overallYield']}%.",
        "",
        "## Definitions",
        "",
        "- **Build**: work that produced something kept.",
        "- **Rework**: work that changed or fixed something already delivered for the same story, because a requirement changed or a mistake was found.",
        "- **Scaffolding**: work tied to no story: questions, discovery, tooling, process.",
        "- **Token yield**: a story's build tokens divided by its build plus rework tokens.",
        "- **Tokens** include context re-read from the cache, which is most of the volume but the cheapest part.",
        "- **Tool overhead** is what Claude Code charged beyond the responses recorded for requests, such as its own background checks. It is counted under scaffolding.",
        "- **Pending** means Claude Code had not yet priced those responses when the table was updated. Nothing is estimated.",
        "",
        "## How it is measured",
        "",
        "`scripts/costs/extract_session.py` reads a session transcript. Claude Code records its own running cost there; the script recovers the exact per-token rates it used and prices each response from its recorded tokens. A long request can be cut at split times (for example the commit that finished a story) so each story gets its own cost. The story, kind and summary of each request are assigned by hand in the ledger.",
        "",
    ]
    open("docs/process/TOKEN-COSTS.md", "w").write("\n".join(lines))
    print(json.dumps(totals))


if __name__ == "__main__":
    main()
