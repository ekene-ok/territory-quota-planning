"""Sets next year's quotas three ways on the new territories, then simulates the year 2,000 times to see which
way gives the fairest result: reps' finishes should reflect how well they sell, not which territory they drew.

Quota methods (each adds up to the same company target, 12% above last year):
- History: last year's bookings in the rep's new territory, recast account by account, plus the same growth
- Potential: the company target split by each territory's estimated potential
- Blend: half history, half potential

The baseline is how quotas are set today: today's territories, with last year's bookings plus growth.
Writes results/quota_by_rep.csv and results/quota_methods.csv. Run after src/rebalance.py.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from generate_data import CAPTURE, HOURS_PER_REP

GROWTH, SIMS, SEED = 1.12, 2000, 11


def simulate(accounts, owner_col, reps, rng):
    """Next year's bookings per rep, one row per simulation."""
    load = accounts.groupby(owner_col).hours_needed.sum()
    time_factor = np.minimum(1, HOURS_PER_REP / load) ** 0.6
    f = accounts[owner_col].map(reps.skill * time_factor).to_numpy()
    base = accounts.true_potential.to_numpy() * CAPTURE * GROWTH * f
    noise = rng.lognormal(-0.08, 0.4, (SIMS, len(accounts)))
    codes, names = pd.factorize(accounts[owner_col])
    out = np.zeros((SIMS, len(names)))
    for j in range(len(names)):
        out[:, j] = (base[codes == j] * noise[:, codes == j]).sum(axis=1)
    return pd.DataFrame(out, columns=names)


def score(bookings, quota, skill):
    att = bookings[quota.index] / quota.values
    at_quota = (att >= 1).mean(axis=1)
    p10, p90 = att.quantile(0.1, axis=1), att.quantile(0.9, axis=1)
    # Chance that, of two reps picked at random, the more skilled one finishes with the higher attainment
    sk = skill[quota.index].to_numpy()
    better = sk[:, None] > sk[None, :]
    a = att.to_numpy()
    ahead = (a[:, :, None] > a[:, None, :]) & better[None]
    stronger_ahead = ahead.sum(axis=(1, 2)) / better.sum()
    return {"share_of_reps_at_quota": round(at_quota.mean(), 3),
            "attainment_10th_percentile_rep": round(p10.mean(), 3),
            "attainment_median_rep": round(att.median(axis=1).mean(), 3),
            "attainment_90th_percentile_rep": round(p90.mean(), 3),
            "gap_10th_to_90th_points": round((p90 - p10).mean() * 100, 1),
            "stronger_rep_finishes_ahead": round(stronger_ahead.mean(), 3)}


def main():
    rng = np.random.default_rng(SEED)
    accounts = pd.read_csv(ROOT / "data" / "accounts.csv")
    reps = pd.read_csv(ROOT / "data" / "reps.csv").set_index("rep")
    assign = pd.read_csv(ROOT / "results" / "area_assignment.csv")
    accounts["new_rep"] = accounts.area.map(assign.set_index("area").new_rep)
    target = accounts.last_year_bookings.sum() * GROWTH

    old_hist = accounts.groupby("current_rep").last_year_bookings.sum()
    new_hist = accounts.groupby("new_rep").last_year_bookings.sum()
    new_pot = assign.groupby("new_rep").estimated_potential.sum()
    q = pd.DataFrame({
        "baseline_today": old_hist * target / old_hist.sum(),
        "history": new_hist * target / new_hist.sum(),
        "potential": new_pot * target / new_pot.sum(),
    })
    q["blend"] = 0.5 * q.history + 0.5 * q.potential
    q = q.round(-3)

    old_sim = simulate(accounts, "current_rep", reps, rng)
    new_sim = simulate(accounts, "new_rep", reps, rng)
    rows = [dict(method="Today: old territories, last year plus growth", **score(old_sim, q.baseline_today, reps.skill))]
    for col, label in [("history", "New territories, last year plus growth"),
                       ("potential", "New territories, split by potential"),
                       ("blend", "New territories, half and half")]:
        rows.append(dict(method=label, **score(new_sim, q[col], reps.skill)))
    res = pd.DataFrame(rows)
    q.index.name = "rep"
    q["expected_bookings_new_territory"] = new_sim.mean().round(-3)
    q.to_csv(ROOT / "results" / "quota_by_rep.csv")
    res.to_csv(ROOT / "results" / "quota_methods.csv", index=False)
    print(f"company target ${target / 1e6:.1f}M, expected bookings ${new_sim.sum(axis=1).mean() / 1e6:.1f}M")
    print(res.to_string(index=False))


if __name__ == "__main__":
    main()
