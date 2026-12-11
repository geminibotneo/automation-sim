# Underemployment, quitting and rejoining

**Status:** live
**Date:** 2026-12-11

## Why
Employment is a headcount, and wages are paid for the work actually done, shared by everyone employed in a pop. When machines took work faster than firms let people go (4% of the surplus a week), people stayed "employed" for months on a fraction of a wage. Since benefits went only to the jobless, the employed often earned less than the jobless: in the baseline with owner investment, in 28 region-years between 2030 and 2050, Europe in 2042 at 18 a week against 53. Firms also hired toward planned work that never came: in March 2042 Europe planned for 149 million manual jobs while 7 million were worked.

The default world is laissez-faire: work is bought by the hour, like any good ([spec gig-labor-market](gig-labor-market.md)):
- **Nobody is fired.** Each pop has a **roster** of people who take hours when there is work, and the hours there are are shared over it. Firms pay only for hours worked, so firing would change nothing.
- **Workers** quit the roster when the benefit pays more than a full week's work, and rejoin when the work pays more: a few at a small difference, more at a large one.
- **The benefit pays for unworked time**, whether someone is off the roster or gets too few hours, so short work is never worse than no work while a full week's wage beats the benefit.

## How it works

### Model
At the end of each week, per region and worker pop (after the wage update, with retraining). People are in people of the pop, including dependents; `pw` = work units one person on the roster does in a full week; `s` = `switching.sensitivity` (1).

1. **Underemployment benefit.** The `unemployment_benefit` lever is a rate for unworked time: `rate × 2026 average wage × consumer prices` per worker per week, paid for
    - every worker off the roster, and
    - the roster's **idle time**: `(work the roster could do − work it did) / pw` full-time equivalents.

   Households on the roster ("employed") receive their wages after tax plus the benefit for their idle time; households off it ("jobless") the full benefit. The government pays both as `unemployment_benefits` (cut like other spending when it can't finance it).

2. **Rosters.** The work the lines need after the machines' work is shared equally over the roster; the rest is idle time (step 1). Nobody is laid off: people leave a roster only by quitting (step 5) or retraining ([worker-pops](worker-pops.md) step 7), and new adults join it.

3. **Between jobs.** In the settle-in before 2026 the rosters hold exactly the people the work needs, so 2026 starts without idle time. The people off the rosters then are **between jobs** (frictional unemployment): each pop keeps that share of its people off the roster; they neither offer hours nor rejoin or retrain.

4. **The benefit's lead.** `lead = max(benefit per worker / full-week wage after income tax − 1, 0)`, per pop and region, using the benefit actually paid (after any cut) and this week's wage.

5. **Quitting.** The **unwilling share** `min(s × lead, 1)` of the roster quits it each week and moves off it (`s` 1: a 2.5% lead makes 2.5% quit a week, a 100% lead makes everyone quit). The unwilling share also withholds its hours from wage setting ([worker-pops](worker-pops.md) step 6).

6. **Rejoining.** `wage lead = max(full-week wage after income tax / benefit per worker − 1, 0)`. Each week `min(s × wage lead, 1)` of the people off the roster who aren't between jobs rejoin it (all of them when there is no benefit).

7. **Retraining** follows the income a roster pays, idle time and benefit included ([worker-pops](worker-pops.md) step 7), so people don't retrain into a pop whose work pays less than what they get now.

With the default levers no pop's full-week wage is below the benefit in 2026 (the lowest, manual work, pays more than twice the benefit), so quitting starts only when wages fall. The minimum wage after the 15% income tax on manual work (0.255) is above the default benefit (0.25); after the 22% tax on knowledge work and research it is below, so knowledge workers on the minimum wage quit slowly.

### Data / parameters
`data/params.yaml`: `switching.sensitivity` (1), shared by every weekly move ([spec gig-labor-market](gig-labor-market.md)).

### Indicators / API / dashboard
- `underemployment.<pop>`: share of the roster's working time that was idle; world value weighted by the rosters.
- `quits.<pop>`, `rejoins.<pop>`: people whose household quit or rejoined the roster this week (millions, including dependents).
- `unemployment_rate`: (idle roster time in full-time people + people off the rosters) ÷ labor force, so a slump shows as unemployment.
- `income_per_person.employed` (on a roster) includes the benefit for idle time.

### Saves
Each pop's share between jobs is saved. Older saves take it from the 2026 unemployment rate; their 4-week staffing average is ignored.

## Invariants
- **Working never pays less than the benefit when a full week's wage after tax is at least the benefit:** employed income per worker ≥ benefit per jobless worker (`tests/test_underemployment.py`).
- **Benefit bill:** `unemployment_benefits` requested = rate × reference wage × (jobless workers + idle full-time equivalents).
- **Nobody is laid off:** rosters shrink only by quits, retraining and deaths; nobody quits when the lead is zero and nobody rejoins when the wage lead is zero.
- **Money is conserved** (`money_check`).

## Open questions
- **Firms hoarding labor, and layoffs that depend on cost.** Firms pay nothing for idle time; the benefit does. So idle staff cost a firm nothing, and laying them off changes nothing for the worker's income (the benefit is the same). If contracts guaranteed hours (firms pay for idle time), layoffs could follow how much the idle time costs: slow for a firm earning a bit less, all at once for one near bankruptcy. Candidate policy lever: employment protection.
- **Wage-setting.** Every willing idle hour pushes the wage down and labor demand doesn't respond to wages, so where idle time lasts, wages fall until the benefit's lead withdraws enough hours.
