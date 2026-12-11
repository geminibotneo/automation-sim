# Gig labor market and gradual switching

**Status:** live
**Date:** 2026-12-11

## Why
The default world is laissez-faire: no employment contracts, work is bought by the hour like any other good. Firms pay only for hours worked, so keeping someone on costs them nothing, and "firing" has no economic meaning. Until now the model still fired people (at once) and rehired them slowly (20% of open jobs a week), while robots switched on and off all at once. After the owner-investment and stockpiling merge this produced swings: in Africa a free fleet of unsold robot bodies switched on in 2043 (16 million robots, the people they replaced laid off), all off again in 2045 (storage 113% full), and people came back far slower than the robots left, leaving labor shortages and a research dip.

This spec replaces fixed rates with **one rule for everyone, human or machine: the bigger the gain, the faster the move.** Each week, the share that moves is the relative gain times one sensitivity, between 0% and `max_share` (25%: at full speed about 68% of a pool moves in 4 weeks, 90% in 8):
- people quit when the benefit beats the wage, and rejoin when the wage beats the benefit;
- people retrain when another kind of work pays more than their current mix of work and benefit;
- robots and agents switch on when they earn more than their running cost, and off when they earn less.

Robots also **live somewhere**: every robot takes commercial storage, working or idle, like people need housing. Its rent is part of what a robot costs.

**As built: the weekly cap.** At first a 100% gain moved a whole pool in one week. Every weekly move (quitting, rejoining, retraining, machines entering, leaving and moving) is now `min(s × gain, max_share)` with `switching.max_share` 0.25, so a full move takes about a month. The unwilling share (step 2) is not a move and stays uncapped.

Employment contracts (firms pay for idle hours, firing becomes a real decision) are left for politics: a policy lever later.

Changes the live specs [underemployment](underemployment.md) (steps 2, 3, 5, 6, 7), [worker-pops](worker-pops.md) (steps 3, 4, 6, 7), [stockpiling](stockpiling.md) (step 6, warehouse sizing) and [owner-investment](owner-investment.md) (robot return); they now describe the rules in detail. This spec keeps the reasons, the one rule and what changed while building.

## How it works

### Model
Per region and worker pop. `pw` = work units one person does in a full week; `s` = `switching.sensitivity` (1).

1. **Rosters.** Every worker pop has a **roster**: the people who take hours when there is work. Nobody is fired. The hours the lines need (after machines, step 8) are shared equally over the roster; the rest is **idle time**, paid by the underemployment benefit as today. People leave a roster only by quitting (step 3) or retraining (step 5). New workers from population growth join the roster.

2. **Willingness.** `lead_b = max(benefit per worker / full-week wage after income tax − 1, 0)` (as today). The **unwilling share** is `min(s × lead_b, 1)`.

3. **Quitting.** Each week the unwilling share of the roster quits and moves **off the roster** (they receive the full benefit), as today.

4. **Rejoining.** `lead_w = max(full-week wage after income tax / benefit per worker − 1, 0)`. Each week a share `min(s × lead_w, 1)` of the people off the roster rejoins it (all of them when there is no benefit). This replaces hiring at `rehire_rate`.

5. **Retraining by income gap.** Income per person of a pop = worked share × full-week wage after tax + idle share × benefit (off the roster: the benefit). People looking for other work are the roster's idle time in full-time people plus everyone off the roster. Each week, from pop `a` to pop `b`:

   `movers = looking[a] × min(s × gap, 1) × retrain_in[b] × subsidy boost`, with `gap = max(income[b] / income[a] − 1, 0)`

   split over destinations in proportion. Movers join `b`'s roster, with their savings and age mix. A destination that is itself idle offers little income, so the gap closes as people arrive. There is no longer a limit to open jobs. `retrain_in` keeps its meaning: at a 100% gap a pop's speed equals today's (manual about 1 year on average, office about 6, research about 38).

   **As built: moving up needs more than the 2026 premium.** With the raw gap, population growth left a few manual workers idle, and they retrained at once into research and office work paying 2–4× more; from a pool of hundreds of millions, even research's slow rate doubled South Asia's research roster in six months and cut research wages by a quarter in the first year. In reality the premium largely pays for training (years, fees, places). Until a household-wealth spec prices education, the gap is measured against the 2026 premium: `gap = max(income[b] / income[a] / max(premium[b] / premium[a], 1) − 1, 0)`, premium = each pop's 2026 full-week wage after tax. Moving down a pay ladder still needs only a real gain.

6. **Wages.** Work is priced like any good: `wage × (1 + eta × (planned work − supply) / supply)`. Supply is the work machines do plus the **willing** roster hours: `roster hours × (1 − unwilling share)`. All idle hours on offer push the wage down; the benefit acts as a soft floor because hours below it are withdrawn. There is no allowance for 2026 unemployment (`wages.unemployed_pressure` goes). The minimum wage stays a hard floor.

7. **The 2026 start.** The 2026 unemployed start off the roster and rejoin by step 4. Some wage drift in regions with high 2026 unemployment is expected and is checked in the baseline run; if it is too large, see Open questions.

   **As built: people between jobs.** The drift was large: with everyone rejoining, Africa's office wages fell 23% in the first year. So the settle-in keeps each roster at the people the work needs, and the people off the rosters at the 2026 start are **between jobs** (frictional unemployment): each pop keeps that share of its people off the roster, and they neither offer hours, rejoin nor retrain. 2026 starts without idle time; only later changes (population growth, automation) create it.

8. **Machines switch gradually.** Robots and agents in service change each week by the same rule:
    - margin `m = earnings after automation tax / running cost − 1`, at the best work available to them;
    - while `m > 0`, a share `min(s × m, 1)` of the idle machines enters service; while `m < 0`, a share `min(s × −m, 1)` of the machines in service leaves it; machines left without any work leave service at once (they earn nothing: `m = −1`);
    - machines in service work up to the profitable work there is (the `phi × work` limit); their work goes first, and humans share the rest (step 1);
    - **agents** choose region and kind of work as now (best earnings after tax); an agent moves to a better placement at a weekly share `min(s × (better / current − 1), 1)`, `better` being the best placement that still has room; movers that find none go back. This replaces `tech.deploy_ramp` and `labor.agent_move_per_week`. Agent fleet growth and trimming (`growth_max`, `idle_trim_max`) stay.

   - **Placed once a week.** Agents and robots choose their placement once, at the start of the week, against last week's planned work (`D_want`, saved); every labor pass of the week uses that placement. Output is cut only to what the placed machines and **all** available humans can do (machines do at most φ of it). Before, each pass placed agents again at its own output: the cut kept the pass where agents had spread elsewhere, and the final pass at the cut output placed more agents who took every position, leaving humans idle in a "shortage" (South Asia's office output fell to 6–9% of plan).

9. **Robots live in storage.** Every robot, in service or idle, uses commercial storage: `robots.storage_per_robot` (1,000 units, about a hundredth of a 2026 body's cost; a humanoid is about half a cubic metre), fixed however cheap bodies get. At first a robot took its body units (its cost): one humanoid took as much space as a truckload of bulk goods, and storage, not capability, limited automation.
    - Robots bought and unsold bodies joining the fleet are limited to the free room, like goods deposits.
    - Robots without room (storage shrank, or the fleet outgrew it) stay in the fleet but wear at `robots.unhoused_wear` (0.02 a week) instead of the normal rate, until the fleet fits.
    - The warehouse target counts the whole fleet. 2026 warehouses are sized so storage, including the fleet, starts `init_fill` full.
    - **Rent in the robot return.** Owners' return on a new robot deducts the weekly cost of its space: the warehouse cost per unit of space × (depreciation + the owners' required return), so robots are bought where they pay for their housing too.

10. **Unemployment rate** = (idle roster time in full-time people + people off the roster) ÷ labor force, so a slump still shows as unemployment. Households: "employed" = on a roster, "jobless" = off it.

### Data / parameters
- `data/params.yaml`: new `switching.sensitivity` (1), replacing `labor.quit_sensitivity`. Removed: `labor.layoff_rate`, `labor.rehire_rate`, `labor.staffing_smoothing`, `labor.agent_move_per_week`, `wages.unemployed_pressure`.
- `data/tech.yaml`: removed `deploy_ramp`; new `robots.unhoused_wear` (0.02).
- `data/pops.yaml`: `retrain_in` unchanged in meaning (speed at a 100% income gap).

### Indicators / API / dashboard
- New: `rejoins.<pop>` (people a week, including dependents), `retrains.<pop>` (into the pop), `robots_unhoused` (robots without storage).
- `unemployment_rate` as in step 10; `underemployment.<pop>` and `quits.<pop>` stay.
- Storage views count the whole robot fleet; the robot page shows in service, idle and unhoused.

### Saves
Robots and agents in service are saved. Older saves start them from the machines at work in the save; the saved 4-week staffing average is ignored.

### As-built results (2026–2050 baseline, against the code before this spec)
- 2026 wages stay within 2–6% in the first year.
- World unemployment in 2050 is 35% (was 89%) and life expectancy 57 years (was 39). Africa is worse: hardship deaths reach 56% of its 2026 population (was 35%).
- Commercial storage now stays at most 2% over full (Africa reached 237% before), and robots without room peak at 0.04 million.
- Still failing, to revisit after the household-wealth spec: the 26-week labor-shortage check, the research-share floor and the report's automatic checks, plus three policy comparisons (the robot tax no longer shrinks the robot fleet, the agent tax steers agents less than 3%, the phased tax with UBI doesn't gain 2.5 years of life) and agent stickiness (a 26% one-week dip in East Asia's office-work fill in 2050).

## Invariants
- **One rule:** every weekly move (quit, rejoin, retrain, machines on, off, between placements) is `min(sensitivity × relative gain, 1)` of the pool, and zero when the gain is zero.
- **Nobody is laid off**; the roster shrinks only by quitting, retraining and deaths.
- **Working never pays less than the benefit** when a full week's wage after tax is at least the benefit (as in underemployment).
- **Robot fleet = in service + idle**, and the fleet's storage use is counted every week; robots over room wear at `unhoused_wear`.
- **Money and people are conserved** (`money_check`, population totals).
- The four checks that failed after the stockpiling merge pass without loosening: storage at or below about full, no hidden labor shortage below 50% fill for more than 26 weeks, research share above its 2026 floor, and the report's automatic checks.

## Open questions
- **Storage priority.** When robots and goods compete for room, robots keep their place and goods deposits wait; review after the baseline run.
- **2026 wage drift.** Resolved with people between jobs (step 7, as built).
- **Training cost.** The premium rule (step 5, as built) is a stand-in: a household-wealth spec (savings as investment, pensions, housing and children's education) should price training, with world-priced costs repaid from the new income.
- **Later:** a real training pipeline (people in training don't work, graduate after the training time; education), employment contracts and employment protection as policy levers, sellers setting their own prices.
