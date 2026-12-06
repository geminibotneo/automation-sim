# 0009: Who goes short

**Status:** draft
**Date:** 2026-12-06

## Why
A review of a full game found North Americans buying **half their usual food** by 2045 ([known issues](../design/known-issues.md)). Two simplifications cause it:

1. **A pop is one average household.** All of a region's manual workers share one budget, whether they have a job or not. In North America in 2045, 4% of them earn wages and 96% live on benefits, but the game treats them as one group with an average income.
2. **Going without is spread evenly.** When the budget doesn't cover basic needs, food, housing, energy and health care are all cut by the same share. So *everyone* eats 56%, instead of most people eating and some going hungry.

The next spec (people: births, deaths, age groups; [open question 9](../design/open-questions.md)) needs to know **how many people go hungry, and how badly**, because hunger will raise death rates by how severe it is. This spec provides that.

## What changes

### Model
1. **Employed and jobless households.** Each worker pop's budget is split between its employed and its jobless (with their dependents, in proportion):
    - the employed get their wages after tax;
    - the jobless get unemployment benefit;
    - both get any basic income;
    - savings are shared per head.

    The owners stay one group.

2. **Incomes are spread within each group.** Not everyone in a group earns its average: incomes follow a spread (a log-normal distribution around the group's average), one spread per region. From it the game knows what share of people can afford what. This takes no extra simulation, only a formula per group.

3. **Each region's spread is set so 2026 hunger matches today's:** the share of people who can't afford all their food in 2026 equals today's undernourishment (rough FAO figures):

    | Region | Undernourished today | Spread that gives it | Income inequality within a group (Gini) |
    |---|---|---|---|
    | North America | 2% | 0.94 | 0.50 |
    | Europe | 2% | 0.92 | 0.48 |
    | East Asia | 2% | 0.94 | 0.49 |
    | South Asia | 15% | 1.27 | 0.63 |
    | Latin America | 6% | 1.07 | 0.55 |
    | Africa | 20% | 1.39 | 0.67 |
    | Middle East | 8% | 1.06 | 0.54 |

    The game sets the spreads at the start from the undernourishment figures, the same way it sets other 2026 values ([Calibration](../world/calibration.md)).

4. **Food comes first.** Each household buys its food first, then the rest of its basic needs (housing, energy, health care, shared as today), then everyday goods, then luxuries. Public services still count first ([spec 0003](0003-public-services.md)). If the region's food supply runs short, everyone's food is cut by the same share on top, as today.

5. **Wellbeing** uses the average fulfilment over the spread: a group where 10% go hungry scores lower than one where everyone eats.

### Data and parameters
`data/pops.yaml`: new `undernourished` per region (the 2026 shares above). The spreads are derived from it, not set by hand.

### Indicators
- `hungry`: share of people who can't afford all their food.
- `hungry_severe`: share of people who can afford less than half their food.
- `basic_needs_unmet`: share of people who can't afford all their basic needs (food, housing, energy, health care).

Per region; the world value is people-weighted.

### API and dashboard
- The new indicators appear in `/api/metrics`, the region charts and the run report.
- Overview: "Going hungry: X% (Y% severely)" under wellbeing, with a warning when severe hunger rises above today's level.

### Saves
Old saves load: the spreads are derived from the data at load time.

### Wiki
[Needs](../world/needs.md) (food first, the spread), [Pops](../world/pops.md) (employed and jobless households), [Calibration](../world/calibration.md), indicators, the dashboard, the decision log, the baseline (new rows: hungry, severely hungry), [known issues](../design/known-issues.md) (move "going without cuts food as much as anything else" to Fixed).

## Tried before writing this spec
I estimated these shares in the current default game (spec 0008), outside the model: the hunger the new rules would report, before they change how people spend.

| Hungry (severely) | 2026 | 2035 | 2045 | 2050 |
|---|---|---|---|---|
| North America | 2% (0%) | 6% (2%) | 33% (13%) | 33% (12%) |
| Europe | 2% (0%) | 7% (2%) | 4% (1%) | 5% (1%) |
| East Asia | 2% (0%) | 4% (1%) | 35% (13%) | 34% (12%) |
| South Asia | 15% (6%) | 18% (7%) | 14% (5%) | 14% (5%) |
| Africa | 20% (9%) | 22% (11%) | 15% (6%) | 17% (8%) |

- Today the game reports instead that every North American eats 56% of their food in 2045.
- **Without the spread** (everyone in a group earns its average) and with food first, almost nobody would ever go hungry: basic needs are scaled to each region's 2026 income, so the average household in every region can afford them. The spread is what makes today's hunger in poor regions show.
- **Without food first** (all basics cut together, but with the spread), 88% of North Americans would go short of food in 2045.
- **The side effect:** with these spreads, about a quarter of people in rich regions and over half in South Asia and Africa can't afford *all* their basic needs in 2026 (mostly housing and health care). That is roughly the share near or below the poverty line, given the napkin basket of 200 credits a week per person in North America, so I think it's acceptable.

Because people will now buy food before housing, food demand should hold up in hard times while housing and energy fall instead. That changes prices and output, so the numbers after building will differ.

## Done when
- **2026 starts as before:** GDP, prices, wages and unemployment within 2% of the current start; the share going hungry in 2026 matches `undernourished` within one point in every region.
- **Food first (test):** a household whose budget is half its basic needs buys all its food.
- **Jobs matter (test):** in the default game, more people go hungry in North America in 2045 than in 2026; raising North America's `unemployment_benefit` to 0.8 lowers its 2045 hunger.
- **The formula matches a simulation (test):** the shares and purchases from the formula match a sample of 100,000 households drawn from the spread, within 1%.
- The checks of specs 0004–0008 still hold (no one-week crashes, no hidden shortages, wellbeing swings under 0.25 a year after 2040, the leader's agents at 96% between 2031 and 2036); money is conserved; saves load; all tests pass; the wiki builds; the baseline table is updated.

## Open questions for review
1. **How to set the spread.** Proposed: from today's hunger, so the next spec's deaths start from the right place. The alternative is from measured income inequality (Gini 0.3–0.45 within countries), which matches inequality better but shows almost no hunger in poor regions in 2026.
2. **What comes first.** Proposed: food first, then the other basic needs shared. Alternatives: a full order (food, housing, energy, health care), or food and housing first together.
3. **Wellbeing.** With the spread, 2026 wellbeing starts a few points lower than today's 0.94, because some people already go without. Proposed: accept it. The alternative is to rescale so 2026 starts where it does now.
4. **Savings:** shared equally per head between the employed and the jobless (proposed), or kept by the employed.
