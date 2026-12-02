"""Charts for the README, from results/. Run with CHART_THEME=dark as well for the dark-mode versions."""
from pathlib import Path
import sys
import matplotlib.pyplot as plt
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

    # 3. Fair and steady together: today's plan is steady only because it copies the past
    fig, ax = b.chart(height=5.8, label_in=0.45, xaxis=True)
    b.titles(fig, "Only half-and-half quotas are both fair and steady",
             "Each dot is one way of setting quotas, 2,000 simulated years")
    fair, spread = list(q.stronger_rep_finishes_ahead), list(q.gap_10th_to_90th_points)
    names = ["Today", "Redrawn, last year plus growth", "Redrawn, split by potential", "Redrawn, half and half"]
    notes = ["steady only because quotas copy past results", "", "fairest, but results swing most", ""]
    ax.add_patch(plt.Rectangle((0.65, 10), 0.27, 20, color=HL, alpha=0.08, linewidth=0, zorder=0))
    ax.text(0.66, 11, "fair and steady", ha="left", va="top", fontsize=10, color=b.MUTED)
    place = [("left", 0.012, 0), ("right", -0.012, 0), ("right", -0.012, 0), ("left", 0.012, 0)]
    for k, (x, y) in enumerate(zip(fair, spread)):
        hl = k == 3
        ax.scatter([x], [y], s=110, color=HL if hl else b.CONTEXT, zorder=3, linewidths=0)
        ha, dx, _ = place[k]
        ax.text(x + dx, y - 0.6, names[k], ha=ha, va="bottom", fontsize=b.VALUE, color=b.INK if hl else b.MUTED)
        detail = f"{x:.0%} fair, {y:.0f}-point spread" + (f"; {notes[k]}" if notes[k] else "")
        ax.text(x + dx, y + 0.6, detail, ha=ha, va="top", fontsize=9.5, color=b.INK if hl else b.MUTED,
                bbox=dict(facecolor=b.SURFACE, edgecolor="none", pad=1, alpha=0.9) if k == 0 else None)
    ax.set_xlim(0.35, 0.92)
    ax.set_ylim(42, 10)   # smaller spread at the top: up is steadier
    ax.set_xticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_yticks([15, 25, 35])
    ax.set_yticklabels(["15 pts", "25 pts", "35 pts"])
    b.line_axes(ax)
    ax.set_xlabel("Fairer: chance the stronger of two reps finishes ahead (50% is luck)", fontsize=10, color=b.MUTED,
                  loc="left")
    ax.text(0, 1.03, "Steadier toward the top: gap between low and high finishers, in points of quota",
            transform=ax.transAxes, ha="left", va="bottom", fontsize=10, color=b.MUTED)
    ax.axvline(0.5, color=b.HAIRLINE, linewidth=1, zorder=0)
    b.credit(fig, SRC)
    b.save(fig, OUT / "03_fair_and_steady.png")

    # 4. Headcount by region
    h = pd.read_csv(RES / "headcount_by_region.csv")
    fig, ax = b.chart(height=4.6, label_in=2.75)
    b.titles(fig, "Quebec and Greater Toronto each carry about one rep's worth of extra potential",
             "Estimated yearly potential per rep, by region, after redrawing territories")
    b.hbar(ax, list(h.region), list(h.potential_per_rep / 1e6), {0, 1}, lambda v: f"${v:.1f}M", HL, room=0.35,
           sublabels=[f"{r} reps today, {f:.1f} at the company average" for r, f in zip(h.reps, h.reps_at_company_average)])
    b.credit(fig, SRC)
    b.save(fig, OUT / "04_potential_per_rep_by_region.png")

    # 5. What the redraw costs in its first year
    h = pd.read_csv(RES / "handover_cost.csv")
    fig, ax = b.chart(height=4.4, label_in=2.5)
    b.titles(fig, f"Redrawing costs {-h.change_versus_today_pct[0]:.0%} of first-year sales before any handover slowdown",
             "Expected first-year sales lost against today's territories, by how much moved accounts slow down")
    labs = ["No slowdown", "Moved accounts sell 10% less", "Moved accounts sell 20% less", "Moved accounts sell 30% less"]
    vals = [-v / 1e6 for v in h.change_versus_today]
    b.hbar(ax, labs, vals, {0}, lambda v: f"${v:.1f}M", HL, room=0.75)
    b.note_after(ax, f"${vals[0]:.1f}M", "the strongest reps give up rich accounts")
    b.credit(fig, SRC)
    b.save(fig, OUT / "05_handover_cost.png")


if __name__ == "__main__":
    main()
