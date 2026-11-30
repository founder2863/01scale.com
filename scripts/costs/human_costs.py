"""Work out the human team's cost per story, so far and projected (CORE-V1-E8-09).

Reads:
- docs/process/cost-model.json   person-days per size, the rate, the scope, and the
                                  done stories (saved from closed GitHub issues)
- every product's EPICS.md (scope.epics_files) every story's ID, title and size
- docs/process/token-ledger.json  the measured token cost, where a story has one

Writes:
- app/how-its-built/human-costs.ts  the data behind the human cost on the site
- docs/process/cost-model.json      the done list, refreshed from GitHub

Rules (skill: .claude/skills/estimate-human-cost):
- A size comes only from the story's heading in the epics file. A story without
  one is TBD: it is listed, never guessed, and left out of the totals.
- A story is done when its GitHub issue is closed as completed.
- The rate is an assumption until CORE-V1-E8-02 sets a loaded rate per role.
- No figure is entered by hand.

Run from the repo root:  npm run human-costs
Without network (or to rebuild from the saved done list):  npm run human-costs -- --offline
"""
import json
import re
import subprocess
import sys
from datetime import date
import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import products  # noqa: E402  (naming rules: CORE-V1-E0-55)

MODEL = "docs/process/cost-model.json"
LEDGER = "docs/process/token-ledger.json"
OUT = "app/how-its-built/human-costs.ts"

HEADING = re.compile(r"^### ([0-9A-Z]+-V\d+-E(\d+)-(\d+)) · (.+?)(?: — ([SML]))?\s*$")
SIZES = re.compile(r"^- \*\*Sizes:\*\* product (XS|S|M|L|none) · engineering (XS|S|M|L|none)\s*$")
ISSUE_TITLE = re.compile(r"^\[([0-9A-Z]+-V\d+-E\d+-\d+)\]")
OLD_ISSUE_TITLE = re.compile(r"^\[((?:MVP\d|AUTOREP)-E\d+-\d+)\]")
LEDGER_ID = re.compile(r"^(?:([0-9A-Z]+-V\d+)-)?E(\d+)-(\d+)$")


def money(x):
    return None if x is None else round(x, 2)


def parse_epics(text):
    """Every story in an epics file: ID, title, size (None when missing) and, since CORE-V1-E8-18,
    its two sizes from the line `- **Sizes:** product M · engineering S` (None when it has none)."""
    stories = []
    for line in text.splitlines():
        s = SIZES.match(line)
        if s and stories:
            stories[-1]["sizes"] = {"product": s.group(1), "engineering": s.group(2)}
            continue
        m = HEADING.match(line)
        if not m:
            continue
        sid, epic_no, _, title, size = m.groups()
        product = sid.split("-")[0]
        stories.append({
            "id": sid,
            "title": title.strip(),
            "product": product,
            "epic": products.epic_of(sid),
            "size": size,
            "sizes": None,
        })
    return stories


def ledger_story_ids(name, known_ids):
    """The story IDs a ledger entry covers, from its name: "01SCALE-V1-E0-14 to 01SCALE-V1-E0-16 · …",
    "IDENTITY-V1-E1-05, CORE-V1-E0-06 · …" or "AUTOREP-V1-E6-03 · …". An epic-level name ("IDENTITY-V1-E1 · …")
    or a name with no ID covers no story and is reported as unassigned."""
    prefix = name.split(" · ")[0]
    ids, product = [], None
    for part in prefix.split(","):
        ends = []
        for token in part.strip().split(" to "):
            m = LEDGER_ID.match(token.strip())
            if not m:
                return []
            product = m.group(1) or product
            if not product:
                return []
            ends.append((product, int(m.group(2)), int(m.group(3))))
        if len(ends) == 1:
            ids.append(f"{ends[0][0]}-E{ends[0][1]}-{ends[0][2]:02d}")
        elif len(ends) == 2 and ends[0][1] == ends[1][1]:
            # A range covers every story of that version and epic between the two numbers, whatever
            # product each now belongs to ("01SCALE-V1-E0-18 to 01SCALE-V1-E0-21" includes CORE-V1-E0-19).
            version = ends[0][0].split("-")[1]
            for k in known_ids:
                m2 = re.match(r"^[0-9A-Z]+-(V\d+)-E(\d+)-(\d+)$", k)
                if m2 and m2.group(1) == version and int(m2.group(2)) == ends[0][1] and ends[0][2] <= int(m2.group(3)) <= ends[1][2]:
                    ids.append(k)
        else:
            return []
    return [i for i in ids if i in known_ids]


def measured_token_costs(ledger, stories, allocation=None):
    """Measured build + rework cost per story (the same figure as the Token Costs table).
    An entry that covers several stories is split by their person-days (equally if any
    is TBD), and each share is marked shared. An epic-level entry named in `allocation`
    (CORE-V1-E8-18: the design rows recorded per epic before the design had stories) goes to
    the stories listed there, split by their product days."""
    known = [s["id"] for s in stories]
    days = {s["id"]: s["personDays"] for s in stories}
    product_days = {s["id"]: s.get("productDays") for s in stories}
    allocation = allocation or {}
    per_story, unassigned = {}, []
    for key, name in ledger["stories"].items():
        rows = [r for r in ledger["requests"] if r["area"] == key and r["kind"] in ("build", "rework")]
        if not rows:
            continue
        priced = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
        cost = sum(priced) if priced else None  # None: the tool has not priced any of it yet
        pending = len(priced) < len(rows)
        ids = ledger_story_ids(name, known)
        by_product = False
        if not ids and key in allocation:
            ids, by_product = [i for i in allocation[key]["stories"] if i in known], True
        if not ids:
            unassigned.append({"key": key, "name": name, "cost": money(cost), "pending": pending})
            continue
        weights = [(product_days if by_product else days)[i] for i in ids]
        if any(w is None for w in weights) or not sum(weights):
            weights = [1] * len(ids)
        for sid, w in zip(ids, weights):
            entry = per_story.setdefault(sid, {"cost": None, "shared": False, "pending": False, "keys": []})
            if cost is not None:
                entry["cost"] = (entry["cost"] or 0) + cost * w / sum(weights)
            entry["shared"] = entry["shared"] or len(ids) > 1
            entry["pending"] = entry["pending"] or pending
            entry["keys"].append(key)
    return per_story, unassigned


def measured_by_phase(ledger, stories, allocation=None, field="cost_usd", kinds=("build", "rework")):
    """Measured build + rework per story and phase (CORE-V1-E8-18): each ledger request's `field`
    (cost_usd, tokens or output_tokens) goes to Product and Engineering by its phase (a mixed
    request by its productShare, read by build_costs.product_share), then to its stories as in
    measured_token_costs. `kinds` picks build, rework or both. Returns {"product": per_story,
    "engineering": per_story}, each story's amount under "cost". Pure: the ledger is not changed."""
    import build_costs  # noqa: E402  (same folder: the phase rule of a ledger request)
    out = {}
    for side in ("product", "engineering"):
        def part(r):
            p = build_costs.product_share(r)
            return p if side == "product" else 1 - p
        scaled = {**ledger, "requests": [
            {**r, "cost_usd": None if r.get(field) is None else r[field] * part(r)}
            for r in ledger["requests"] if r["kind"] in kinds]}
        out[side], _ = measured_token_costs(scaled, stories, allocation)
    return out


def fetch_done(repo):
    """Stories whose GitHub issue is closed as completed. Needs the gh CLI and network."""
    out = subprocess.run(
        ["gh", "api", "-X", "GET", "search/issues", "--paginate",
         "-f", f"q=repo:{repo} is:issue is:closed reason:completed", "-f", "per_page=100",
         "--jq", ".items[] | [.number, .title, .closed_at] | @tsv"],
        capture_output=True, text=True, check=True,
    ).stdout
    done = {}
    for line in out.splitlines():
        number, title, closed = line.split("\t")
        m = ISSUE_TITLE.match(title) or OLD_ISSUE_TITLE.match(title)
        if m:
            sid = products.new_id(m.group(1))  # an issue not yet retitled carries its old ID
            done[sid] = {"id": sid, "issue": int(number), "closed": closed[:10]}
    return sorted(done.values(), key=lambda d: d["id"])


def build(model, stories, ledger):
    """The data for human-costs.ts. Pure: no files, no network."""
    days_per_size = model["person_days_per_size"]
    role = model["default_role"]
    rate_info = model["rates_usd_per_person_day"][role]
    rate = rate_info["rate"]
    # CORE-V1-E8-18: product days at the product manager rate, engineering days at the engineer rate.
    pm_rate = model["rates_usd_per_person_day"]["product_manager"]["rate"]
    eng_rate = model["rates_usd_per_person_day"]["engineer"]["rate"]
    excluded_epics = set(model["scope"].get("exclude_epics", []))
    done = {d["id"]: d for d in model["done"]["stories"]}

    for s in stories:
        if s.get("sizes"):  # two sizes (CORE-V1-E8-18): both phases, "none" is 0 days
            p, e = s["sizes"]["product"], s["sizes"]["engineering"]
            s["productDays"] = 0 if p == "none" else days_per_size[p]
            s["engineeringDays"] = 0 if e == "none" else days_per_size[e]
            s["personDays"] = s["productDays"] + s["engineeringDays"]
            s["cost"] = s["productDays"] * pm_rate + s["engineeringDays"] * eng_rate
            s["size"] = f"product {p} · engineering {e}"
        else:  # one size (before CORE-V1-E8-18): engineering work at the default rate
            s["personDays"] = days_per_size.get(s["size"]) if s["size"] else None
            s["productDays"], s["engineeringDays"] = (0, s["personDays"]) if s["personDays"] is not None else (None, None)
            s["cost"] = None if s["personDays"] is None else s["personDays"] * rate
    alloc = model.get("token_allocation", {}).get("areas", {})
    tokens, unassigned = measured_token_costs(ledger, stories, alloc) if ledger else ({}, [])

    rows = []
    for s in stories:
        t = tokens.get(s["id"])
        d = done.get(s["id"])
        rows.append({
            "id": s["id"],
            "title": s["title"],
            "product": s["product"],
            "epic": s["epic"],
            "size": s["size"] or "TBD",
            "personDays": s["personDays"],
            "productDays": s["productDays"],
            "engineeringDays": s["engineeringDays"],
            "cost": s["cost"],
            "done": bool(d),
            "issue": d["issue"] if d else None,
            "closed": d["closed"] if d else None,
            "tokenCost": money(t["cost"]) if t else None,  # None: no measured cost (yet)
            "tokenCostShared": t["shared"] if t else False,
            "tokenCostPending": t["pending"] if t else False,
        })

    in_scope = [r for r in rows if r["epic"] not in excluded_epics]
    excluded = [r for r in rows if r["epic"] in excluded_epics]

    def totals(sel):
        sized = [r for r in sel if r["personDays"] is not None]
        return {
            "stories": len(sel),
            "personDays": sum(r["personDays"] for r in sized),
            "productDays": sum(r["productDays"] for r in sized),
            "engineeringDays": sum(r["engineeringDays"] for r in sized),
            "cost": sum(r["cost"] for r in sized),
            "tokenCost": money(sum(r["tokenCost"] or 0 for r in sel)),
            "tbd": [r["id"] for r in sel if r["personDays"] is None],
        }

    epics = []
    for epic in dict.fromkeys(r["epic"] for r in rows):
        sel = [r for r in rows if r["epic"] == epic]
        epics.append({
            "epic": epic,
            "inScope": epic not in excluded_epics,
            "projected": totals(sel),
            "soFar": totals([r for r in sel if r["done"]]),
        })

    return {
        "updated": model["done"]["fetched"],
        "rate": {"role": role, "usdPerPersonDay": rate, "assumption": rate_info.get("assumption", True),
                 "source": rate_info.get("source", "")},
        "rates": {"productManager": pm_rate, "engineer": eng_rate},
        "personDaysPerSize": days_per_size,
        "scope": model["scope"]["why"],
        "soFar": totals([r for r in in_scope if r["done"]]),
        "projected": totals(in_scope),
        "excludedSoFar": totals([r for r in excluded if r["done"]]),
        "excludedProjected": totals(excluded),
        "epics": epics,
        "stories": in_scope,
        "excluded": excluded,
        "ledgerUnassigned": unassigned,
    }


def main(argv):
    offline = "--offline" in argv
    model = json.load(open(MODEL))
    stories = []
    for path in model["scope"]["epics_files"]:
        stories.extend(parse_epics(open(path).read()))

    if not offline:
        try:
            model["done"]["stories"] = fetch_done(model["done"].get("repo", "founder2863/01scale.com"))
            model["done"]["fetched"] = date.today().isoformat()
            with open(MODEL, "w") as f:
                json.dump(model, f, indent=2)
                f.write("\n")
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"Could not read closed issues ({e}); using the saved done list from {model['done']['fetched']}.",
                  file=sys.stderr)

    data = build(model, stories, json.load(open(LEDGER)))
    with open(OUT, "w") as f:
        f.write("// Generated by scripts/costs/human_costs.py from docs/process/cost-model.json, the epics files\n")
        f.write("// and docs/process/token-ledger.json. Do not edit by hand: run npm run human-costs.\n")
        f.write("export const humanCosts = ")
        f.write(json.dumps(data, indent=2, ensure_ascii=False))
        f.write(" as const;\n")

    so_far, proj = data["soFar"], data["projected"]
    rate = data["rate"]["usdPerPersonDay"]
    rs = data["rates"]
    print(f"Rates: product manager ${rs['productManager']:,}, engineer ${rs['engineer']:,} per person-day "
          f"(assumptions until CORE-V1-E8-02); product days at the first, engineering days at the second")
    print(f"So far:    {so_far['stories']} done stories, {so_far['personDays']} person-days, ${so_far['cost']:,}")
    print(f"Projected: {proj['stories']} stories, {proj['personDays']} person-days, ${proj['cost']:,}")
    if proj["tbd"]:
        print(f"No size (TBD, not in totals): {', '.join(proj['tbd'])}")
    ex = data["excludedProjected"]
    if ex["stories"]:
        print(f"Out of scope ({', '.join(model['scope']['exclude_epics'])}): {ex['stories']} stories, ${ex['cost']:,}; "
              f"done ${data['excludedSoFar']['cost']:,}")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
