"""Tests for scripts/costs/issue_fields.py (CORE-V1-E8-18 PR 3c). Run: npm run test:costs"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import issue_fields as f  # noqa: E402


def req(session, n, ts, area="A1", kind="build", cost=1.0, phase="product", share=None):
    r = {"session": session, "n": n, "ts": ts, "area": area, "kind": kind, "cost_usd": cost,
         "tokens": 100, "output_tokens": 1, "phase": phase}
    if share is not None:
        r["productShare"] = share
    return r


def test_gaps_capped_and_last_request_gets_thirty_minutes():
    rows = [req("s", 1, "2026-11-30T10:00:00Z"), req("s", 2, "2026-11-30T10:10:00Z"),
            req("s", 3, "2026-11-30T12:00:00Z"), req("t", 1, "2026-11-30T09:00:00Z")]
    m, last = f.request_minutes(rows)
    assert m[("s", 1)] == 10 and m[("s", 2)] == 30  # 110 minutes capped at 30
    assert last == 30 and m[("s", 3)] == 30 and m[("t", 1)] == 30


def test_six_values_by_phase():
    stories = [{"id": "A-V1-E1-01", "sizes": {"product": "S", "engineering": "M"},
                "productDays": 3, "engineeringDays": 8, "personDays": 11}]
    ledger = {"stories": {"A1": "A-V1-E1-01 · One"}, "requests": [
        req("s", 1, "2026-11-30T10:00:00Z", cost=2.0, phase="mixed", share=0.5),
        req("s", 2, "2026-11-30T10:24:00Z", cost=1.0, phase="engineering")]}
    by_size = {"product": {"S": {"usd": 1.0}}, "engineering": {"M": {"usd": 3.0}}}
    v, _ = f.compute(stories, ledger, {}, by_size, 0.25, {"S": 3, "M": 8})
    s = v["A-V1-E1-01"]
    # Request 1: 24 minutes, half each phase; request 2 (last): 30 minutes, engineering.
    assert s["Product Actual"] == round(12 / 60 / 8, 2) and s["Eng Actual"] == round(42 / 60 / 8, 2)
    assert s["Product Estimate"] == 3 and s["Eng Estimate"] == 8
    assert s["P&E Actual Token Cost"] == 3.0 and s["P&E Proj Token Cost"] == 5.0


def test_scaffolding_time_shared_over_the_sessions_stories():
    stories = [{"id": "A-V1-E1-01", "sizes": {"product": "S", "engineering": "none"},
                "productDays": 3, "engineeringDays": 0, "personDays": 3},
               {"id": "A-V1-E1-02", "sizes": {"product": "S", "engineering": "none"},
                "productDays": 3, "engineeringDays": 0, "personDays": 3}]
    ledger = {"stories": {"A1": "A-V1-E1-01 · One", "A2": "A-V1-E1-02 · Two"}, "requests": [
        req("s", 1, "2026-11-30T10:00:00Z", area="A1"),
        req("s", 2, "2026-11-30T10:10:00Z", area="A2"),
        req("s", 3, "2026-11-30T10:30:00Z", area="Process", kind="scaffolding", phase="engineering")]}
    by_size = {"product": {"S": {"usd": 1.0}}, "engineering": {}}
    v, _ = f.compute(stories, ledger, {}, by_size, 0.25, {"S": 3})
    # Story time: 10 and 20 minutes; the 30 scaffolding minutes (engineering) split 1:2.
    assert v["A-V1-E1-01"]["Product Actual"] == round(10 / 480, 2) and v["A-V1-E1-01"]["Eng Actual"] == round(10 / 480, 2)
    assert v["A-V1-E1-02"]["Product Actual"] == round(20 / 480, 2) and v["A-V1-E1-02"]["Eng Actual"] == round(20 / 480, 2)
