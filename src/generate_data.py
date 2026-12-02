"""Made-up accounts, reps and last year's bookings for Tallgrass Software, a fictional company selling
workforce software to mid-sized businesses across Canada.

Territories are built from postal areas. Today's territories were drawn years ago to give each rep a similar
number of accounts, so they ignore how much each area could spend. Planted on purpose:
- large companies cluster in a few downtown areas, so equal account counts hide very unequal potential
- the potential estimate planners can see is noisy (off by about 30% for a typical area)
- what a rep books depends on their area's real potential, their skill, whether they have time to work it, and luck

Writes data/accounts.csv, data/areas.csv and data/reps.csv. Run: python src/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 2026
ROOT = Path(__file__).resolve().parents[1]
# region: (code, reps, areas, share of areas that are dense business districts)
REGIONS = {
    "British Columbia":      ("BC", 4, 22, 0.15),
    "Alberta and Prairies":  ("AP", 4, 26, 0.10),
    "Greater Toronto":       ("GT", 6, 30, 0.20),
    "Rest of Ontario":       ("ON", 4, 24, 0.08),
    "Quebec":                ("QC", 4, 24, 0.12),
    "Atlantic Canada":       ("AT", 2, 14, 0.07),
}
CAPTURE = 0.115           # share of real potential a typical rep books in a year with enough time
HOURS_PER_REP = 1_700     # selling hours a year
ESTIMATE_ERROR = 0.30     # typical error in the potential estimate planners see, per area
INDUSTRIES = ["Healthcare", "Manufacturing", "Retail", "Professional services", "Construction", "Hospitality"]


def main():
    rng = np.random.default_rng(SEED)
    areas, accounts, reps = [], [], []
    for region, (code, n_reps, n_areas, dense_share) in REGIONS.items():
        dense = rng.random(n_areas) < dense_share
        dense[0] = True
        for a in range(n_areas):
            area = f"{code}{a + 1:02d}"
            n_acc = rng.poisson(60 if dense[a] else 45)
            size = rng.lognormal(np.log(260 if dense[a] else 85), 0.8, n_acc).round()
            customer = rng.random(n_acc) < 0.35
            potential = np.round(size * rng.lognormal(np.log(180), 0.5, n_acc), -2)         # yearly spend still to win
            hours = np.round(np.where(customer, 4.6, 2.6) * (1 + np.log1p(size) / 6), 1)        # selling time each account needs
            for i in range(n_acc):
                accounts.append(dict(account_id=f"{area}-{i + 1:03d}", area=area, region=region,
                                     industry=rng.choice(INDUSTRIES), employees=int(size[i]),
                                     customer=bool(customer[i]), true_potential=potential[i], hours_needed=hours[i]))
            true_pot = potential.sum()
            est = round(true_pot * rng.lognormal(0, ESTIMATE_ERROR), -3)
            areas.append(dict(area=area, region=region, dense_business_district=bool(dense[a]), accounts=n_acc,
                              estimated_potential=est, true_potential=true_pot, hours_needed=round(hours.sum())))
        for r in range(n_reps):
            reps.append(dict(rep=f"{code}-{r + 1}", region=region, skill=round(rng.normal(1, 0.12), 3)))
    areas, accounts, reps = pd.DataFrame(areas), pd.DataFrame(accounts), pd.DataFrame(reps)

    # Today's territories: areas in code order, split so each rep gets a similar number of accounts
    owner = {}
    for region, g in areas.groupby("region", sort=False):
        names = list(reps.loc[reps.region == region, "rep"])
        cum = g.accounts.cumsum() - g.accounts / 2
        idx = np.minimum((cum / g.accounts.sum() * len(names)).astype(int), len(names) - 1)
        owner.update(dict(zip(g.area, [names[i] for i in idx])))
    areas["current_rep"] = areas.area.map(owner)
    accounts["current_rep"] = accounts.area.map(owner)

    # Last year's bookings, account by account, on today's territories
    skill = reps.set_index("rep").skill
    load = accounts.groupby("current_rep").hours_needed.sum()
    time_factor = np.minimum(1, HOURS_PER_REP / load) ** 0.6
    f = accounts.current_rep.map(skill * time_factor)
    accounts["last_year_bookings"] = np.round(accounts.true_potential * CAPTURE * f
                                              * rng.lognormal(-0.08, 0.4, len(accounts)), -2)
    (ROOT / "data").mkdir(exist_ok=True)
    areas.to_csv(ROOT / "data" / "areas.csv", index=False)
    accounts.to_csv(ROOT / "data" / "accounts.csv", index=False)
    reps.to_csv(ROOT / "data" / "reps.csv", index=False)
    print(f"{len(accounts):,} accounts in {len(areas)} areas, {len(reps)} reps, "
          f"last year ${accounts.last_year_bookings.sum() / 1e6:.1f}M booked")


if __name__ == "__main__":
    main()
