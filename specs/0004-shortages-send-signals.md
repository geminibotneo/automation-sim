# 0004: Labor shortages send signals

**Status:** done (approved 2026-12-06 with the proposed answers: leave unpaid "employed" workers and R&D priority as known issues, keep the wage speed)
**Date:** 2026-12-06

## Why
A check of the default game (basic income 0) found that in the 2040s the poorer regions swing between normal life and collapse. Africa, South Asia, Latin America and the Middle East see wellbeing go from 0.9 to 0.15 and back within one or two years, and world wellbeing ends at 0.35 in 2050.

The cause is a **shortage that hides itself**:

1. Every production line needs some knowledge work. By the 2040s agents do nearly all of it, and they are one global pool that goes first to the regions paying the most.
2. When the pool runs short, the lowest-paying region gets few or no agents. Its lines can't get their knowledge work done, so output falls to what the available work allows. In Africa in 2043, mines, farms and service hubs ran at 5–10% of capacity, with idle manual workers and margins well above normal.
3. Three decisions then measure how much work is needed **from the output that is left**, not from the output that was planned. After the cut, the need looks fully covered, so:
    - **wages** don't rise (the knowledge wage in Africa stayed at 0.13 of 2026);
    - **owners don't add agents**; the "room" for more agents looks like zero, and idle-agent shutdown even scraps some;
    - **owners don't add robots** for the same reason.
4. Output stays down until something else changes; then it recovers and collapses again.

Hiring already avoids this: open jobs are counted at the output that goods allow, ignoring the labor shortage itself ([decision 13](../design/decisions.md)). This spec applies the same rule to wages and to machine building.

The `agent_work_share` indicator also hides the shortage. It showed 100% in Africa while two thirds of its knowledge work went undone, because it is measured against the reduced output.

## What changes

### Model
1. **Wages respond to planned labor demand.** In the wage rule (see [Labor](../world/labor.md#wages)), `D` is the labor needed for the output that goods allow (`lab_plan`, the same figure that sets open jobs) instead of the labor used for the output actually produced. Supply is unchanged.
2. **Owners add agents and robots for planned work.** The room for more agents, the best value an agent could earn, and the robot investment signal are all taken from planned demand (`lab_plan`) instead of actual demand.
3. Nothing else changes. Production is still limited by the labor actually available that week, and layoffs still follow the work actually done.

In code, these are four places in `sim/world.py`'s `step`: `exk`/`exm` in the wage update, and `self.agent_room`, `self.agent_best_v`, `self.rob_marg`.

### Indicators
- `labor_fill.knowledge`, `labor_fill.manual`: the share of the **planned** knowledge and manual work that got done this week. Below 1, a labor shortage is limiting output. World value: weighted by planned work.
- `agent_work_share` and `robot_work_share` stay as they are, but their descriptions say they're measured against the work actually done.

### Data and parameters
None.

### API and dashboard
- The new indicators appear in `/api/metrics`.
- Overview → work split: a "work not done" warning line when `labor_fill` for the region is below 0.95.

### Wiki
- [Labor](../world/labor.md): wages and machine building use planned demand; the warning about shortages.
- [Owners](../world/owners.md): agent and robot growth use planned work.
- [Known issues](../design/known-issues.md): the swings in poor regions move to Fixed. [Decision log](../design/decisions.md): an entry. [Baseline](../design/baseline.md): new table.

## Done when
These targets are based on a test of the change in a scratch copy, which gave the numbers in brackets.

- **2026 starts as before:** prices, wages, output and unemployment at week 0 within 2% of the current start (real output 1,546 vs 1,547).
- **No hidden shortage:** in the baseline, no region's `labor_fill` stays below 0.5 for more than 26 weeks in a row. This is a new test.
- **Poor regions stop collapsing:** after 2040, no region's wellbeing changes by more than 0.25 within one year (now 0.49–0.65 in four regions; [0.06–0.17]).
- **Baseline:** money conserved. The new table goes on the [baseline page](../design/baseline.md). For reference, the scratch run gave: world wellbeing in 2050 0.80 (now 0.35), unemployment 12% (now 38%), real output 3,660 (now about 2,220), North America's unemployment still above 90%.
- All tests pass; the new indicators are described; the wiki builds.

## Open questions for review
1. **"Employed" but unpaid workers.** When output is cut, people are laid off at 4% a week. Until then they count as employed but are paid only for the work actually done, and get no unemployment benefit. In Africa in 2043, 75% counted as employed while only about 17% of their wages were paid. With this fix such cuts become rare. Proposed: leave it for now and record it as a known issue. The alternative is to treat the unpaid part as short-time work that receives the benefit (a separate spec).
2. **R&D comes before production.** Owners' R&D budgets buy knowledge work first, and production lines get what is left. Because the budget is in credits, R&D buys more hours as wages fall, and takes more of a scarce region's knowledge work. Proposed: leave it and watch `labor_fill.knowledge`. The alternative is to cut R&D work by the same shortage as production.
3. **Wage pressure from the shortage:** wages still change at most 0.6% a week (`eta` 0.02 × `clip` 0.3). Proposed: keep it.

## Outcome
Built as specified. 24 tests pass (2 new); money is conserved to about 1e−11 of a week's flows. Saves load unchanged: the change is in how the game decides, not in what it stores.

**Targets:**

| | result |
|---|---|
| 2026 starts as before | ✅ GDP 1,540 (was 1,541), real GDP 1,546 (was 1,547), unemployment 7.7% (was 7.6%), prices 0.99 |
| No region below half its planned work for more than 26 weeks | ✅ the lowest week anywhere after 2030 is Africa's manual work at 0.41, and it doesn't last |
| After 2040, no region's wellbeing changes by more than 0.25 within a year | ✅ |
| Basic income tests from specs 0002 and 0003 | ✅ still pass |

**The baseline changed a lot** ([table](../design/baseline.md)):

| 2050 | before | after |
|---|---|---|
| World wellbeing | 0.35 | 0.80 |
| World unemployment | 38% | 12% |
| Real GDP (2026 prices) | about 2,220 | 3,658 |
| Real household consumption | 787 | 996 |
| Owners' share of income | 90% | 84% |

- The poorer regions no longer collapse: in 2050 South Asia, Latin America and Africa have wellbeing 0.90–0.92.
- North America still automates furthest: unemployment peaks at about 95% in 2046–2048, then falls to 69% by 2050 as output grows and minimum-wage humans are hired alongside robots.
- New things seen: energy prices nearly double around 2033 (agents) and 2046 (robots) because power plants are slow to build. Recorded as a [known issue](../design/known-issues.md), with open questions 1 and 2.
