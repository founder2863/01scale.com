"""Work out the six GitHub issue fields of every story and epic issue (CORE-V1-E8-18 PR 3c,
Nikhil, 30 Nov 2026), so Claude can apply them through the GitHub tools. Never type a value by hand.

Fields (all Number):
- Product Estimate, Eng Estimate: the story's two sizes in person-days (XS 1, S 3, M 8, L 15, none 0).
- Product Actual, Eng Actual: active time by phase, in 8-hour days, from the ledger's request
  timestamps. A request lasts until the next request of its session, at most 30 minutes; the last
  request of a session counts the median of all capped gaps. Each request's time goes to its
  phase (a mixed one by its productShare) and to its stories as its cost does. 0 where nothing is
  measured.
- P&E Actual Token Cost: the measured build + rework cost in USD, both phases (the Token Costs
  table's figure; requests not yet priced count 0).
- P&E Proj Token Cost: the projected USD of the story from the latest roadmap's averages by size
  (roadmap v7: the average of done stories of the same size in each phase, at API prices, plus
  25%), done stories included, so estimate and actual compare.
An epic issue gets the sum of its stories' values.

Reads:
- every V1 epics file (docs/process/cost-model.json, scope)  each story's two sizes
- docs/process/token-ledger.json                             timestamps, phases, costs
- app/how-its-built/roadmap-v7.ts                            the projected cost by size
- GitHub (gh search, optional)                               story and epic issue numbers

Writes:
- docs/process/issue-fields.json: every issue's six values, and what was last applied to GitHub.

Run from the repo root:
  npm run issue-fields                 compute and list the issues whose values changed
  npm run issue-fields -- --offline    keep the saved issue numbers
  npm run issue-fields -- --applied 12,15   record that those issues now hold their values
  npm run issue-fields -- --applied all     record that every issue holds its values
"""
import json
import os
import re
import statistics
import subprocess
import sys
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_costs  # noqa: E402
import products  # noqa: E402

LEDGER = "docs/process/token-ledger.json"
MODEL = "docs/process/cost-model.json"
ROADMAP = "app/how-its-built/roadmap-v7.ts"
OUT = "docs/process/issue-fields.json"
REPO = "founder2863/01scale.com"
CAP_MINUTES = 30
HOURS_PER_DAY = 8
FIELDS = ("Product Estimate", "Eng Estimate", "Product Actual", "Eng Actual",
          "P&E Actual Token Cost", "P&E Proj Token Cost")
STORY_TITLE = re.compile(r"^\[([0-9A-Z]+-V\d+-E\d+-\d+)\]")
EPIC_TITLE = re.compile(r"^\[([0-9A-Z]+-V\d+-E\d+)\]")


def read_ts(path):
    text = open(path, encoding="utf-8").read()
    body = text[text.index("= ") + 2:]
    return json.loads(body[: body.rindex("}") + 1])


def request_minutes(requests):
    """Active minutes of each request (keyed by session and n): the gap to the next request of its
    session, at most CAP_MINUTES; the last request of a session gets the median capped gap. Pure."""
    by_session = {}
    for r in requests:
        by_session.setdefault(r["session"], []).append(r)
    gaps, last = {}, []
    for rows in by_session.values():
        rows = sorted(rows, key=lambda r: r["ts"])
        for a, b in zip(rows, rows[1:]):
            t0 = datetime.fromisoformat(a["ts"].replace("Z", "+00:00"))
            t1 = datetime.fromisoformat(b["ts"].replace("Z", "+00:00"))
            gaps[(a["session"], a["n"])] = min(max((t1 - t0).total_seconds() / 60, 0), CAP_MINUTES)
        last.append((rows[-1]["session"], rows[-1]["n"]))
    median = statistics.median(gaps.values()) if gaps else CAP_MINUTES
    for key in last:
        gaps[key] = median
    return gaps, median


def compute(stories, ledger, allocation, by_size, overhead, per):
    """Every story's six values. Pure."""
    minutes, median = request_minutes(ledger["requests"])
    timed = {**ledger, "requests": [{**r, "minutes": minutes[(r["session"], r["n"])]} for r in ledger["requests"]]}
    time = human_costs.measured_by_phase(timed, stories, allocation, "minutes")
    cost, _ = human_costs.measured_token_costs(ledger, stories, allocation)
    out = {}
    for s in stories:
        sid = s["id"]
        days = {side: round((time[side].get(sid, {}).get("cost") or 0) / 60 / HOURS_PER_DAY, 2)
                for side in ("product", "engineering")}
        proj = 0.0
        for side in ("product", "engineering"):
            size = s["sizes"][side]
            if size != "none":
                proj += by_size[side][size]["usd"] * (1 + overhead)
        out[sid] = {
            "Product Estimate": s["productDays"],
            "Eng Estimate": s["engineeringDays"],
            "Product Actual": days["product"],
            "Eng Actual": days["engineering"],
            "P&E Actual Token Cost": round((cost.get(sid, {}).get("cost") or 0), 2),
            "P&E Proj Token Cost": round(proj, 2),
        }
    return out, median


def fetch_issues():
    """Story and epic ID -> issue number, from every issue in the repository. Needs gh and network."""
    text = subprocess.run(
        ["gh", "api", "-X", "GET", "search/issues", "--paginate",
         "-f", f"q=repo:{REPO} is:issue", "-f", "per_page=100",
         "--jq", ".items[] | [.number, .title] | @tsv"],
        capture_output=True, text=True, check=True, timeout=120,
    ).stdout
    found = {}
    for line in text.splitlines():
        number, title = line.split("\t", 1)
        m = STORY_TITLE.match(title) or EPIC_TITLE.match(title)
        if m:
            found[m.group(1)] = int(number)
    return found


def main(argv):
    try:
        saved = json.load(open(OUT, encoding="utf-8"))
    except FileNotFoundError:
        saved = {"issues": {}, "applied": {}}
    if "--applied" in argv:
        which = argv[argv.index("--applied") + 1]
        nums = set(saved["issues"]) if which == "all" else set(which.split(","))
        for num in nums:
            saved["applied"][num] = saved["issues"][num]["fields"]
        json.dump(saved, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        open(OUT, "a").write("\n")
        print(f"issue-fields: {len(nums)} issue(s) recorded as applied.")
        return

    model = json.load(open(MODEL, encoding="utf-8"))
    per = model["person_days_per_size"]
    stories = []
    for path in model["scope"]["epics_files"]:
        for s in human_costs.parse_epics(open(path, encoding="utf-8").read()):
            if not s.get("sizes"):
                continue
            s["productDays"] = 0 if s["sizes"]["product"] == "none" else per[s["sizes"]["product"]]
            s["engineeringDays"] = 0 if s["sizes"]["engineering"] == "none" else per[s["sizes"]["engineering"]]
            s["personDays"] = s["productDays"] + s["engineeringDays"]
            stories.append(s)
    ledger = json.load(open(LEDGER, encoding="utf-8"))
    tokens = read_ts(ROADMAP)["cost"]["tokens"]
    values, median = compute(stories, ledger, model.get("token_allocation", {}).get("areas", {}),
                             tokens["bySize"], tokens["overhead"], per)

    issues = {v["id"]: int(n) for n, v in saved["issues"].items()}
    if "--offline" not in argv:
        try:
            issues.update(fetch_issues())
        except Exception as e:  # no gh, no network: keep the saved numbers
            print(f"Could not read issues ({e}); using saved issue numbers.", file=sys.stderr)

    out, epic_sums, missing = {}, {}, []
    for s in stories:
        sid = s["id"]
        if sid.startswith("AUTOREP-"):  # AutoRep keeps no issues (CLAUDE.md)
            continue
        if sid not in issues:
            missing.append(sid)
            continue
        out[str(issues[sid])] = {"id": sid, "kind": "story", "fields": values[sid]}
        acc = epic_sums.setdefault(products.epic_of(sid), dict.fromkeys(FIELDS, 0))
        for f in FIELDS:
            acc[f] += values[sid][f]
    for epic, acc in epic_sums.items():
        if epic in issues:
            out[str(issues[epic])] = {"id": epic, "kind": "epic", "fields": {f: round(v, 2) for f, v in acc.items()}}
        else:
            missing.append(epic)

    data = {
        "about": "The six GitHub issue fields of every story and epic issue (CORE-V1-E8-18 PR 3c). "
                 "Generated by `npm run issue-fields`; never edit by hand. `applied` is what was last "
                 "written to GitHub, so only changed values are applied.",
        "updated": date.today().isoformat(),
        "rules": {"capMinutes": CAP_MINUTES, "hoursPerDay": HOURS_PER_DAY,
                  "lastRequestMinutes": round(median, 2), "projectedFrom": ROADMAP},
        "issues": dict(sorted(out.items(), key=lambda kv: int(kv[0]))),
        "applied": saved.get("applied", {}),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    changed = [n for n, v in data["issues"].items() if data["applied"].get(n) != v["fields"]]
    print(f"issue-fields: {len(out)} issues ({sum(1 for v in out.values() if v['kind'] == 'story')} stories, "
          f"{sum(1 for v in out.values() if v['kind'] == 'epic')} epics); {len(changed)} to apply. Wrote {OUT}")
    if missing:
        print("No issue found for: " + ", ".join(missing), file=sys.stderr)
    for n in changed:
        print(f"  #{n} {data['issues'][n]['id']}: {json.dumps(data['issues'][n]['fields'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
