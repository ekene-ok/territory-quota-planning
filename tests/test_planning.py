"""Run: python -m pytest tests"""
from pathlib import Path
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def setup_module():
    subprocess.run([sys.executable, "src/generate_data.py"], cwd=ROOT, check=True, capture_output=True)
    subprocess.run([sys.executable, "src/run_analysis.py"], cwd=ROOT, check=True, capture_output=True)


def test_every_area_has_one_rep_in_its_own_region():
    a = pd.read_csv(ROOT / "results" / "area_assignment.csv")
    reps = pd.read_csv(ROOT / "data" / "reps.csv").set_index("rep").region
    assert a.new_rep.notna().all() and (a.new_rep.map(reps) == a.region).all()


def test_redrawn_territories_are_more_even_and_respect_the_move_limit():
    b = pd.read_csv(ROOT / "results" / "balance_by_region.csv")
    assert (b.richest_to_poorest_redrawn <= b.richest_to_poorest_today).all()
    assert (b.share_of_accounts_moved <= 0.30 + 1e-9).all()


def test_quotas_add_up_to_the_same_target():
    q = pd.read_csv(ROOT / "results" / "quota_by_rep.csv")
    totals = q[["history", "potential", "blend", "baseline_today"]].sum()
    assert (totals.max() - totals.min()) / totals.mean() < 0.001


def test_headline_fairness_result():
    h = pd.read_csv(ROOT / "results" / "headline_numbers.csv", index_col=0)["value"]
    assert float(h["today_stronger_rep_ahead"]) < 0.5 < float(h["blend_stronger_rep_ahead"])


def test_handover_allowance_keeps_quotas_reachable():
    h = pd.read_csv(ROOT / "results" / "handover_cost.csv").set_index("handover_dip")
    assert (h.change_versus_today < 0).all() and h.change_versus_today.is_monotonic_decreasing
    assert h.loc[0.2, "reps_at_quota_with_allowance"] > h.loc[0.2, "reps_at_quota_no_allowance"]
    assert abs(h.loc[0.2, "stronger_rep_ahead_with_allowance"] - h.loc[0.0, "stronger_rep_ahead_with_allowance"]) < 0.02
