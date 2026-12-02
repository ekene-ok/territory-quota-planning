# Are sales territories and quotas fair, and how would you redraw them?

**In one line:** some reps' territories hold nearly three times the potential of others. Moving a quarter of accounts and changing how quotas are set lets skill decide who finishes ahead, but it costs about 2% to 8% of first-year sales.

Tallgrass Software is a made-up company with 24 reps selling to 6,586 businesses across Canada. Its territories were drawn years ago to give each rep a similar number of accounts. I asked three questions: are the territories fair, how few accounts would need to move to fix them, and which way of setting quotas rewards the reps who sell best.

## What I found

- **Equal accounts hid unequal potential:** the richest territory could spend 2.9 times as much as the poorest, and within Quebec the gap was 2.6 times
- **Moving 25% of accounts fixes most of it:** handing 34 of 140 postal areas to a different rep brings every region's reps within 1.3 times of each other
- **Today's quotas punish the best reps:** quotas set at last year plus growth raise the bar most for whoever sold most. The stronger of two reps finishes ahead only 43% of the time, worse than a coin toss
- **Only half and half is both fair and steady:** quotas set half on last year's sales and half on potential let the stronger rep win 70% of the time. Potential alone is barely fairer (72%) but spreads results far more, because the potential estimate is rough
- **Fairness has a first-year price:** today the stronger reps happen to hold richer territories, so evening them out costs about $0.6M (2%) of sales. If moved accounts sell 20% less while they settle with a new rep, the cost reaches $2.2M (8%)
- **Quotas must allow for the handover:** without an allowance, that 20% slowdown cuts the share of reps at quota from 33% to 17%. Lowering quota on newly moved accounts keeps it at 33%, and fairness holds either way

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_territory_balance_dark.png">
  <img alt="Moving 25% of accounts evens out every region's territories" src="charts/01_territory_balance.png">
</picture>

**How to read it:** each dot is one rep's territory. The upper grey line is today; the lower line is after redrawing. Shorter lines mean fairer territories.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/03_fair_and_steady_dark.png">
  <img alt="Only half-and-half quotas are both fair and steady" src="charts/03_fair_and_steady.png">
</picture>

**How to read it:** further right means skill decides more often; higher means reps finish closer together. Today's plan sits high only because each quota copies the rep's own past results, so it is steady but unfair.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/05_handover_cost_dark.png">
  <img alt="Redrawing costs 2% of first-year sales before any handover slowdown" src="charts/05_handover_cost.png">
</picture>

**How to read it:** each bar is the first-year sales lost against keeping today's territories. The top bar is the cost with a perfect handover; the rest add a slowdown on moved accounts.

## What I'd do

1. **Redraw territories** by moving the 34 areas, after checking each move against open deals and long-standing customer contacts. Agree with leadership up front that year one will dip by 2% to 8%
2. **Set quotas half on last year's sales and half on potential**, and lower quota on newly moved accounts by the expected slowdown for the first year
3. **Put the next two hires in Quebec and Greater Toronto,** which each carry about one rep's worth of extra potential. Then check the company target against what the territories can deliver

## Why it matters

When quota results come down to territory luck, strong reps get discouraged and rich areas go under-worked. The redraw costs sales in year one, so its payback has to come later: strong reps stop being punished for good years, and fewer leave. This analysis covers one year only, so that payback is still a judgement rather than a result. The same simulation shows the target is about 4% above what the territories will likely deliver, so only about a third of reps would hit quota under any method.

## Words used here

- **Territory:** the group of postal areas, and the businesses in them, that one rep is responsible for
- **Potential:** what the businesses in a territory could still spend with the company in a year
- **Quota:** the sales target a rep is paid against
- **Quota attainment:** a rep's sales as a share of their quota

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

### Data

`src/generate_data.py` (seed 2026) writes synthetic data: 6,586 accounts in 140 postal areas across six regions, 24 reps, and last year's bookings ($26.7M) account by account. Planted:

- Large companies cluster in a few dense business districts, so equal account counts hide unequal potential
- Planners see only an estimate of each area's potential, off by about 30% for a typical area
- Bookings depend on the area's true potential, the rep's skill (about plus or minus 12%), whether they have enough selling hours (1,700 a year), and account-level luck

### Redrawing territories (`src/rebalance.py`)

A mixed-integer model for each region (PuLP with the CBC solver) gives each postal area to one rep:

- **Objective:** minimize the largest gap between any rep's estimated potential and the regional average, then the total gap, then the number of accounts moved
- **Hours:** each rep's selling hours stay within 20% of the regional average
- **Disruption:** no more than 30% of a region's accounts move
- **Neighbours:** an area can only go to a rep whose current territory is within eight areas of it in geographic order

| Region | Richest to poorest today | Redrawn | Accounts moved |
|---|---|---|---|
| Quebec | 2.58 | 1.32 | 312 (28%) |
| British Columbia | 2.54 | 1.24 | 268 (27%) |
| Rest of Ontario | 2.45 | 1.17 | 308 (27%) |
| Alberta and Prairies | 1.79 | 1.05 | 349 (30%) |
| Greater Toronto | 1.70 | 1.03 | 278 (19%) |
| Atlantic Canada | 1.60 | 1.00 | 143 (21%) |

### Quotas (`src/quotas.py`)

Every method splits the same company target, last year plus 12% ($29.9M). Last year's bookings are recast to the new territories account by account. The year is then simulated 2,000 times with the same luck model.

| Method | Reps at quota | Middle 80% of reps (share of quota) | Stronger rep finishes ahead |
|---|---|---|---|
| Today: old territories, last year plus growth | 44% | 91% to 106% | 43% |
| Redrawn, last year plus growth | 41% | 83% to 108% | 56% |
| Redrawn, split by potential | 29% | 82% to 118% | 72% |
| Redrawn, half and half | 33% | 82% to 108% | 70% |

"Stronger rep finishes ahead" is the share of rep pairs where the more skilled rep ends with higher attainment, averaged over all simulations. Potential alone beats half and half on this measure in 76% of simulated years, but by 1.8 points on average, less than the typical swing from one year to the next (2.2 points). Half and half is the pick because it narrows the spread by 10 points and leans less on a rough potential estimate. Today's quotas look tight (most reps between 91% and 106%) because they copy each rep's past results, including their skill. That is exactly why the stronger rep tends to finish behind.

The territories are likely to book about $28.7M against the $29.9M target, so the share of reps at quota is low under every method. A real plan would either lower the target or accept that about a third of reps hit it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_quota_fairness_dark.png">
  <img alt="Quotas that use potential let the stronger rep finish ahead about 70% of the time" src="charts/02_quota_fairness.png">
</picture>

### First-year cost and the handover allowance (`src/handover.py`)

The redraw changes sales in two ways the quota comparison leaves out. First, potential moves between reps of different skill. In this data the stronger reps hold richer territories today (correlation 0.41 between skill and territory potential, 0.24 after the redraw), so evening out potential moves it toward weaker reps. Second, an account that changes reps usually sells less for a while. Real slowdowns vary, so the script tests 0% to 30% on every moved account, using the same random draws for each.

| Slowdown on moved accounts | First-year sales | Against today | Reps at quota, no allowance | Reps at quota, with allowance | Stronger rep ahead, with allowance |
|---|---|---|---|---|---|
| None | $28.7M | -$0.6M (-1.9%) | 33% | 33% | 70% |
| 10% | $27.8M | -$1.4M (-4.8%) | 24% | 33% | 70% |
| 20% | $27.0M | -$2.2M (-7.7%) | 17% | 33% | 70% |
| 30% | $26.2M | -$3.1M (-10.5%) | 11% | 33% | 70% |

The allowance lowers each rep's half-and-half quota by the slowdown times the share of their territory's potential that just moved to them. Fairness barely changes either way, because the slowdown hits most reps by a similar share; what changes is whether quotas are reachable.

### Knock-on effects this model does not yet capture

- **The ratchet:** quotas that copy last year raise the bar after a good year, which teaches reps to hold deals back. Potential-based quotas weaken that habit, an argument for the change that this one-year model cannot show
- **Who stays:** a fairer plan pays strong reps and squeezes weaker ones, so over two or three years it changes the team. That is where the redraw would earn back its first-year cost
- **Year two:** history-based quotas inherit this year's luck, while the potential estimate improves as the team learns its territories. A multi-year run would show whether the fairness gap grows or shrinks
- **Disputes:** the potential estimate is off by about 30% for a typical area, so reps will challenge it. The planning cycle needs a short appeals step with a fixed deadline
- **A middle path:** keeping the strongest reps' largest accounts in place would cut the first-year cost, at some cost to fairness. It is worth testing before a real redraw

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/04_potential_per_rep_by_region_dark.png">
  <img alt="Quebec and Greater Toronto each carry about one rep's worth of extra potential" src="charts/04_potential_per_rep_by_region.png">
</picture>

### Queries (DuckDB, in `sql/`)

| File | What it answers | Output |
|---|---|---|
| `01_territories_today.sql` | Accounts, potential, hours and bookings for each rep today | `results/territories_today.csv` |
| `02_balance_by_region.sql` | Gap between reps in each region, before and after, and accounts moved | `results/balance_by_region.csv` |
| `03_headcount_by_region.sql` | Potential per rep, and reps needed for the company average | `results/headcount_by_region.csv` |
| `04_count_versus_potential.sql` | How account-count territories spread potential and bookings | `results/count_versus_potential.csv` |

### Running a planning cycle

[docs/planning_cycle.md](docs/planning_cycle.md) sets out an eight-week cycle using this method: data, territories, quotas, then explaining them to reps and handling exceptions.

### What would change the answer

- Real maps: areas here are neighbours only by number, so a real build would use postal-area adjacency
- A better potential estimate would favour quotas set on potential alone, which tie results most closely to skill
- Moving fewer accounts leaves more imbalance; the limit is a business choice, set here at 30% per region
- Rep skill is held fixed for the year, and the simulation covers one year only
- A real handover slowdown could be measured from past rep changes in the CRM, which would replace the 0% to 30% range with one number

### How to run it

```bash
pip install -r requirements.txt
python src/run_analysis.py         # data, redrawn territories, queries, quotas and first-year cost
python src/make_charts.py          # charts/
CHART_THEME=dark python src/make_charts.py   # dark-mode charts
python -m pytest tests
```

### Tools

Python (pandas, numpy, PuLP with CBC, matplotlib), SQL (DuckDB), pytest.

</details>

MIT licence. Made by [Ekene Okafor](https://linkedin.com/in/cnokafor).
