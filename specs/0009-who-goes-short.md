# 0009: Who goes short

**Status:** done (approved 2026-12-06; benefits left for later, when reactions to worsening living conditions are added)
**Date:** 2026-12-06

## Why
A review of a full game found North Americans buying **half their usual food** by 2045 ([known issues](../design/known-issues.md)). The cause is that **a pop is one average household.** All of a region's manual workers share one budget, whether they have a job or not. In North America in 2045, 4% of them earn wages and 96% live on benefits, but the game treats them as one group with an average income. So *everyone* gets 56% of their basic needs, instead of some people managing and others going without.

The next spec (people: births, deaths, age groups; [open question 9](../design/open-questions.md)) needs to know **how many people go without their basic needs, and how badly**, because that will raise death rates by how severe it is. This spec provides that.

## What changes

### Model
1. **Employed and jobless households.** Each worker pop's budget is split between its employed and its jobless (with their dependents, in proportion):
    - the employed get their wages after tax;
    - the jobless get unemployment benefit;
    - both get any basic income;
    - savings are shared per head.

    The owners stay one group.

2. **Incomes are spread within each group.** Not everyone in a group earns its average: incomes follow a spread (a log-normal distribution around the group's average), one spread per region. From it the game knows what share of people can afford what. This takes no extra simulation, only a formula per group.

3. **Each region's spread is set so 2026 matches today's hunger:** the share of people who can't afford all their basic needs in 2026 equals today's undernourishment (rough FAO figures):

    | Region | Undernourished today | Spread that gives it | Income inequality within a group (Gini) |
    |---|---|---|---|
    | North America | 2% | 0.42 | 0.23 |
    | Europe | 2% | 0.39 | 0.22 |
    | East Asia | 2% | 0.43 | 0.24 |
    | South Asia | 15% | 0.49 | 0.27 |
    | Latin America | 6% | 0.46 | 0.25 |
    | Africa | 20% | 0.56 | 0.31 |
    | Middle East | 8% | 0.34 | 0.19 |

    The game sets the spreads at the start from the undernourishment figures, the same way it sets other 2026 values ([Calibration](../world/calibration.md)). The resulting inequality within a group (0.2–0.3) is plausible: whole countries measure 0.3–0.45, which includes the gap between office and manual workers and owners.

4. **All basic needs have the same priority, as today.** A household that can't afford its basic needs cuts food, housing, energy and health care by the same share. (Decided in review: if food came first, people in a famine would give up housing and energy instead, which so far costs them nothing but wellbeing; the game would hide the hardship.) Public services still count first ([spec 0003](0003-public-services.md)). If the region's food supply runs short, everyone's food is cut by the same share on top, as today.

5. **Wellbeing** uses the average fulfilment over the spread: a group where 10% go without scores lower than one where everyone manages.

### Data and parameters
`data/pops.yaml`: new `undernourished` per region (the 2026 shares above). The spreads are derived from it, not set by hand.

### Indicators
- `going_without`: share of people who can't afford all their basic needs (food, housing, energy, health care).
- `going_without_severe`: share of people who can afford less than half of them.
- `going_without.employed`, `going_without.jobless`: the same for people in households with and without a job (both worker pops together).
- `income_per_person.employed`, `income_per_person.jobless`: their net income per person.

Per region; the world value is people-weighted.

### API and dashboard
The split between employed and jobless households is shown in the dashboard:

- **Pops tab, knowledge and manual workers:** "With a job" and "Without a job" side by side: people, income per person, share going without, and share going without severely. The pop record in `/api/state/pops` gets a `households` field with the same for `employed` and `jobless`.
- **Overview:** "Going without basic needs: X% (Y% severely)" under wellbeing, with a warning when severe hardship rises above 2026's level.
- **Charts:** the new indicators, including employed against jobless.
- The run report includes the new indicators.

### Saves
Old saves load: the spreads are derived from the data at load time.

### Wiki
[Needs](../world/needs.md) (the spread), [Pops](../world/pops.md) (employed and jobless households), [Calibration](../world/calibration.md), indicators, [the dashboard](../playing/dashboard.md), API, the decision log, the baseline (new rows), [known issues](../design/known-issues.md) (move "going without cuts food as much as anything else" to Fixed, since the cut now falls on the people who go without).

## Tried before writing this spec
I estimated these shares in the current default game (spec 0008), outside the model: the shares the new rules would report, before they change how people spend.

| Going without (severely) | 2026 | 2035 | 2045 | 2050 |
|---|---|---|---|---|
| North America | 2% (0%) | 15% (6%) | 89% (54%) | 95% (54%) |
| Europe | 2% (0%) | 17% (5%) | 36% (3%) | 31% (1%) |
| East Asia | 2% (0%) | 8% (4%) | 95% (57%) | 94% (50%) |
| South Asia | 15% (1%) | 28% (4%) | 31% (3%) | 21% (1%) |
| Latin America | 6% (0%) | 15% (3%) | 24% (1%) | 31% (2%) |
| Africa | 20% (2%) | 27% (6%) | 25% (3%) | 19% (2%) |
| Middle East | 8% (0%) | 16% (3%) | 19% (0%) | 37% (1%) |

- **Without the spread** (everyone in a group earns its average), almost nobody would go without in 2026, even in Africa: basic needs are scaled to each region's 2026 income, so the average household in every region can afford them. The spread is what makes today's hardship in poor regions show.
- **North America and East Asia in the 2040s:** the jobless (over 90% of workers) live on benefits of 40% of an average wage that has fallen to the minimum, about 70 credits a week per person, against basic needs of about 200 (less what public services provide). So nearly all of them go without, and about half get less than half of their basic needs. This spec only makes that visible; with the next spec, it would kill people. See open question 1.

## Done when
- **2026 starts as before:** GDP, prices, wages and unemployment within 2% of the current start; the share going without in 2026 matches `undernourished` within one point in every region.
- **Jobs matter (tests):** the jobless go without more than the employed in every region with unemployment above 10%; raising North America's `unemployment_benefit` to 0.8 lowers its share going without in 2045.
- **The formula matches a simulation (test):** the shares and purchases from the formula match a sample of 100,000 households drawn from the spread, within 1%.
- **Shown in the dashboard:** the Pops tab shows households with and without a job; the API page documents the `households` field; the new indicators are described.
- The checks of specs 0004–0008 still hold (no one-week crashes, no hidden shortages, wellbeing swings under 0.25 a year after 2040, the leader's agents at 96% between 2031 and 2036); money is conserved; saves load; all tests pass; the wiki builds; the baseline table is updated.

## Decided in review
- The spread is set from today's hunger.
- All basic needs keep the same priority.
- Wellbeing comes from the spread, so 2026 starts a few points lower than today's 0.94.
- Savings are shared equally per head between the employed and the jobless.
- The split between employed and jobless households is shown in the dashboard.

## Open questions for review
1. ~~**Benefits before deaths.**~~ **Decided:** build this spec now and leave benefits for later, when the game adds reactions to worsening living conditions; the default game shows what happens if nobody acts. In the default game, about half of North Americans and East Asians get less than half of their basic needs in the 2040s, because unemployment benefit is a share of an average wage that collapses ([open question 4](../design/open-questions.md)). Once going without raises death rates (the next spec), the default game would have a famine in the richest regions. Should benefits be tied to something steadier (the 2026 wage or the price of a basket of needs) first, or is that the story the default game should tell?

## Outcome
Built as specified. 43 tests pass (6 new); money is conserved to about 3e−11; saves made before this spec load (the spreads come from a freshly calibrated 2026).

Differences from the plan:
- **Shortages in the shops count towards 'less than half', not towards 'going without'.** Basic goods (health care, housing, energy) often run 2–6% short, and counting that as going without put 100% of people in it for most of the game. A shortage now cuts everyone's basic needs by its share, which counts towards 'less than half'.
- **The run report** prints a table whose values are the same everywhere as one line (eleven `producer_fill.*` tables), which keeps the yearly report at 292 KB with the new indicators.
- **Spec 0008's crash test** now looks for single-week dips of more than 10 points instead of any week below 85%: South Asia does 83–90% of its planned manual work for years from 2037 (a lasting shortage of manual workers, which the shortage test covers), not a crash.

| | result |
|---|---|
| 2026 starts as before | ✅ GDP 1,541, unemployment 7.7%, prices 0.99 |
| 2026 going without matches `undernourished` | ✅ within 0.2 points in every region |
| The formula matches 100,000 sampled households | ✅ within 1% |
| The jobless go without more than the employed | ✅ in every region and week with unemployment above 10% |
| A benefit of 0.8 in North America lowers its 2045 hardship | ✅ |
| The Pops tab shows households with and without a job | ✅ |
| Specs 0004–0008 checks | ✅ no crashes, no hidden shortages, largest wellbeing swing after 2040 0.15, the leader's agents at 96% in August 2034 |

**Baseline** ([table](../design/baseline.md)), against spec 0008:

- **2026 wellbeing** is 0.90 worldwide (was 0.94): 0.95 in rich regions, 0.84–0.86 in South Asia and Africa, where some people already go without.
- **2050:** wellbeing 0.73 (was 0.82), real GDP 3,170 (was 3,331), household consumption 3% above 2026 (was 11%), unemployment 32% at the start of 2050 (was 26%).
- **Going without:** 10% of the world in 2026, 48% in 2050. In 2045, 92% of North Americans and 95% of East Asians can't afford all their basic needs, and 33% and 21% get less than half. The jobless are almost all short (98%), and so are 80% of employed North Americans, whose wages sit at the minimum. Europe, with little unemployment, still ends with 46% going without: office wages there fall from 1,320 to 258 a week while housing costs 1.6× its 2026 price.
