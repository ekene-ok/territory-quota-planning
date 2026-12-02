"""Charts for the README, from results/. Run with CHART_THEME=dark as well for the dark-mode versions."""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "charts"
HL = b.PROJECT["territory-quota-planning"]
SRC = "made-up Tallgrass Software data, 6,586 accounts in 140 postal areas, 24 reps"


def main():
    OUT.mkdir(exist_ok=True)
    a = pd.read_csv(RES / "area_assignment.csv")
    bal = pd.read_csv(RES / "balance_by_region.csv")

    # 1. Potential per rep in each region, today and redrawn
    order = list(bal.region)
    today = a.groupby(["region", "current_rep"]).estimated_potential.sum() / 1e6
    new = a.groupby(["region", "new_rep"]).estimated_potential.sum() / 1e6
    fig, ax = b.chart(height=5.8, label_in=1.75, right_in=1.35, xaxis="ticks")
    ys = list(range(len(order)))[::-1]
    for y, reg in zip(ys, order):
        for vals, dy, col in [(today.loc[reg], 0.17, b.CONTEXT), (new.loc[reg], -0.17, HL)]:
            ax.plot([vals.min(), vals.max()], [y + dy, y + dy], color=col, linewidth=2, solid_capstyle="round")
            ax.scatter(vals, [y + dy] * len(vals), s=34, color=col, zorder=3, linewidths=0)
        r = bal.set_index("region").loc[reg]
        ax.text(17.6, y, f"{r.richest_to_poorest_today:.1f}x  to  {r.richest_to_poorest_redrawn:.1f}x", va="center",
                fontsize=b.VALUE, color=b.INK)
    b._row_labels(ax, ys, order, set(range(len(order))))
    ax.text(17.6, len(order) - 0.45, "richest to poorest", va="center", fontsize=9.5, color=b.MUTED)
    top = ys[0]
    ax.text(today.loc[order[0]].max() + 0.3, top + 0.17, "today", va="center", fontsize=9.5, color=b.MUTED)
    ax.text(new.loc[order[0]].max() + 0.3, top - 0.17, "redrawn", va="center", fontsize=9.5, color=b.INK)
    ax.set_xlim(4, 17.4)
    ax.set_ylim(-0.6, len(order) - 0.2)
    ax.set_xticks([5, 10, 15])
    ax.set_xticklabels(["$5M", "$10M", "$15M"])
    b.titles(fig, f"Moving {pd.read_csv(RES / 'headline_numbers.csv', index_col=0).value['share_of_accounts_moved']:.0%} "
                  "of accounts evens out every region's territories",
             "Estimated yearly potential in each rep's territory, one dot per rep: today above, redrawn below")
    b.credit(fig, SRC)
    b.save(fig, OUT / "01_territory_balance.png")

    # 2. Which quota method rewards skill
    q = pd.read_csv(RES / "quota_methods.csv")
    labels = ["Today: last year plus growth", "Redrawn: last year plus growth", "Redrawn: split by potential",
              "Redrawn: half and half"]
    subs = ["old territories", "new territories", "new territories", "new territories"]
    fig, ax = b.chart(height=4.8, label_in=2.7)
    both = round(q.stronger_rep_finishes_ahead[2:].mean() * 20) / 20
    b.titles(fig, f"Quotas that use potential let the stronger rep finish ahead about {both:.0%} of the time",
             "Chance the more skilled of two reps ends with the higher share of quota, 2,000 simulated years")
    b.hbar(ax, labels, list(q.stronger_rep_finishes_ahead), {2, 3}, lambda v: f"{v:.0%}", HL, xmax=1.0, sublabels=subs, room=0.1)
    b.note_after(ax, f"{q.stronger_rep_finishes_ahead[0]:.0%}", "worse than a coin toss")
    b.note_after(ax, f"{q.stronger_rep_finishes_ahead[2]:.0%}", "but results spread most")
    b.credit(fig, SRC)
    b.save(fig, OUT / "02_quota_fairness.png")

    # 3. How widely reps finish under each method
    fig, ax = b.chart(height=4.8, label_in=2.7)
    b.titles(fig, f"Half-and-half quotas keep most reps between {q.attainment_10th_percentile_rep[3]:.0%} "
                  f"and {q.attainment_90th_percentile_rep[3]:.0%} of quota",
             "Share of quota reached by the middle 80% of reps, with the typical rep as a dot, 2,000 simulated years")
    sub3 = ["tight only because quotas copy past results", "new territories", "new territories", "new territories"]
    b.dotrange(ax, labels, list(q.attainment_median_rep), list(q.attainment_10th_percentile_rep),
               list(q.attainment_90th_percentile_rep), {3}, lambda v: f"{v:.0%}", HL, xlim=(0.7, 1.3), zero=False,
               sublabels=sub3)
    for y, lo, hi, i in zip(range(3, -1, -1), q.attainment_10th_percentile_rep, q.attainment_90th_percentile_rep, range(4)):
        col = b.INK if i == 3 else b.MUTED
        ax.text(lo - 0.008, y, f"{lo:.0%}", ha="right", va="center", fontsize=9.5, color=col)
        ax.text(hi + 0.008, y, f"{hi:.0%}", ha="left", va="center", fontsize=9.5, color=col)
    ax.axvline(1.0, color=b.HAIRLINE, linewidth=1, zorder=0)
    ax.text(1.0, -0.55, "quota", ha="center", va="top", fontsize=9.5, color=b.MUTED)
    b.credit(fig, SRC)
    b.save(fig, OUT / "03_attainment_spread.png")

    # 4. Headcount by region
    h = pd.read_csv(RES / "headcount_by_region.csv")
    fig, ax = b.chart(height=4.6, label_in=2.75)
    b.titles(fig, "Quebec and Greater Toronto each carry about one rep's worth of extra potential",
             "Estimated yearly potential per rep, by region, after redrawing territories")
    b.hbar(ax, list(h.region), list(h.potential_per_rep / 1e6), {0, 1}, lambda v: f"${v:.1f}M", HL, room=0.35,
           sublabels=[f"{r} reps today, {f:.1f} at the company average" for r, f in zip(h.reps, h.reps_at_company_average)])
    b.credit(fig, SRC)
    b.save(fig, OUT / "04_potential_per_rep_by_region.png")


if __name__ == "__main__":
    main()
