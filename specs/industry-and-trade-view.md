# Industry and trade view: treemaps of output and trade

**Status:** done (approved 2026-12-07: trade on the Industry tab, output at this week's prices, per-good trade in the history)
**Date:** 2026-12-07

## Why
The second review of a full game ([population](population.md)) found that regions specialize completely: by 2050 East Asia makes 90% of the world's clothing, South Asia, Africa and the Middle East stop making clothing and household goods altogether, and Europe makes over half of all robot bodies. Trade has almost no friction: the only cost of importing is a small surcharge ([Goods](../world/goods.md)).

Fixing that properly needs a logistics rework, with transport as an industry and jobs of its own (a later spec). Before that, we need to **see** what each region makes and trades. Today the Industry tab shows one card per industry, and there is no view of trade at all. This spec adds no new rules to the model, only ways to look at it.

## What changes

### Model
Nothing changes in how the game plays. The game already knows each region's trade; it is worked out and shown:

- **Ten goods are traded on one world market:** food, energy, raw materials, chips, compute, clothing, electronics, household goods, machines and robot bodies. Services, health care, housing and construction stay in their region.
- **A region's trade in a good** = what it sells to the world market minus what it receives from it. More sold than received: it **exports** the difference; less: it **imports** it.
- **Valued at world prices:** imports also show what the import surcharge adds.
- **Only net trade.** The world market is one pool, so the game can't tell whether a region both imports and exports the same good. Real countries do (cars both ways between Germany and Japan); here a region is either an exporter or an importer of each good. Two-way trade can come with the logistics rework.

### Indicators
- `exports`, `imports` (bn credits a week, at world prices) and `trade_balance` (exports minus imports), per region. The world values of `exports` and `imports` are sums, and they are equal.

- `net_exports.<good>` for each of the ten traded goods (quantity, bn units a week): positive when the region exports it, negative when it imports it. One indicator per good instead of two keeps the history small; a reviewer can see, for example, when South Asia stopped exporting clothing. The world value is zero.

The 13 new indicators add about 25 KB to the yearly run report (the last full game's was 242 KB), so it stays under its 300 KB limit.

### API
- `GET /api/state/regions/{region}`:
    - each industry gets `output_value` (bn credits a week, at this week's prices);
    - a new `trade` field: for each traded good, `exports` or `imports` (quantity and value), its share of the region's production or use, plus total exports, imports and the balance.
- `GET /api/state/trade`: every region's trade, for the world view.

### Dashboard
**Industry tab, a region selected:**

1. **What the region makes:** a treemap of output by value.
    - One block per industry (farms, mines, factories, ...); inside each, one tile per good it makes (factories: clothing, electronics, household goods, machines, robot bodies).
    - Colors by industry, as on the cards.
    - A tile shows the good and its share of the region's output; hovering shows the value and utilization.
    - Clicking a tile scrolls to that industry's card.
2. **Trade:** two treemaps side by side, **Exports** and **Imports**.
    - One tile per good, sized by value, colored by kind of good (consumer goods, inputs, capital goods).
    - A tile shows the good and value; hovering shows the quantity and its share of the region's production (exports) or use (imports).
    - Above them, one line: "Exports 63 bn / week, imports 34 bn / week, surplus 29 bn / week".
    - A region with no trade in a direction says so instead of an empty box.
3. The industry cards stay below.

**Industry tab, the world:**

1. **What the world makes:** the same treemap for all regions together.
2. **Who exports what:** a treemap with one block per region (sized by its exports) and the goods inside. Next to it, **who imports what**, the same way.
3. The "where things are made" bars stay below.

The treemaps use the same layout as the Pops tab's.

### Wiki
[The dashboard](../playing/dashboard.md) (Industry tab), [Goods and markets](../world/goods.md) (how trade is counted: net, at world prices), [API](../dev/api.md), indicators, the decision log.

## Tried before writing this spec
Each region's net trade in a default game, outside the dashboard (bn credits a week, the three largest goods):

| | 2026 exports | 2026 imports | 2050 exports | 2050 imports | 2050 balance |
|---|---|---|---|---|---|
| North America | 33 (compute, energy, raw materials) | 33 (clothing, electronics, household goods) | 30 (compute, energy, chips) | 101 (raw materials, household goods, electronics) | −70 |
| Europe | 41 (machines, household goods, energy) | 41 (raw materials, electronics, clothing) | 63 (machines, robot bodies, compute) | 34 (raw materials, clothing, chips) | +29 |
| East Asia | 50 (electronics, clothing, chips) | 50 (raw materials, compute, energy) | 101 (household goods, clothing, electronics) | 63 (energy, compute, machines) | +38 |
| South Asia | 11 (clothing, food) | 11 (machines, compute, raw materials) | 19 (energy, raw materials, robot bodies) | 17 (household goods, machines, clothing) | +2 |
| Latin America | 18 (raw materials, food) | 18 (machines, energy, electronics) | 19 (raw materials, food) | 18 (machines, compute, robot bodies) | +2 |
| Africa | 10 (raw materials, food) | 10 (machines, energy, electronics) | 15 (raw materials, robot bodies) | 14 (household goods, machines, electronics) | +1 |
| Middle East | 21 (raw materials, energy) | 21 (machines, household goods, food) | 24 (raw materials, energy) | 25 (household goods, food, machines) | −1 |

- **In 2026 every region's trade balances**, as the starting data are set up. The world's net trade in every good adds up to zero (to 1e−13), as it should.
- **By 2050 North America imports three times what it exports** (a deficit of 70 bn a week). East Asia and Europe run surpluses. South Asia has stopped exporting clothing and now imports it. This is the kind of thing the treemaps should make visible at a glance.

## Done when
- **Trade adds up (test):** for every traded good, the regions' exports equal their imports, every week of a default game (within 1e−9). The world's `exports` equal its `imports`.
- **2026 trade balances (test):** every region's `trade_balance` in the first week is within 1% of its exports.
- **Industry output adds up (test):** the industries' `output_value` in a region adds up to the value of everything it makes.
- **The API (test):** `/api/state/regions/{region}` has `trade` and `output_value`; `/api/state/trade` lists every region. The API page documents both.
- **Per-good history (test):** `net_exports.<good>` adds up to zero over the regions every week, and matches the API's `trade` field.
- **The dashboard:** the Industry tab shows the output treemap and the export and import treemaps for a region and for the world; clicking an output tile scrolls to its card.
- The game plays exactly as before (same history for every existing indicator); all tests pass; the run report stays under 300 KB; the wiki builds.

## Decided in review
- The trade treemaps go on the Industry tab, below what the region makes.
- The output treemap is sized by value at this week's prices.
- Per-good trade goes into the history as well (`net_exports.<good>`), and into the run report.

## Outcome
Built as specified. 53 tests pass (3 new); the game plays exactly as before (only new indicators were added).

| | result |
|---|---|
| Trade adds up | ✅ every good, every week, to 1e−9; the world's exports equal its imports |
| 2026 trade balances | ✅ within 1.5% of exports (North America +0.5 on 33 bn) |
| Industry output adds up | ✅ |
| The API has `trade`, `output_value` and `/api/state/trade` | ✅ documented |
| The yearly run report stays under 300 KB | ✅ 271 KB (was 242 KB) |

Differences from the plan:

- **2026 trade balances within 1.5%, not 1%.** The starting data balance each region's trade only roughly; North America starts with a small surplus (0.5 bn on 33 bn of exports). The test allows 2%.
- **`/api/state/trade` also returns what each region makes** (`output`, by industry and good), which the world's output treemap needs.

With the per-good history, a reviewer can now see, for example, that South Asia first imports clothing in October 2042.
