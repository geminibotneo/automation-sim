# Consumer goods and luxury

**Status:** live
**Date:** 2026-12-12

## Why
Needs come in three tiers (basic, everyday, luxury), but every good factories made was an everyday good, and the luxury tier was only a fixed mix of ordinary goods (services 40%, housing 15%, household goods 12%, health care 10%, electronics 10%, clothing 8%, compute 5%). With no limit on how much of any one good a rich household buys, North American owners (about 1% of people) were buying ~21,000 credits of clothing a week each by 2044 and bidding housing prices up to 1.75, while workers' housing halved.

Factory goods now line up with the tiers: **clothing** is a basic need, **household goods** (now including electronics) are everyday, and a new **luxury goods** line gives luxury spending something of its own to buy. Ordinary goods are then bought only up to each pop's fixed needs; above that, money goes to luxury goods, services and some housing.

## How it works

### Model
1. **Tiers** (`data/needs.yaml`; quantities per person at the reference standard, scaled by region and `class_multiplier` as before):
   - **Basic:** food, housing, health care, energy, **clothing** (moved from everyday; 12).
   - **Everyday:** household goods (**37** = 25 + electronics' 12), services, compute.
   - **Luxury:** whatever money is left after the everyday tier, spent by fixed weights: **luxury_goods 0.50, services 0.35, housing 0.15**. The same for every pop.
   - Clothing gets basic-tier priority: a household that can't afford all basic needs cuts it by the same share as food, housing, energy and health care.
2. **Electronics is merged into household goods.** Phones and appliances are household goods. The household goods recipe is the cost-weighted blend of the two old recipes (25:12):
   - `household_goods: {raw_materials: 0.24, chips: 0.08, manual_work: 0.22, knowledge_work: 0.07, energy: 0.05, machines: 0.05}`
   - Users of electronics take household goods instead: medical centres 0.07 + 0.03 → **0.10**, service hubs 0.04 + 0.02 → **0.06**.
   - World production shares, stock targets and spoilage of household goods are the same blend. Consumer demand for chips is preserved through household goods.
3. **Luxury goods** (`luxury_goods`): a new global, storable consumer good made on a new **factory** line. It stands for everything from handmade items to sports cars with automated parts. It is craft- and brand-heavy:
   - `luxury_goods: {artisan_work: 0.35, knowledge_work: 0.10, manual_work: 0.05, raw_materials: 0.15, energy: 0.03, machines: 0.02}` (inputs 0.70 of the price, like other factory goods).
   - Until [spec human-only-work](human-only-work.md) adds artisans, the 0.35 craft share is manual work (`manual_work: 0.40`).
   - World production shares in 2026: roughly where luxury brands are (Europe-heavy); spoilage 0.003; stock targets like clothing.
4. **Calibration.** The 2026 start is recalculated as usual; luxury goods demand in 2026 is what the luxury tier buys at 2026 budgets.

### Data / parameters
- `data/goods.yaml`: remove `electronics`; add `luxury_goods`; household goods production shares blended.
- `data/buildings.yaml`: factory recipes (household goods, new luxury goods line); medical centre and service hub inputs.
- `data/needs.yaml`: tiers and luxury weights as above.
- `data/params.yaml`: stock targets (`target_weeks_*`, `init_weeks_*`) drop electronics and add luxury goods.

### Indicators / API / dashboard
- `demand.luxury_goods`, `price.luxury_goods`, `capacity`/output indicators follow from the goods list; electronics indicators disappear.
- Goods tab, trade view and stockpiling list the new good (specs [stockpiling](stockpiling.md), [industry-and-trade-view](industry-and-trade-view.md) updated to name it).

## Invariants
- Every good bought by the luxury tier has positive weight and the weights sum to 1.
- No recipe or need references `electronics`.
- Ordinary goods (food, clothing, household goods, health care, energy, compute) are bought only up to each pop's basic and everyday needs; only luxury goods, services and housing take luxury-tier money.

## Open questions
- **Housing in the luxury tier (0.15).** It is the same share as before, so this spec alone doesn't stop owners bidding up housing; [spec owner-spending](owner-spending.md) slows how fast their luxury budget grows. If North American housing prices still spike in test runs, lower the share or move second homes into the planned household-wealth spec (as assets).
- **Tuning the 50/35/15 split** against data on luxury goods vs. luxury experiences.
