# 0002: Machines bottleneck, real output, first-load polish

**Status:** done, with one finding for review (approved 2026-12-06 with the recommended answers: the shortage term, and `producer_fill` for every good)
**Date:** 2026-12-06

## Why
A review by the AI agent (Gemini), checked with experiments on 2026-12-06, found three things.

1. **Basic income overheats the economy** ([known issue](../design/known-issues.md)), and the cause is now clear. Basic income raises consumer demand. Factories respond by moving their mix toward consumer goods and away from the **`machines` good**. Yet 11 of the 14 production lines need machines as an input. With basic income at 0.3 (North America):

    | Week | 4 | 13 | 26 | 52 |
    |---|---|---|---|---|
    | Factory mix going to machines | 34% | 31% | 25% | 38% |
    | Producers' machine needs met | 100% | 92% | 76% | 100% |
    | Output against plan (world) | 100% | 96% | 86% | — |
    | Unemployment (world; baseline 7.5%) | 7.5% | 8.3% | 13.7% | 18% |

    Output falls everywhere, so jobs are lost. Wage competition then pushes wages down, and wellbeing ends up *below* the baseline after about 2 years. The price of machines rises only 12% by week 26, which is too slow a signal for the factory mix to correct before the damage is done.

2. **Machine upkeep competes with households.** Agents' and robots' compute and energy are served after producers, together with household shopping. Households buy compute too, so basic income cut the compute available to agents and robots to 68%. This isn't what causes the overheating (fixing it alone changed nothing measurable), but it is wrong on its face: households shouldn't outbid running data centres.

3. **Nominal GDP hides what is happening.** Prices fall to about 0.27 of their 2026 level by 2050, so nominal GDP falls from 1,537 to 668. In real terms output grows about 1.55×, while households' real consumption stays about flat (0.86–1.10×): the growth goes into buildings, robots and R&D. Showing both makes the game's story visible: more gets made, but people don't get more of it.

Plus three small dashboard issues: the Middle East's ring overlaps Africa on the map, the headline numbers show "–" until the first week runs, and there is no favicon.

## What changes

### Model
1. **Factories notice when other industries are short of an input they make.** In the factory mix decision, the score of each output gets a shortage term:

    ```
    score = (margin − normal margin) / mix_sigma  +  shortage_weight · (1 − producers' fill for that good)
    ```

    When producers get only 76% of the machines they need, the factory mix moves back toward machines at once, instead of waiting for the price to catch up. This applies to every factory output, but in practice to machines and robot bodies, the goods other producers use.
2. **Machine upkeep gets producer priority:** agents' and robots' compute, energy and machines are served together with production inputs, before households. Money flows are unchanged: upkeep stays a cost to owners, not a production input.
3. **Not changed: wages don't react to goods shortages.** Gemini suggested letting tight goods markets push wages up. In the experiment, wages fell because of layoffs caused by the machines shortage; once that shortage is fixed this should not be needed. Revisit if overheating remains.

### Data and parameters
- `data/params.yaml`: `production.shortage_weight` (start at 5; tuned so that producers' machine fill stays above 95% with basic income at 0.3).

### Indicators
- `real_gdp`: final goods delivered (household, public, investment, R&D), valued at 2026 prices. Since one unit of every good is worth 1 credit in 2026, this is the delivered quantity. Bn credits / week at 2026 prices; world = sum.
- `real_consumption`: households' share of it.
- `producer_fill.machines`: share of producers' machine needs that was met (to watch this bottleneck). Possibly as a family `producer_fill.*` for all goods.
- All three get entries in `data/metrics.yaml`.

### API
- Nothing new: the indicators appear in `/api/metrics` and `/api/history`.

### Dashboard
- **Charts:** the GDP chart shows nominal GDP, real GDP and real consumption.
- **Overview:** a "Real GDP" tile next to GDP.
- **Map:** move the Middle East label and ring so they don't overlap Africa.
- **First load:** the headline numbers and the overview show the starting (2026) values before the first week runs, instead of "–". The calibrated start is recorded as week 0.
- **Favicon:** a small SVG icon.

### Wiki
- [Known issues](../design/known-issues.md): reword "factories switch away from machines" to name the `machines` good explicitly (the ambiguity misled the review), and remove the issue if it is fixed.
- [Owners' decisions](../world/owners.md): the shortage term in the factory mix.
- [Goods and markets](../world/goods.md): machine upkeep is served with producers.
- [Indicators and events](../indicators.md): real GDP and real consumption; the [baseline](../design/baseline.md) table gets a real GDP row.
- [Decision log](../design/decisions.md): entries for the shortage term and upkeep priority.

## Done when
- **Basic income at 0.3, world, compared with the baseline over 104 weeks:**
    - producers' machine fill stays at 95% or more;
    - output never falls below 95% of plan;
    - unemployment is at most 2 points above the baseline;
    - manual workers' wellbeing is higher than the baseline at 104 weeks, not only at 52. The existing test is extended to 104 weeks, and the "known issue" comment goes.
- **The baseline doesn't change much:** unemployment and agents/robots counts in 2035 and 2050 within about 10% of the current [baseline](../design/baseline.md) table (the table is then updated with the new numbers).
- `real_gdp` at week 0 equals nominal GDP (prices are 1), and the baseline shows real GDP rising while nominal GDP falls.
- On a fresh start, the dashboard shows numbers before pressing play; the map has no overlapping rings; the browser tab shows the icon.
- All tests pass, including the docs tests (new indicators described, wiki builds).

## Open questions for review
1. **The bottleneck fix:** the shortage term above (recommended: small, local, keeps the data as it is), or give machines and robot bodies their own building so consumer demand can't take their capacity at all (a bigger change: new building, recalibration, and a different look in the Industry tab)?
2. **`producer_fill`:** only for machines, or for every good (14 more indicators, but it shows any future bottleneck)?

## Outcome
Built as specified, with `shortage_weight` = 60 and `producer_fill.*` for all 14 goods. 21 tests pass; money is conserved to about 2e−15.

**What the fixes did** (basic income 0.3 against the baseline, 104 weeks, world):

| | before | after |
|---|---|---|
| Producers' machine fill, lowest | 72% | **96%** ✅ |
| Compute for agents and robots, lowest | 68% | 100% ✅ |
| Manual workers' wellbeing vs baseline at week 104 | +0.000 | **+0.038** ✅ |
| Output against plan, lowest | 82% | 85% ❌ (target 95%) |
| Unemployment above baseline, most | +13.7 pt | +7.7 pt ❌ (target 2 pt) |

**Why two targets weren't met: the spec found only part of the cause.** A basic income of 0.3 costs about all of government revenue (transfers 329 vs revenue 328 bn a week). Public spending is a share of the revenue left *after* transfers, so the government's purchases of services and health care fell from 316 to 1. Those are the sectors with the most jobs: health care output fell 35%, services 16%. Households spent the basic income on factory goods instead (clothing +22%), which need fewer workers, and in the second year chips and raw materials ran short. Even `public_spending` = 2 couldn't help (57 instead of 316). The economy doesn't overheat; basic income replaces public services. Whether that is the budget rule we want is a gameplay decision, now [open question 6](../design/open-questions.md); recorded as a [known issue](../design/known-issues.md).

**Baseline:** changed more than the 10% the spec expected in places, mostly because agents no longer go short of compute: agents in 2035 464 M (was 383 M), world unemployment in 2050 61% (was 65%), Africa 5% (was 36%) and South Asia 27% (was 19%) unemployment in 2050. Late-game machine shortages are gone (producers' machine fill never below 98%). The [baseline](../design/baseline.md) page has the new table, with real GDP: 1.64× by 2050, real household consumption 1.07×.

**Other:** `real_gdp` is within 0.5% of `gdp` at week 0 (prices aren't exactly 1 after the settle-in). The provisional week 0 is saved with the game; saves from before this spec load with defaults.
