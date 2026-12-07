# 0012: Policies in real terms, and an automation tax that taxes automation

**Status:** done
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

1. **The automation tax doesn't touch automation decisions — and taxes the wrong region.** It is taken from owners' profit (`world.py`, `tax_auto`) but never enters a robot's return (`roi[:, B]`), robot deployment, or the margin for deploying agents. Since owners invest a fixed 69% of what is left, it cuts the building of farms, houses and power plants as much as robots. Worse, `automation_tax.agents` taxes the *owner's* home region (`agent_rev_owner`) rather than where the agent works, so taxing agents in one region doesn't steer them away and lets foreign agents flood in untaxed.
2. **Public spending eats ~83–92% of every new tax dollar.** `public_spending = 1` spends a fixed share (`pub_share0`) of *all* government revenue on services and health care. Even when automation generates huge tax revenue in the 2030s, ~90% of it is automatically poured into extra public services (which are capped at basic + everyday needs anyway, so excess provision is wasted) instead of freeing budget for transfers.
3. **The minimum wage is fixed in 2026 credits.** Wages sit on it from about 2035 (knowledge work) and 2045 (manual work). Inflation erodes it. Deflation raises it: in the best run prices halved, the real minimum doubled, and 98% unemployment followed.
4. **Benefits and basic income are a share of the *current* average wage**, which itself sinks to the minimum. A benefit "of 40%" ends up paying a third of what basic needs cost ([open question 4](../design/open-questions.md)).
5. **Wages don't follow prices** ([known issue](../design/known-issues.md)). Any extra demand cuts real wages for good, and when workers get scarce the opposite happens: wages rise, transfers tied to them rise, deficits grow, and prices spiral.

Note: stress-testing an earlier draft of this spec showed that *unfunded* 2026 UBI (`basic_income = 0.3` from day one, when factories are at 95% and automation revenue barely exists) hyperinflates once indexed to CPI, because the government prints ~15–20% of GDP in real demand every week forever. That is expected economics rather than a bug: taxes and spending should stay separate in the general budget, and transfers have to be phased in as revenue exists to pay for them.

## What changes

### Model
1. **The automation tax enters owners' decisions and taxes agents where they work:**
    - **robots:** owners count `(1 − automation_tax.robots)` both when deciding how many existing robots to deploy (`_labor`) and in new-robot return (`roi[:, B]`, without double-applying the tax).
    - **agents:** taxed by the **work region** (not the owner's home region). Deployment, placement (`dep_oj`), and growth use after-tax value `v × (1 − automation_tax.agents[work_region])`. Owners receive net earnings and each work region's government collects the tax on agents working there, keeping `money_check` exact.
2. **Public spending is in real terms per person:** `public_spending = 1` buys each region's 2026 real units per person of `services` and `health_care` (scaled by current population), instead of a fixed share of all tax revenue. Revenue and spending remain independent in the general budget.
3. **The minimum wage follows prices:** floor = `minimum_wage` × the region's 2026 average wage × the region's consumer prices (2026 = 1).
4. **Benefits and basic income follow prices, not wages:** each is a share of the region's 2026 average wage × its consumer prices. In 2026 they pay exactly what they pay now.
5. **Wages follow prices in part:** each week wages move with the labor market as now, plus `price_link` × the relative change in consumer prices that week (a pass-through share: 0 = as now, 1 = full immediate pass-through). The minimum wage still applies on top.
6. **Hardship indicator consistency:** in `_hardship`, clamp `without = max(without, severe)` so under severe shop shortages (`fill_basic < 0.5`), `going_without_severe` can never exceed `going_without`.

### Data and parameters
- `data/params.yaml`: `wages.price_link: 0.7` (pass-through share; sensitivity check from 0.0 to 0.7 showed 0.7 keeps CPI lowest and deaths lowest in funded runs).
- `data/levers.yaml`: updated descriptions for `minimum_wage`, `unemployment_benefit`, `basic_income` ("share of the region's 2026 average wage, adjusted for prices"), `public_spending` ("1 = each region's 2026 real services and health care per person"), and `automation_tax` (agents taxed where they work). Ranges and defaults unchanged.

### API and dashboard
- Nothing new; the lever descriptions on the Policy tab change with `data/levers.yaml`.

### Saves
Old saves load. They derive the 2026 price level from the CPI history in the save (its first week), and 2026 public services per person from the saved `prov_pp` (falling back to the current provision if absent).

### Wiki
[Levers](../playing/levers.md), [Labor](../world/labor.md) (indexed minimum wage, wages following prices), [Government](../world/government.md) (real-terms public spending, indexed transfers, work-region agent tax), [Owners' decisions](../world/owners.md) (the automation tax in returns and deployment), the decision log, the baseline, [known issues](../design/known-issues.md) (remove "wages don't follow prices"), [open questions](../design/open-questions.md) (answer 4).

## Not in this spec (later specs)
- **Government budget, debt and surpluses (next spec):** real-terms `public_spending` fixes the spending side, but deficits still cost nothing and unspent surpluses still accumulate in `M_gov` (draining money out of circulation and pushing baseline CPI down as GDP grows). A dedicated budget spec will add debt interest, borrowing constraints, and surplus handling — keeping taxes and spending independent rather than hardwiring any tax to UBI.
- **Investment that follows demand.** Owners invest a fixed 69% of their income however much the economy can buy, so real output grows 3.5× by 2050 while household consumption barely moves, and any tax on owners cuts investment one for one.
- **Missing levers:** transfers between regions (Africa and South Asia have almost no automation to tax), public ownership or a wealth fund, public house building.
- **A floor on how far life expectancy can fall** in one step, so extreme runs stay readable.

## Done when
- **2026 starts as before:** GDP, prices, wages and unemployment within 2% of the current start.
- **The real minimum wage holds (test):** with prices doubled by a demand shock, the minimum wage doubles too.
- **Transfers keep their value (test):** with prices up 50% and the average wage down 50%, a benefit of 0.4 still buys what it bought in 2026.
- **The automation tax slows automation (test):** with `automation_tax` 0.5 there are fewer robots in 2050 than in the baseline, while investment in non-robot buildings falls by less than half as much as now.
- **Regional agent tax competition works (test):** raising `automation_tax.agents` in one region steers mobile agents toward lower-tax regions, the work region collects the tax, and `money_check` stays near zero.
- **Hardship ordering holds (test):** `going_without >= going_without_severe` even when shop shortages drop `fill_basic` below 0.5.
- **Phased, funded policy works:** `automation_tax` 0.5 and `unemployment_benefit` 0.6 from 2026, with `basic_income` phased in as automation revenue arrives (e.g. `0.15` in 2035 → `0.30` in 2042), keeps consumer prices below 3, deaths from hardship below 150 M (vs. ~416 M baseline), and life expectancy above 70.
- All tests pass, saves load, the wiki builds, and the baseline table is updated.

## Open questions for review
1. **Index transfers to all consumer prices, or to the cost of basic needs?** Proposed: consumer prices, as most real pensions and benefits are. A basic-needs basket would protect the poorest better when food or housing jump.
2. **Wage price pass-through (`price_link`):** `0.7` (each week's wage update includes 70% of that week's CPI change; sensitivity check across `0.0, 0.3, 0.4, 0.5, 0.7` showed `0.7` gives the lowest peak CPI and fewest hardship deaths in funded runs).
3. **Order of the later specs:** proposed government budget, debt & surpluses next (resolving baseline surplus deflation and free deficits cleanly), then investment following demand (big, changes the baseline).

## Outcome
Built as specified. All tests pass (7 new tests covering real minimum wage, real transfers, automation tax slowing robots, regional agent tax competition, hardship ordering, phased funded policy, and old-save loading), and the wiki builds in strict mode.

**Phased funded policy (`automation_tax` 0.5 + `unemployment_benefit` 0.6 from 2026, `basic_income` 0.15 in 2035 → 0.30 in 2042) with `price_link = 0.7`:** CPI peaks at 2.71 and ends at 1.79, deaths from hardship drop from 445 M (baseline) to **82.8 M**, life expectancy in 2050 rises to **73.2**, peak share going without is **21.0%**, and 711 M robots are built.

**Default game, 2026–2050:** 445 M deaths from hardship; because `public_spending` is now fixed in real terms per person while unspent government surpluses still sit in `M_gov`, the untouched baseline deflates to CPI 0.03 (to be addressed in the next government budget & debt spec).
