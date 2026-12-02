# Running a territory and quota planning cycle

How Tallgrass Software, a made-up company, could run its yearly sales planning with the method in this repo. It takes about eight weeks before the new year starts.

## Weeks 1 to 2: get the data right

- **Account list:** every account, its postal area, size, industry and whether it is already a customer. Remove duplicates and closed businesses first, because every later step trusts this list
- **Potential:** what each account could still spend in a year. Agree the method with Finance before using it, because it sets territories and half of each quota
- **Workload:** the selling hours each account needs. Customers need more time than prospects, and big accounts more than small ones
- **History:** last year's bookings by account, so they can be recast to new territories

## Weeks 3 to 4: draw territories

- Run `src/rebalance.py` with this year's limits: how far a rep's potential may sit from the regional average, the band on selling hours, and how many accounts may move
- Check every move against relationships the model can't see: open deals, a customer's long-standing contact, a rep's language
- Look at potential per rep by region. Where a region sits well above the company average, the next hire goes there

## Weeks 5 to 6: set quotas

- Recast last year's bookings to the new territories, account by account. Last year's totals by rep describe territories that no longer exist
- Set quotas half on recast history and half on potential, then check they add up to the company target
- Check the target itself. If the territories will likely deliver less, say so now. Then decide whether to change the target or accept that fewer reps will hit quota
- Simulate the year (`src/quotas.py`) and look at the share of reps likely to hit quota and how widely results spread

## Weeks 7 to 8: explain and launch

- Give every rep a one-page summary: their areas, accounts that moved in or out, potential, workload, and how their quota was set
- Run a two-week window for questions and a short list of agreed exceptions, decided by one person
- Record every exception and its reason, so next year's model can learn from it

## During the year

- Review attainment by territory each quarter. If one territory is far ahead or behind for reasons outside the rep's control, adjust mid-year rather than at year end
- Keep a log of large account changes (acquisitions, closures) that shift potential between territories
