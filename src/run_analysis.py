"""Runs the whole project in order and writes the headline numbers.

1. src/generate_data.py   made-up accounts, areas, reps and last year's bookings (if missing)
2. src/rebalance.py       redraws territories (results/area_assignment.csv)
3. sql/*.sql              territory balance, headcount and today's design
4. src/quotas.py          three quota methods and 2,000 simulated years
5. src/handover.py        first-year cost of the redraw and a handover allowance

Run: python src/run_analysis.py
"""
from pathlib import Path
import sys
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, SQL, RES = ROOT / "data", ROOT / "sql", ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
import generate_data, rebalance, quotas, handover


def main():
    if not (DATA / "accounts.csv").exists():
        generate_data.main()
    rebalance.main()
    con = duckdb.connect()
    for t in ("areas", "accounts", "reps"):
        con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv_auto('{DATA / (t + '.csv')}')")
    con.execute(f"CREATE TABLE assignment AS SELECT * FROM read_csv_auto('{RES / 'area_assignment.csv'}')")
    out = {}
    for f in sorted(SQL.glob("*.sql")):
        stem = f.stem.split("_", 1)[1]
        df = con.execute(f.read_text()).df()
        df.to_csv(RES / f"{stem}.csv", index=False)
        con.register(stem, df)
        out[stem] = df
    quotas.main()
    handover.main()

    bal = out["balance_by_region"]
    head = out["headcount_by_region"]
    cvp = out["count_versus_potential"].iloc[0]
    q = pd.read_csv(RES / "quota_methods.csv").set_index("method")
    hc = pd.read_csv(RES / "handover_cost.csv").set_index("handover_dip")
    a = pd.read_csv(RES / "area_assignment.csv")
    h = {
        "accounts": int(a.accounts.sum()), "areas": len(a), "reps": int(head.reps.sum()),
        "today_most_to_fewest_accounts": float(cvp.most_to_fewest_accounts),
        "today_richest_to_poorest_potential": float(cvp.richest_to_poorest_potential),
        "today_worst_region_ratio": float(bal.richest_to_poorest_today.max()),
        "redrawn_worst_region_ratio": float(bal.richest_to_poorest_redrawn.max()),
        "areas_changing_hands": int((a.current_rep != a.new_rep).sum()),
        "share_of_accounts_moved": round(a.loc[a.current_rep != a.new_rep, "accounts"].sum() / a.accounts.sum(), 3),
        "today_stronger_rep_ahead": float(q.iloc[0].stronger_rep_finishes_ahead),
        "blend_stronger_rep_ahead": float(q.loc["New territories, half and half", "stronger_rep_finishes_ahead"]),
        "potential_stronger_rep_ahead": float(q.loc["New territories, split by potential", "stronger_rep_finishes_ahead"]),
        "blend_gap_points": float(q.loc["New territories, half and half", "gap_10th_to_90th_points"]),
        "potential_gap_points": float(q.loc["New territories, split by potential", "gap_10th_to_90th_points"]),
        "first_year_cost_no_dip": float(-hc.loc[0.0, "change_versus_today"]),
        "first_year_cost_20pct_dip": float(-hc.loc[0.2, "change_versus_today"]),
        "reps_at_quota_20pct_dip_no_allowance": float(hc.loc[0.2, "reps_at_quota_no_allowance"]),
        "reps_at_quota_20pct_dip_with_allowance": float(hc.loc[0.2, "reps_at_quota_with_allowance"]),
    }
    pd.Series(h).to_csv(RES / "headline_numbers.csv", header=["value"])
    for k, v in h.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
