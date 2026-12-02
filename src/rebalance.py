"""Redraws territories so every rep in a region gets a similar share of estimated potential and a workable load.

For each region, an optimization model gives each postal area to one rep, to:
- keep the rep furthest from the region's average estimated potential as close to it as possible
- keep each rep's selling hours within 20% of the region's average
- move no more than 30% of the region's accounts, so most customer relationships stay put
- hand an area only to a rep whose current territory sits within eight areas of it (areas are numbered in
  geographic order, so this keeps territories in one piece without a full map)

Writes results/area_assignment.csv. Run after src/generate_data.py.
"""
from pathlib import Path
import pandas as pd
import pulp

ROOT = Path(__file__).resolve().parents[1]
MAX_MOVED, HOURS_BAND, REACH = 0.30, 0.20, 8


def solve_region(areas, reps):
    areas = areas.reset_index(drop=True)
    target = areas.estimated_potential.sum() / len(reps)
    avg_hours = areas.hours_needed.sum() / len(reps)
    pos = {r: areas.index[areas.current_rep == r] for r in reps}
    allowed = {(a, r) for a in areas.index for r in reps
               if len(pos[r]) and pos[r].min() - REACH <= a <= pos[r].max() + REACH}
    m = pulp.LpProblem("territories", pulp.LpMinimize)
    x = {k: pulp.LpVariable(f"x_{k[0]}_{k[1].replace('-', '_')}", cat="Binary") for k in allowed}
    dev = {r: pulp.LpVariable(f"dev_{r.replace('-', '_')}", lowBound=0) for r in reps}
    worst = pulp.LpVariable("worst", lowBound=0)
    moved = pulp.lpSum(areas.accounts[a] * (1 - x[(a, r)]) for (a, r) in allowed if areas.current_rep[a] == r)
    m += (1 / target) * worst + (0.25 / (target * len(reps))) * pulp.lpSum(dev.values()) + (0.1 / areas.accounts.sum()) * moved
    for a in areas.index:
        m += pulp.lpSum(x[(a, r)] for r in reps if (a, r) in allowed) == 1
    for r in reps:
        pot = pulp.lpSum(areas.estimated_potential[a] * x[(a, r)] for a in areas.index if (a, r) in allowed)
        hrs = pulp.lpSum(areas.hours_needed[a] * x[(a, r)] for a in areas.index if (a, r) in allowed)
        m += dev[r] >= pot - target
        m += dev[r] >= target - pot
        m += worst >= dev[r]
        m += hrs <= avg_hours * (1 + HOURS_BAND)
        m += hrs >= avg_hours * (1 - HOURS_BAND)
    m += moved <= MAX_MOVED * areas.accounts.sum()
    m.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=30))
    assert pulp.LpStatus[m.status] == "Optimal", pulp.LpStatus[m.status]
    new = {a: r for (a, r), v in x.items() if v.value() > 0.5}
    return areas.assign(new_rep=areas.index.map(new))


def main():
    areas = pd.read_csv(ROOT / "data" / "areas.csv")
    reps = pd.read_csv(ROOT / "data" / "reps.csv")
    out = pd.concat([solve_region(g, list(reps.loc[reps.region == region, "rep"]))
                     for region, g in areas.groupby("region", sort=False)])
    (ROOT / "results").mkdir(exist_ok=True)
    out[["area", "region", "accounts", "estimated_potential", "hours_needed", "current_rep", "new_rep"]] \
        .to_csv(ROOT / "results" / "area_assignment.csv", index=False)
    moved = out.loc[out.current_rep != out.new_rep, "accounts"].sum()
    print(f"{(out.current_rep != out.new_rep).sum()} of {len(out)} areas change hands, "
          f"{moved:,} of {out.accounts.sum():,} accounts ({moved / out.accounts.sum():.0%})")


if __name__ == "__main__":
    main()
