"""Tests for the Product and Engineering split in scripts/costs/build_costs.py (CORE-V1-E8-16; by
each request's phase since CORE-V1-E8-18), on a small synthetic ledger. Run: npm run test:costs"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import build_costs as bc  # noqa: E402

NAMES = {"A": "Story A (design, then built)", "B": "Story B (code)"}


def row(n, area, kind, tokens, cost, phase="engineering", share=None):
    r = {"session": "s", "n": n, "area": area, "kind": kind, "tokens": tokens, "cost_usd": cost, "phase": phase}
    if share is not None:
        r["productShare"] = share
    return r


ROWS = [
    row(1, "A", "build", 300, 3.0, "product"),
    row(2, "A", "rework", 100, 1.0, "mixed", 0.5),
    row(3, "B", "build", 200, 2.0),
    row(4, "Process", "scaffolding", 50, 0.5),
    row(5, "Planning", "scaffolding", 50, 1.5, "product"),
]
PROJECTED = [
    {"id": "X-1", "title": "PM story", "size": "S", "issue": 1, "owner": "product", "tokens": 10.0},
    {"id": "X-2", "title": "Eng story", "size": "M", "issue": 2, "owner": "engineering", "tokens": 30.0},
]


def test_sides_add_up_to_the_whole():
    out = bc.by_side(ROWS, NAMES, 2.0, PROJECTED)
    p, e = out["product"], out["engineering"]
    # Story A: build 3.0 Product, rework 1.0 mixed half and half, so 3.5 Product and 0.5 Engineering. Story B: 2.0 Engineering. Planning 1.5 Product, Process 0.5 Engineering.
    assert p["storyTotals"]["cost"] == 3.5
    assert e["storyTotals"]["cost"] == 2.5
    # Overhead 2.0 shared by measured cost: Product 5.0 of 8, Engineering 3.0 of 8.
    assert p["soFar"] == pytest.approx(5.0 + 2.0 * 5.0 / 8, abs=0.01)
    assert e["soFar"] == pytest.approx(3.0 + 2.0 * 3.0 / 8, abs=0.01)
    assert p["soFar"] + e["soFar"] == pytest.approx(10.0, abs=0.01)
    assert (p["projectedCost"], e["projectedCost"]) == (10.0, 30.0)
    assert p["total"] + e["total"] == pytest.approx(50.0, abs=0.01)


def test_a_story_sits_on_each_side_by_its_requests_phases():
    out = bc.by_side(ROWS, NAMES, 0, [])
    a_p = next(s for s in out["product"]["stories"] if s["key"] == "A")
    a_e = next(s for s in out["engineering"]["stories"] if s["key"] == "A")
    assert (a_p["totalCost"], a_p["tokens"]) == (3.5, 350)
    assert (a_e["totalCost"], a_e["reworkCost"], a_e["tokens"]) == (0.5, 0.5, 50)
    assert a_e["yield"] == 0    # Engineering did only rework on story A
    assert not any(s["key"] == "B" for s in out["product"]["stories"])


def test_request_without_a_phase_stops_the_build():
    bare = {k: v for k, v in row(6, "Questions", "scaffolding", 10, 0.1).items() if k != "phase"}
    with pytest.raises(SystemExit):
        bc.by_side(ROWS + [bare], NAMES, 0, [])


def test_mixed_request_needs_its_share():
    with pytest.raises(SystemExit):
        bc.product_share(row(7, "A", "build", 10, 0.1, "mixed"))
    with pytest.raises(SystemExit):
        bc.product_share(row(8, "A", "build", 10, 0.1, "mixed", 1.0))


def test_every_real_request_has_a_phase():
    import json
    root = os.path.join(os.path.dirname(__file__), "..", "..", "..")
    ledger = json.load(open(os.path.join(root, bc.LEDGER), encoding="utf-8"))
    for r in ledger["requests"]:
        assert 0 <= bc.product_share(r) <= 1
        assert (r["phase"] == "mixed") == ("productShare" in r)
        assert r["phase"] != "mixed" or r.get("phaseNote")


def test_epic_grid_rows_and_dashes():
    classes = {"epics": {"P0-SITE": {"epic": "CORE-V1-E0", "why": "site"}}}
    rows = [row(1, "IDENTITY-V1-E1-09-E4-05", "build", 100, 2.0), row(2, "P0-SITE", "rework", 50, 1.0),
            row(3, "Planning", "scaffolding", 10, 0.5, "product")]
    proj = [{"id": "UPLOAD-V1-E2-01", "title": "t", "size": "S", "issue": 1, "epic": "UPLOAD-V1-E2", "owner": "product", "tokens": 5.0}]
    sides = bc.by_side(rows, {"IDENTITY-V1-E1-09-E4-05": "x", "P0-SITE": "y"}, 0, proj)
    grid = bc.by_epic(rows, classes, sides, proj, {"IDENTITY-V1-E1": "Identity"})
    by_key = {r["key"]: r for r in grid["rows"]}
    assert list(by_key) == ["CORE-V1-E0", "IDENTITY-V1-E1", "UPLOAD-V1-E2"]          # a two-epic area goes to the first epic
    assert by_key["IDENTITY-V1-E1"]["product"]["actual"] is None             # no data: "—" on the page
    assert by_key["CORE-V1-E0"]["engineering"]["actual"]["rework"] == 1.0
    assert by_key["UPLOAD-V1-E2"]["product"]["projected"] == 5.0
    assert grid["prereq"]["product"]["actual"]["build"] is None       # pre-requisites have no build/rework split
    assert grid["total"]["grand"] == {"actual": 3.5, "projected": 5.0, "total": 8.5}


def test_area_without_epic_stops_the_build():
    with pytest.raises(SystemExit):
        bc.epic_of("SOMETHING-NEW", {"epics": {}})


def test_projected_split_by_phase():
    """CORE-V1-E8-18: a story's projected tokens go to each side by phase."""
    proj = [{"id": "X-3", "title": "Both", "size": "product S · engineering M", "issue": 3, "epic": "X",
             "tokens": 12.0, "tokensBySide": {"product": 2.0, "engineering": 10.0}}]
    assert bc.side_tokens(proj[0], "product") == 2.0 and bc.side_tokens(proj[0], "engineering") == 10.0
    assert bc.side_tokens({"tokens": 5.0, "owner": "product"}, "engineering") == 0


def test_shared_entry_split_by_size():
    """A ledger entry naming several stories is shared over them by their days, each in its own story (PR #363)."""
    rows = [row(1, "IDENTITY-V1-E1-09-E4-05", "build", 90, 9.0)]
    names = {"IDENTITY-V1-E1-09-E4-05": "IDENTITY-V1-E1-09, REVIEW-V1-E4-05 · UI components"}
    out, names2 = bc.split_shared(rows, names, {"IDENTITY-V1-E1-09": 2, "REVIEW-V1-E4-05": 1},
                                  {"IDENTITY-V1-E1-09": "Account screens", "REVIEW-V1-E4-05": "Admin"})
    by = {r["area"]: r for r in out}
    assert by["IDENTITY-V1-E1-09"]["cost_usd"] == 6.0 and by["REVIEW-V1-E4-05"]["cost_usd"] == 3.0
    assert sum(r["tokens"] for r in out) == 90
    assert names2["REVIEW-V1-E4-05"] == "REVIEW-V1-E4-05 · Admin"
    assert all(r["phase"] == "engineering" for r in out)  # each share keeps its request's phase
    assert "REVIEW-V1-E4-05" not in names  # the input is not changed
