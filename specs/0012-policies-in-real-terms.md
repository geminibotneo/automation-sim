# 0012: Policies in real terms, and an automation tax that taxes automation

**Status:** draft
**Date:** 2026-12-07

## Why
About 40 headless runs with different levers (scripts in `out/claude/` on the Deck) showed that no fixed setting of the levers gives people a decent living while automation happens. Each lever that should help backfires:

| Levers from 2026 on | Peak share going without | Deaths from hardship 2026–2050 | Life expectancy 2050 | What went wrong |
|---|---|---|---|---|
| none (baseline) | 45% | 418 M | 64 | owners take 80% of income, wages sink to the minimum |
| `basic_income` 0.3 | 79% | 1,134 M | 69 | prices × 167; wages don't follow, so real wages collapse; automation stops |
| `automation_tax` 0.5 | 67% | 538 M | 59 | less of *all* investment, not less automation; nobody gets the money |
| `public_spending` 2 + `automation_tax` 0.5 | ~100% | — | 9 | prices × 430,000 |
| owners' `income_tax` 0.7 + `basic_income` 0.3 | 54% | ~800 M | 55 | investment collapses, deficits stay |

Only a government that resets its levers every quarter from what it sees did well. It held public services at their 2026 real level, set a 50% automation tax, paid a basic income only out of revenue plus a 3% deficit, and set `unemployment_benefit` to 0.6. The result: 129 M deaths instead of 418 M, life expectancy 70, household consumption +37%, and automation about the same as the baseline. That something works only through constant hand-steering points at the rules, not at the player. Four rules make the levers misbehave:

1. **The automation tax doesn't touch automation decisions.** It is taken from owners' profit (`world.py`, `tax_auto`) but never enters a robot's return (`roi[:, B]`) or the margin for deploying agents. Since owners invest a fixed 69% of what is left, it cuts the building of farms, houses and power plants as much as robots.
2. **The minimum wage is fixed in 2026 credits.** Wages sit on it from about 2035 (knowledge work) and 2045 (manual work). Inflation erodes it. Deflation raises it: in the best run prices halved, the real minimum doubled, and 98% unemployment followed.
3. **Benefits and basic income are a share of the *current* average wage**, which itself sinks to the minimum. A benefit "of 40%" ends up paying a third of what basic needs cost ([open question 4](../design/open-questions.md)).
4. **Wages don't follow prices** ([known issue](../design/known-issues.md)). Any extra demand cuts real wages for good, and when workers get scarce the opposite happens: wages rise, transfers tied to them rise, deficits grow, and prices spiral.

## What changes

### Model
1. **The automation tax enters owners' decisions.** Owners count the tax as part of what a machine costs to run:
    - robots: return = (value of a robot's work × (1 − `automation_tax.robots`) − running cost) × 52 / body cost;
    - agents: deployed and added while their work, after `automation_tax.agents`, is worth more than their compute and energy.

    The tax still reaches the government as now.
2. **The minimum wage follows prices:** floor = `minimum_wage` × the region's 2026 average wage × the region's consumer prices (2026 = 1).
3. **Benefits and basic income follow prices, not wages:** each is a share of the region's 2026 average wage × its consumer prices. In 2026 they pay exactly what they pay now.
4. **Wages follow prices in part.** Each week wages move with the labor market as now, plus `price_link` × the change in consumer prices that week (0 = as now, 1 = fully indexed). The minimum wage still applies on top.

### Data and parameters
- `data/params.yaml`: `wages.price_link: 0.7` (proposed; see open question 1).
- `data/levers.yaml`: new descriptions for `minimum_wage`, `unemployment_benefit` and `basic_income` ("share of the region's 2026 average wage, adjusted for prices"). Ranges and defaults unchanged.

### API and dashboard
- Nothing new; the lever descriptions on the Policy tab change with `data/levers.yaml`.

### Saves
Old saves load. They have no 2026 price level to index from, so they use the CPI history in the save (2026 = its first week).

### Wiki
[Levers](../playing/levers.md), [Labor](../world/labor.md) (indexed minimum wage, wages following prices), [Government](../world/government.md) (indexed transfers), [Owners' decisions](../world/owners.md) (the automation tax in returns), the decision log, the baseline, [known issues](../design/known-issues.md) (remove "wages don't follow prices"), [open questions](../design/open-questions.md) (answer 4).

## Not in this spec (later specs)
- **Investment that follows demand.** Owners invest a fixed 69% of their income however much the economy can buy, so real output grows 3.5× by 2050 while household consumption barely moves, and any tax on owners cuts investment one for one.
- **A public budget in real terms, and debt that costs something.** `public_spending` above about 1.1 makes the deficit a fixed share of revenue at today's prices, which spirals (prices × 430,000; life expectancy 9 years). Government surpluses are never spent, which drains money and pushes prices down.
- **Missing levers:** transfers between regions (Africa and South Asia have almost no automation to tax), public ownership or a wealth fund, public house building.
- **A floor on how far life expectancy can fall** in one step, so extreme runs stay readable.

## Done when
- **2026 starts as before:** GDP, prices, wages and unemployment within 2% of the current start.
- **The real minimum wage holds (test):** with prices doubled by a demand shock, the minimum wage doubles too.
- **Transfers keep their value (test):** with prices up 50% and the average wage down 50%, a benefit of 0.4 still buys what it bought in 2026.
- **The automation tax slows automation (test):** with `automation_tax` 0.5 there are fewer robots in 2050 than in the baseline, while investment in non-robot buildings falls by less than half as much as now.
- **A plain basic income no longer runs away:** `basic_income` 0.3 with no other change keeps consumer prices below 3 through 2050 (now 167).
- **Fixed levers can work:** the setting `automation_tax` 0.5, `basic_income` 0.3 and `unemployment_benefit` 0.6, held from 2026 with no other changes, keeps the world's peak share going without below 25% and deaths from hardship below 200 M. This is about what the hand-steered run reached.
- All tests pass, saves load, the wiki builds, and the baseline table is updated.

## Open questions for review
1. **How strongly do wages follow prices?** Proposed 0.7 a week: most of a price rise passes into wages within a few months, as with wage settlements and indexed contracts. At 1, inflation never cuts real wages, which goes too far the other way.
2. **Index transfers to all consumer prices, or to the cost of basic needs?** Proposed: consumer prices, as most real pensions and benefits are. A basic-needs basket would protect the poorest better when food or housing jump.
3. **Should the automation tax also count in where agents are placed** (spec 0008: owners move agents to where they earn most)? Proposed: yes, after tax, so a region with a lower tax attracts agents. That makes tax competition between regions possible.
4. **Order of the later specs:** proposed real-terms budget and debt next (small), then investment following demand (big, changes the baseline).

## Outcome
Filled in after implementation.
