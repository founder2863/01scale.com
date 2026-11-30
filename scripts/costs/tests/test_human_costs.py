"""Tests for scripts/costs/human_costs.py on a small synthetic epics file (CORE-V1-E8-09 AC5).
Run: npm run test:costs"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import human_costs as hc  # noqa: E402

SAMPLE = """# Sample epics

## E0 · Foundation
### SERVICEKIT-V1-E0-01 · Database — S
- **AC1:** something
### SERVICEKIT-V1-E0-02 · Audit log — M
### SERVICEKIT-V1-E0-03 · No size yet

## E1 · Identity
### IDENTITY-V1-E1-01 · Login — L

## E8 · Costs
### 01SCALE-V1-E8-01 · Cost tab — S
"""

MODEL = {
    "person_days_per_size": {"S": 3, "M": 8, "L": 15},
    "rates_usd_per_person_day": {"engineer": {"rate": 1000, "source": "test", "assumption": True},
                                 "product_manager": {"rate": 800, "source": "test", "assumption": True}},
    "default_role": "engineer",
    "scope": {"epics_files": [], "exclude_epics": ["01SCALE-V1-E8"], "why": "test"},
    "done": {"fetched": "2026-11-22", "stories": [
        {"id": "SERVICEKIT-V1-E0-01", "issue": 1, "closed": "2026-11-20"},
        {"id": "SERVICEKIT-V1-E0-03", "issue": 3, "closed": "2026-11-21"},
        {"id": "01SCALE-V1-E8-01", "issue": 8, "closed": "2026-11-22"},
    ]},
}

LEDGER = {
    "stories": {
        "SERVICEKIT-V1-E0-01": "SERVICEKIT-V1-E0-01 · Database",
        "SERVICEKIT-V1-E0-01-02": "SERVICEKIT-V1-E0-01 to SERVICEKIT-V1-E0-02 · Database and audit (stories)",
        "IDENTITY-V1-E1": "IDENTITY-V1-E1 · Login design",
        "IDENTITY-V1-E1-01": "IDENTITY-V1-E1-01 · Login",
    },
    "requests": [
        {"area": "SERVICEKIT-V1-E0-01", "kind": "build", "cost_usd": 2.0},
        {"area": "SERVICEKIT-V1-E0-01", "kind": "rework", "cost_usd": 1.0},
        {"area": "SERVICEKIT-V1-E0-01", "kind": "scaffolding", "cost_usd": 50.0},
        {"area": "SERVICEKIT-V1-E0-01-02", "kind": "build", "cost_usd": 11.0},
        {"area": "IDENTITY-V1-E1", "kind": "build", "cost_usd": 4.0},
        {"area": "IDENTITY-V1-E1-01", "kind": "build", "cost_usd": None},
    ],
}


def data():
    return hc.build(MODEL, hc.parse_epics(SAMPLE), LEDGER)


def by_id(d):
    return {r["id"]: r for r in d["stories"] + d["excluded"]}


def test_sizes_parsed():
    stories = hc.parse_epics(SAMPLE)
    assert [(s["id"], s["size"]) for s in stories] == [
        ("SERVICEKIT-V1-E0-01", "S"), ("SERVICEKIT-V1-E0-02", "M"), ("SERVICEKIT-V1-E0-03", None),
        ("IDENTITY-V1-E1-01", "L"), ("01SCALE-V1-E8-01", "S"),
    ]
    assert stories[0]["title"] == "Database"
    assert stories[3]["epic"] == "IDENTITY-V1-E1"


def test_missing_size_is_tbd_and_not_guessed():
    r = by_id(data())["SERVICEKIT-V1-E0-03"]
    assert r["size"] == "TBD" and r["personDays"] is None and r["cost"] is None
    d = data()
    assert d["projected"]["tbd"] == ["SERVICEKIT-V1-E0-03"]
    assert d["soFar"]["tbd"] == ["SERVICEKIT-V1-E0-03"]  # done, but still not counted


def test_totals_add_up():
    d = data()
    # Projected: SERVICEKIT-V1-E0-01 (3) + SERVICEKIT-V1-E0-02 (8) + IDENTITY-V1-E1-01 (15); SERVICEKIT-V1-E0-03 is TBD, E8 is out of scope.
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
    # SERVICEKIT-V1-E0-01: own build + rework (3.0, scaffolding ignored) + its share of the 11.0
    # covering SERVICEKIT-V1-E0-01 and SERVICEKIT-V1-E0-02, split by person-days 3:8.
    assert rows["SERVICEKIT-V1-E0-01"]["tokenCost"] == 6.0
    assert rows["SERVICEKIT-V1-E0-01"]["tokenCostShared"] is True
    assert rows["SERVICEKIT-V1-E0-02"]["tokenCost"] == 8.0
    # Measured but not priced yet: pending, not $0.
    assert rows["IDENTITY-V1-E1-01"]["tokenCost"] is None and rows["IDENTITY-V1-E1-01"]["tokenCostPending"] is True
    assert [u["key"] for u in data()["ledgerUnassigned"]] == ["IDENTITY-V1-E1"]


def test_ledger_names():
    known = ["SERVICEKIT-V1-E0-05", "CORE-V1-E0-06", "SERVICEKIT-V1-E0-07", "IDENTITY-V1-E1-05", "AUTOREP-V1-E6-03"]
    assert hc.ledger_story_ids("SERVICEKIT-V1-E0-05 to SERVICEKIT-V1-E0-07 · x", known) == known[:3]
    assert hc.ledger_story_ids("IDENTITY-V1-E1-05, CORE-V1-E0-06 · x", known) == ["IDENTITY-V1-E1-05", "CORE-V1-E0-06"]
    assert hc.ledger_story_ids("AUTOREP-V1-E6-03 · x", known) == ["AUTOREP-V1-E6-03"]
    assert hc.ledger_story_ids("IDENTITY-V1-E1 · x", known) == []
    assert hc.ledger_story_ids("Design · x", known) == []


TWO_PHASE = """## E0 · Foundation
### SERVICEKIT-V1-E0-07 · Service template
- **AC1:** something
- **Service:** Platform
- **Sizes:** product S · engineering L
### SERVICEKIT-V1-E0-03 · CI
- **Sizes:** product none · engineering S
### CORE-V1-E0-00 · PRD and epic
- **Sizes:** product XS · engineering none
"""


def test_two_sizes_counted_in_full():
    """CORE-V1-E8-18: a story's days are both phases; none is 0 days."""
    model = dict(MODEL, person_days_per_size={"XS": 1, "S": 3, "M": 8, "L": 15})
    rows = {r["id"]: r for r in hc.build(model, hc.parse_epics(TWO_PHASE), None)["stories"]}
    assert rows["SERVICEKIT-V1-E0-07"]["personDays"] == 18
    assert rows["SERVICEKIT-V1-E0-07"]["size"] == "product S · engineering L"
    assert rows["SERVICEKIT-V1-E0-03"]["personDays"] == 3
    assert rows["CORE-V1-E0-00"]["personDays"] == 1


def test_two_rates():
    """CORE-V1-E8-18: product days at the product manager rate, engineering days at the engineer rate."""
    model = dict(MODEL, person_days_per_size={"XS": 1, "S": 3, "M": 8, "L": 15})
    rows = {r["id"]: r for r in hc.build(model, hc.parse_epics(TWO_PHASE), None)["stories"]}
    assert rows["SERVICEKIT-V1-E0-07"]["cost"] == 3 * 800 + 15 * 1000
    assert rows["SERVICEKIT-V1-E0-07"]["productDays"] == 3 and rows["SERVICEKIT-V1-E0-07"]["engineeringDays"] == 15
    assert rows["CORE-V1-E0-00"]["cost"] == 800


def test_epic_rows_allocated_by_product_days():
    """An epic-level ledger entry named in token_allocation goes to its stories by product days."""
    text = """## E1 · Identity
### IDENTITY-V1-E1-11 · Design: API spec
- **Sizes:** product M · engineering none
### IDENTITY-V1-E1-16 · Design: Read Me
- **Sizes:** product XS · engineering none
"""
    model = dict(MODEL, person_days_per_size={"XS": 1, "S": 3, "M": 8, "L": 15},
                 token_allocation={"areas": {"IDENTITY-V1-E1": {"stories": ["IDENTITY-V1-E1-11", "IDENTITY-V1-E1-16"]}}})
    ledger = {"stories": {"IDENTITY-V1-E1": "IDENTITY-V1-E1 · Login design"},
              "requests": [{"area": "IDENTITY-V1-E1", "kind": "build", "cost_usd": 9.0}]}
    d = hc.build(model, hc.parse_epics(text), ledger)
    rows = {r["id"]: r for r in d["stories"]}
    assert rows["IDENTITY-V1-E1-11"]["tokenCost"] == 8.0
    assert rows["IDENTITY-V1-E1-16"]["tokenCost"] == 1.0
    assert not d["ledgerUnassigned"]


def test_measured_by_phase():
    """CORE-V1-E8-18 AC7: each request's cost goes to its phase, a mixed one by its productShare,
    then to its stories; the two phases add up to the measured total."""
    stories = [{"id": "A-V1-E1-01", "personDays": 11, "productDays": 3, "engineeringDays": 8},
               {"id": "A-V1-E1-02", "personDays": 3, "productDays": 3, "engineeringDays": 0}]
    ledger = {
        "stories": {"A1": "A-V1-E1-01 · One", "A2": "A-V1-E1-02 · Two"},
        "requests": [
            {"session": "s", "n": 1, "area": "A1", "kind": "build", "cost_usd": 2.0, "phase": "product"},
            {"session": "s", "n": 2, "area": "A1", "kind": "rework", "cost_usd": 4.0, "phase": "mixed", "productShare": 0.25},
            {"session": "s", "n": 3, "area": "A2", "kind": "build", "cost_usd": 1.0, "phase": "product"},
            {"session": "s", "n": 4, "area": "Process", "kind": "scaffolding", "cost_usd": 9.0, "phase": "engineering"},
        ],
    }
    m = hc.measured_by_phase(ledger, stories)
    assert m["product"]["A-V1-E1-01"]["cost"] == 3.0
    assert m["engineering"]["A-V1-E1-01"]["cost"] == 3.0
    assert m["product"]["A-V1-E1-02"]["cost"] == 1.0
    assert m["engineering"]["A-V1-E1-02"]["cost"] == 0.0
    whole, _ = hc.measured_token_costs(ledger, stories)
    assert m["product"]["A-V1-E1-01"]["cost"] + m["engineering"]["A-V1-E1-01"]["cost"] == whole["A-V1-E1-01"]["cost"]


def test_measured_by_phase_counts_tokens():
    stories = [{"id": "A-V1-E1-01", "personDays": 3, "productDays": 3, "engineeringDays": 0}]
    ledger = {"stories": {"A1": "A-V1-E1-01 · One"}, "requests": [
        {"session": "s", "n": 1, "area": "A1", "kind": "build", "cost_usd": 1.0, "tokens": 1000,
         "output_tokens": 10, "phase": "mixed", "productShare": 0.5}]}
    m = hc.measured_by_phase(ledger, stories, field="tokens")
    assert m["product"]["A-V1-E1-01"]["cost"] == 500 and m["engineering"]["A-V1-E1-01"]["cost"] == 500
