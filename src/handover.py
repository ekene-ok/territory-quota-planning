"""What the redraw costs in its first year, and how to keep quotas fair while it settles.

Two effects the main simulation leaves out:
- Bookings already shift when territories change, because potential moves between reps of different skill
- An account that changes reps usually books less for a while (the handover dip). Real dips vary, so this tests
  0% to 30% on every moved account rather than picking one number

For each dip it compares first-year bookings with today's territories, and checks whether half-and-half quotas
stay fair with and without a handover allowance (each moved account's share of quota cut by the same dip).
Writes results/handover_cost.csv. Run after src/quotas.py.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from quotas import SEED, simulate, score

DIPS = [0.0, 0.10, 0.20, 0.30]


def main():
    accounts = pd.read_csv(ROOT / "data" / "accounts.csv")
    reps = pd.read_csv(ROOT / "data" / "reps.csv").set_index("rep")
    assign = pd.read_csv(ROOT / "results" / "area_assignment.csv").set_index("area")
    accounts["new_rep"] = accounts.area.map(assign.new_rep)
    moved = (accounts.current_rep != accounts.new_rep).to_numpy()
    quota = pd.read_csv(ROOT / "results" / "quota_by_rep.csv").set_index("rep")

    # Same random draws for every dip, so only the dip changes between rows
    rng = np.random.default_rng(SEED)
    today = simulate(accounts, "current_rep", reps, rng).sum(axis=1).mean()
    rows = []
    for dip in DIPS:
        acc = accounts.copy()
        acc["true_potential"] = np.where(moved, acc.true_potential * (1 - dip), acc.true_potential)
        sim = simulate(acc, "new_rep", reps, np.random.default_rng(SEED + 1))
        # Handover allowance: lower each rep's quota by the dip on the share of their potential that just moved to them
        pot = assign.groupby("new_rep").estimated_potential.sum()
        moved_pot = accounts[moved].groupby("new_rep").true_potential.sum().reindex(pot.index, fill_value=0)
        moved_share = moved_pot / accounts.groupby("new_rep").true_potential.sum()
        allowed = quota.blend * (1 - dip * moved_share)
        no_allow, allow = score(sim, quota.blend, reps.skill), score(sim, allowed, reps.skill)
        total = sim.sum(axis=1).mean()
        rows.append({"handover_dip": dip,
                     "first_year_bookings": round(total, -3),
                     "change_versus_today": round(total - today, -3),
                     "change_versus_today_pct": round(total / today - 1, 4),
                     "stronger_rep_ahead_no_allowance": no_allow["stronger_rep_finishes_ahead"],
                     "stronger_rep_ahead_with_allowance": allow["stronger_rep_finishes_ahead"],
                     "reps_at_quota_no_allowance": no_allow["share_of_reps_at_quota"],
                     "reps_at_quota_with_allowance": allow["share_of_reps_at_quota"]})
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "results" / "handover_cost.csv", index=False)
    print(f"today's territories: ${today / 1e6:.2f}M expected bookings")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
