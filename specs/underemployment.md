# Underemployment, quitting and staffing

**Status:** live
**Date:** 2026-12-11

## Why
Employment is a headcount, and wages are paid for the work actually done, shared by everyone employed in a pop. When machines took work faster than firms let people go (4% of the surplus a week), people stayed "employed" for months on a fraction of a wage. Since benefits went only to the jobless, the employed often earned less than the jobless: in the baseline with owner investment, in 28 region-years between 2030 and 2050, Europe in 2042 at 18 a week against 53. Firms also hired toward planned work that never came: in March 2042 Europe planned for 149 million manual jobs while 7 million were worked.

The default world is laissez-faire, so employment is **at will on both sides**:
- **Firms** staff for the work humans have recently been doing and let anyone beyond it go at once.
- **Workers** quit when the benefit pays more than their job: a few at a small difference, more at a large one.
- **The benefit pays for unworked time**, whether someone has no job or too few hours, so short work is never worse than no work while a full week's wage beats the benefit.

## How it works

### Model
At the end of each week, per region and worker pop (after the wage update, before retraining). "Jobs" and "people" are in people of the pop; `pw` = work units one employed person does in a full week.

1. **Underemployment benefit.** The `unemployment_benefit` lever is a rate for unworked time: `rate × 2026 average wage × consumer prices` per worker per week, paid for
    - every jobless worker, and
    - the **idle time** of the employed: `(work the employed could do − work they did) / pw` full-time equivalents.

   Employed households receive their wages after tax plus the benefit for their idle time; jobless households the full benefit. The government pays both as `unemployment_benefits` (cut like other spending when it can't finance it).

2. **Staffing level.** Firms keep a 4-week average of the work humans actually did (`staffing_smoothing` 0.25 a week). The **jobs kept** are the larger of that average and this week's work. Employed people beyond the jobs kept are **laid off the same week** (`layoff_rate` 1). A one-week dip becomes idle time paid by the benefit; a lasting fall becomes layoffs within weeks.

3. **Open jobs.** Where every employed person of a pop was fully busy and the work the output goods allow needs more people (a labor shortage, [decision 13](../design/decisions.md)), the open jobs are the planned work minus the employed. Elsewhere the open jobs are the jobs kept minus the employed (normally none).

4. **The benefit's lead.** `lead = max(benefit per worker / full-week wage after income tax − 1, 0)`, per pop and region, using the benefit actually paid (after any cut) and this week's wage.

5. **Quitting.** Each week a share `min(quit_sensitivity × lead, 1)` of the employed who are left quit and become jobless (`quit_sensitivity` 1: a 2.5% lead makes 2.5% quit a week, a 100% lead makes everyone quit).

6. **Hiring.** `rehire_rate × (1 − min(quit_sensitivity × lead, 1)) × min(open jobs, jobless)` a week (`rehire_rate` 0.2). The lead slows hiring the same way it speeds quitting: nobody takes a job paying half the benefit. Owners who want workers raise wages through the labor-shortage signal.

7. **Retraining** into a pop is slowed by that pop's lead the same way (people don't retrain into jobs that pay less than the benefit).

With the default levers no pop's full-week wage is below the benefit in 2026 (the lowest, manual work, pays more than twice the benefit), so quitting starts only when wages fall. The minimum wage after the 15% income tax on manual work (0.255) is above the default benefit (0.25); after the 22% tax on knowledge work and research it is below, so knowledge workers on the minimum wage quit slowly.

### Data / parameters
`data/params.yaml` under `labor`: `layoff_rate` (1), `rehire_rate` (0.2), `staffing_smoothing` (0.25), `quit_sensitivity` (1).

### Indicators / API / dashboard
- `underemployment.<pop>`: share of the employed's working time that was idle; world value weighted by employed.
- `quits.<pop>`: people whose household quit its job this week (millions, including dependents).
- `income_per_person.employed` includes the benefit for idle time.

### Saves
The 4-week average of human work is saved. Older saves start it from the first week played.

## Invariants
- **Working never pays less than the benefit when a full week's wage after tax is at least the benefit:** employed income per worker ≥ benefit per jobless worker (`tests/test_underemployment.py`).
- **Benefit bill:** `unemployment_benefits` requested = rate × reference wage × (jobless workers + idle full-time equivalents).
- **No layoffs of people who worked this week**, and nobody quits when the lead is zero.
- **Money is conserved** (`money_check`).

## Open questions
- **Firms hoarding labor, and layoffs that depend on cost.** Firms pay nothing for idle time; the benefit does. So idle staff cost a firm nothing, and laying them off changes nothing for the worker's income (the benefit is the same). If contracts guaranteed hours (firms pay for idle time), layoffs could follow how much the idle time costs: slow for a firm earning a bit less, all at once for one near bankruptcy. Candidate policy lever: employment protection.
- **Wage-setting.** Owners raise wages only through the labor-shortage signal; with quitting, a pop whose wage is below the benefit loses workers until the shortage lifts the wage.
