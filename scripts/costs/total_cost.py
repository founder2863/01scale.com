"""Build the data behind the Total Cost tab (CORE-V1-E8-15): so far and projected, from the latest
roadmap version (Nikhil, 27 Nov 2026).

Reads:
- app/how-its-built/human-costs.ts   every story in scope, its size and whether it is done
                                     (written by `npm run human-costs`)
- docs/process/token-ledger.json     the tokens actually spent so far
- docs/process/cost-model.json       the day rates of a product manager and an engineer
- the latest roadmap version          docs/process/roadmap/v<N>/model.json and
                                     app/how-its-built/roadmap-v<N>.ts (the highest N)

Writes:
- app/how-its-built/total-cost.ts

Rules (Nikhil, 27 Nov 2026):
- Scope is the latest roadmap's: the stories it plans. Stories in scope that it does not plan are
  listed with their size, not priced.
- So far: tokens actually spent, and what a human team would have cost for the stories built:
  each story's product size at the product manager rate and its engineering size at the engineer
  rate (CORE-V1-E8-18, from human-costs.ts).
- Projected: without Claude Code, the team for the plan's length; with Claude Code, the team for
  its shorter plan plus the projected tokens of the remaining stories.
- No figure is typed by hand.

Run from the repo root:  npm run total-cost   (after `npm run human-costs` and the latest
`npm run roadmap:v<N>`)
"""
import glob
import json
import re
from datetime import date
import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import products  # noqa: E402  (naming rules: CORE-V1-E0-55)

HUMAN = "app/how-its-built/human-costs.ts"
LEDGER = "docs/process/token-ledger.json"
MODEL = "docs/process/cost-model.json"
OUT = "app/how-its-built/total-cost.ts"
REPO = "https://github.com/founder2863/01scale.com/blob/main"


def read_ts(path):
    """The JSON object in a generated TypeScript data file."""
    text = open(path, encoding="utf-8").read()
    body = text[text.index("= ") + 2:]
    body = body[: body.rindex("}") + 1]
    return json.loads(body)


def latest_version():
    found = []
    for path in glob.glob("docs/process/roadmap/v*/model.json"):
        m = re.search(r"/v(\d+)/model\.json$", path)
        if m:
            found.append(int(m.group(1)))
    if not found:
        raise SystemExit("total-cost: no roadmap version found")
    return max(found)


def main():
    n = latest_version()
    slug = f"v{n}"
    roadmap = read_ts(f"app/how-its-built/roadmap-{slug}.ts")
    human = read_ts(HUMAN)
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    rates_cfg = json.load(open(MODEL, encoding="utf-8"))["rates_usd_per_person_day"]
    pm_rate = rates_cfg["product_manager"]["rate"]
    eng_rate = rates_cfg["engineer"]["rate"]
    epic_names = products.epic_names()
    # Every story the roadmap knows, with its estimates.
    # Roadmap v1 to v6 are frozen with the old IDs (MVP1-E3-02): read them under today's IDs.
    known = {products.new_id(s["id"]): s for g in roadmap["groups"] for r in g["rows"] for s in r["stories"]}
    planned = {products.new_id(s["id"]) for s in roadmap["plan"]["stories"]}

    # So far: the stories built, priced like the roadmap prices them.
    built = []
    for s in human["stories"]:
        if not s["done"] or not s["personDays"]:
            continue
        # CORE-V1-E8-18: the story's two sizes (roadmap v7 plans only the work left).
        product, dev = float(s["productDays"]), float(s["engineeringDays"])
        basis = "two sizes"
        built.append({
            "id": s["id"], "title": s["title"], "size": s["size"], "issue": s["issue"],
            "epic": s["id"].rsplit("-", 1)[0],
            "productDays": product, "devDays": dev,
            "cost": round(product * pm_rate + dev * eng_rate),
            "tokenCost": s.get("tokenCost"), "basis": basis,
        })
    spent = round(sum((r["cost_usd"] or 0) for r in ledger["requests"]), 2)
    pending = sum(1 for r in ledger["requests"] if r["cost_usd"] is None)

    # Projected: from the latest roadmap's cost.
    cost = roadmap["cost"]
    without, with_cc, tokens = cost["Without"], cost["With"], cost["tokens"]

    # Cost by story (Nikhil on PR #253): every remaining planned story, priced without and with
    # Claude Code, grouped by epic. Without: product days at the product manager rate plus
    # development days at the engineer rate. With: the same with Claude Code's days, plus the
    # story's projected tokens (the roadmap's rule). These add up to the work, not the team: the
    # team total also pays for idle days.
    tk = cost["tokens"]
    by_story = []
    for sid in sorted(planned):
        st = known.get(sid)
        if not st or st["done"]:
            continue
        e = st["estimates"]
        # Per phase (roadmap v7, CORE-V1-E8-18 PR 3b): the story's projected tokens in each phase
        # (the average of done stories of its size) at the published API price, from the roadmap.
        story = tk["byStory"][sid]
        tk_product, tk_eng = story["usd"]["product"], story["usd"]["engineering"]
        story_tokens = round(tk_product + tk_eng, 2)
        story_without = round(e["productWithout"] * pm_rate + e["devWithout"] * eng_rate)
        story_with = round(e["productWith"] * pm_rate + e["devWith"] * eng_rate + story_tokens)
        by_story.append({"id": sid, "title": st["title"], "size": st["size"], "issue": st["issue"],
                         "epic": sid.rsplit("-", 1)[0],
                         "without": story_without, "with": story_with, "tokens": story_tokens,
                         "tokensBySide": {"product": tk_product, "engineering": tk_eng},
                         # Tokens, build and rework per phase (CORE-V1-E8-18 PR 3b), for the Token Costs table.
                         "tokenDetail": {side: {"tokens": story["tokens"][side], "build": story["build"][side],
                                                "rework": story["rework"][side],
                                                "buildTokens": story["buildTokens"][side],
                                                "reworkTokens": story["reworkTokens"][side]}
                                         for side in ("product", "engineering")},
                         "daysWithout": e["productWithout"] + e["devWithout"], "daysWith": e["productWith"] + e["devWith"]})
    epics = []
    for ep in sorted({b["epic"] for b in by_story}, key=products.epic_sort_key):
        rows = [b for b in by_story if b["epic"] == ep]
        epics.append({"epic": ep, "name": epic_names.get(ep, ""), "stories": len(rows),
                      "without": sum(b["without"] for b in rows), "with": sum(b["with"] for b in rows),
                      "tokens": round(sum(b["tokens"] for b in rows), 2)})

    # In scope but not planned by the roadmap: listed, not priced.
    not_planned = [
        {"id": s["id"], "title": s["title"], "size": s["size"], "personDays": s["personDays"], "issue": s["issue"]}
        for s in human["stories"]
        if not s["done"] and s["id"] not in planned
    ]

    data = {
        "updated": date.today().isoformat(),
        "version": {"slug": slug, "href": f"/how-its-built/roadmap/{slug}",
                    "document": f"{REPO}/docs/process/roadmap/{slug}/ROADMAP.md",
                    "title": re.sub(r"^# Roadmap v\d+:\s*", "", open(f"docs/process/roadmap/{slug}/ROADMAP.md",
                                                                       encoding="utf-8").readline().strip())},
        "rates": {"productManager": pm_rate, "engineer": eng_rate},
        "epicNames": epic_names,
        "soFar": {
            "tokensSpent": spent,
            "tokensPending": pending,
            "stories": len(built),
            "productDays": sum(b["productDays"] for b in built),
            "devDays": sum(b["devDays"] for b in built),
            "humanCost": sum(b["cost"] for b in built),
            "storyTokenCost": round(sum(b["tokenCost"] or 0 for b in built), 2),
            "built": sorted(built, key=lambda b: b["id"]),
        },
        "projected": {
            "without": {"team": without["team"], "days": without["teamDays"], "work": without["work"],
                        "productDays": without["productDays"], "devDays": without["devDays"],
                        "productManagers": without["productManagers"], "engineers": without["engineers"],
                        "total": without["total"]},
            "with": {"team": with_cc["team"], "days": with_cc["teamDays"], "work": with_cc["work"],
                     "productDays": with_cc["productDays"], "devDays": with_cc["devDays"],
                     "tokens": tokens["projected"], "tokensProduct": tokens["projectedProduct"],
                     "tokensEngineering": tokens["projectedEngineering"], "total": with_cc["total"]},
            "saved": without["total"] - with_cc["total"],
            "tokenPrices": tokens["prices"],
            # How the token projection is worked out (CORE-V1-E8-18 PR 3b), for the notes on Token Costs.
            "tokenModel": {k: tokens[k] for k in ("bySize", "prices", "inputMix", "inputMixTokens", "overhead",
                                                  "projectedTokens", "projected")},
            "tokensWhy": roadmap.get("tokensModel", {}).get("why", ""),
            "milestones": [
                {"name": m["name"],
                 "without": next((f for f in roadmap["forecast"]["Without"]["milestones"] if f["name"] == m["name"]), None),
                 "with": next((f for f in roadmap["forecast"]["With"]["milestones"] if f["name"] == m["name"]), None)}
                for m in roadmap["plan"]["milestones"] if "live in production" in m["name"]
            ],
            "byEpic": epics,
            "byStory": by_story,
            "byStoryTotal": {"without": sum(b["without"] for b in by_story), "with": sum(b["with"] for b in by_story),
                             "tokens": round(sum(b["tokens"] for b in by_story), 2), "stories": len(by_story)},
            "notPlanned": not_planned,
            "notPlannedDays": sum(s["personDays"] or 0 for s in not_planned),
        },
    }
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// Generated by scripts/costs/total_cost.py (CORE-V1-E8-15). Do not edit: run `npm run total-cost`.\n\n")
        f.write("export const totalCost = ")
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
        f.write(" as const;\n")
    sf, pj = data["soFar"], data["projected"]
    print(f"Total cost from roadmap {slug}. So far: tokens ${sf['tokensSpent']:,}, human cost of {sf['stories']} "
          f"stories built ${sf['humanCost']:,}. Projected: ${pj['without']['total']:,} without Claude Code, "
          f"${pj['with']['total']:,} with it. Not planned: {len(pj['notPlanned'])} stories. Wrote {OUT}")


if __name__ == "__main__":
    main()
