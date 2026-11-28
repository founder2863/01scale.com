"""Tests for scripts/costs/human_costs.py on a small synthetic epics file (CORE-V1-E8-09 AC5).
Run: npm run test:costs"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import human_costs as hc  # noqa: E402

SAMPLE = """# Sample epics

## E0 · Foundation
### CORE-V1-E0-01 · Database — S
- **AC1:** something
### CORE-V1-E0-02 · Audit log — M
### CORE-V1-E0-03 · No size yet

## E1 · Identity
### SVC-V1-E1-01 · Login — L

## E8 · Costs
### 01SCALE-V1-E8-01 · Cost tab — S
"""

MODEL = {
    "person_days_per_size": {"S": 3, "M": 8, "L": 15},
    "rates_usd_per_person_day": {"engineer": {"rate": 1000, "source": "test", "assumption": True}},
    "default_role": "engineer",
    "scope": {"epics_files": [], "exclude_epics": ["01SCALE-V1-E8"], "why": "test"},
    "done": {"fetched": "2026-11-22", "stories": [
        {"id": "CORE-V1-E0-01", "issue": 1, "closed": "2026-11-20"},
        {"id": "CORE-V1-E0-03", "issue": 3, "closed": "2026-11-21"},
        {"id": "01SCALE-V1-E8-01", "issue": 8, "closed": "2026-11-22"},
    ]},
}

LEDGER = {
    "stories": {
        "CORE-V1-E0-01": "CORE-V1-E0-01 · Database",
        "CORE-V1-E0-01-02": "CORE-V1-E0-01 to CORE-V1-E0-02 · Database and audit (stories)",
        "SVC-V1-E1": "SVC-V1-E1 · Login design",
        "SVC-V1-E1-01": "SVC-V1-E1-01 · Login",
    },
    "requests": [
        {"area": "CORE-V1-E0-01", "kind": "build", "cost_usd": 2.0},
        {"area": "CORE-V1-E0-01", "kind": "rework", "cost_usd": 1.0},
        {"area": "CORE-V1-E0-01", "kind": "scaffolding", "cost_usd": 50.0},
        {"area": "CORE-V1-E0-01-02", "kind": "build", "cost_usd": 11.0},
        {"area": "SVC-V1-E1", "kind": "build", "cost_usd": 4.0},
        {"area": "SVC-V1-E1-01", "kind": "build", "cost_usd": None},
    ],
}


def data():
    return hc.build(MODEL, hc.parse_epics(SAMPLE), LEDGER)


def by_id(d):
    return {r["id"]: r for r in d["stories"] + d["excluded"]}


def test_sizes_parsed():
    stories = hc.parse_epics(SAMPLE)
    assert [(s["id"], s["size"]) for s in stories] == [
        ("CORE-V1-E0-01", "S"), ("CORE-V1-E0-02", "M"), ("CORE-V1-E0-03", None),
        ("SVC-V1-E1-01", "L"), ("01SCALE-V1-E8-01", "S"),
    ]
    assert stories[0]["title"] == "Database"
    assert stories[3]["epic"] == "SVC-V1-E1"


def test_missing_size_is_tbd_and_not_guessed():
    r = by_id(data())["CORE-V1-E0-03"]
    assert r["size"] == "TBD" and r["personDays"] is None and r["cost"] is None
    d = data()
    assert d["projected"]["tbd"] == ["CORE-V1-E0-03"]
    assert d["soFar"]["tbd"] == ["CORE-V1-E0-03"]  # done, but still not counted


def test_totals_add_up():
    d = data()
    # Projected: CORE-V1-E0-01 (3) + CORE-V1-E0-02 (8) + SVC-V1-E1-01 (15); CORE-V1-E0-03 is TBD, E8 is out of scope.
    assert d["projected"]["stories"] == 4
    assert d["projected"]["personDays"] == 26
    assert d["projected"]["cost"] == 26000
    # So far: only done stories with a size.
    assert d["soFar"]["stories"] == 2
    assert d["soFar"]["personDays"] == 3
    assert d["soFar"]["cost"] == 3000
    assert sum(e["projected"]["cost"] for e in d["epics"] if e["inScope"]) == d["projected"]["cost"]
    assert d["excludedProjected"]["cost"] == 3000 and d["excludedSoFar"]["cost"] == 3000


def test_measured_token_cost_from_ledger():
    rows = by_id(data())
    # CORE-V1-E0-01: own build + rework (3.0, scaffolding ignored) + its share of the 11.0
    # covering CORE-V1-E0-01 and CORE-V1-E0-02, split by person-days 3:8.
    assert rows["CORE-V1-E0-01"]["tokenCost"] == 6.0
    assert rows["CORE-V1-E0-01"]["tokenCostShared"] is True
    assert rows["CORE-V1-E0-02"]["tokenCost"] == 8.0
    # Measured but not priced yet: pending, not $0.
    assert rows["SVC-V1-E1-01"]["tokenCost"] is None and rows["SVC-V1-E1-01"]["tokenCostPending"] is True
    assert [u["key"] for u in data()["ledgerUnassigned"]] == ["SVC-V1-E1"]


def test_ledger_names():
    known = ["CORE-V1-E0-05", "CORE-V1-E0-06", "CORE-V1-E0-07", "SVC-V1-E1-05", "AUTOREP-V1-E6-03"]
    assert hc.ledger_story_ids("CORE-V1-E0-05 to CORE-V1-E0-07 · x", known) == known[:3]
    assert hc.ledger_story_ids("SVC-V1-E1-05, CORE-V1-E0-06 · x", known) == ["SVC-V1-E1-05", "CORE-V1-E0-06"]
    assert hc.ledger_story_ids("AUTOREP-V1-E6-03 · x", known) == ["AUTOREP-V1-E6-03"]
    assert hc.ledger_story_ids("SVC-V1-E1 · x", known) == []
    assert hc.ledger_story_ids("Design · x", known) == []
