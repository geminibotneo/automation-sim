# Stockpiling and warehouses

**Status:** draft
**Date:** 2026-12-10

> Rough draft from a design conversation, to be reworked in its own design (grill-me) session before anything is built. Everything below is a proposal, not current behaviour.

## Why
Today every good is produced, bought and used up in the same week: unsold output is lost and nobody holds a stock of anything ([goods](../world/goods.md)). That leaves two gaps:

- **Robot bodies are an odd one out.** They are the only good that becomes a held stock (each region's robot count), kept in its own variable outside the goods system. Idle robot bodies are capital, but the game has no general place for held capital goods; for now they sit in an Industry tab card built just for them ([spec worker-pops](worker-pops.md)).
- **No buffers.** A supply shock goes straight to shortages and hunger, because nothing can be drawn down. There are no strategic reserves, no food stockpiles against famine, and prices swing more than real ones would.

The mental model: a region has **buildings** (capacity to make things: farms, factories, data centres, houses, and now warehouses) and **goods** (consumer goods and capital goods), and goods can be **held in stock**. Robot chassis are a capital good held in stock; a working robot is a chassis put to work (a *Robotic worker* pop), an idle one is a chassis in stock.

## How it works (proposal)

### Model
1. **Stocks per region and good.** Each region holds a stock of each storable good (owned by its owners to start with). Labor, services, housing and construction points can't be stored.
2. **Warehouses.** A new building type in `data/buildings.yaml`, built from construction points like any other. Its capacity is storage (units of goods held) instead of output. Stock above warehouse capacity can't be added; perhaps some goods (food) also spoil a share per week.
3. **Markets with stocks.** Supply in a week is output plus what holders release from stock; unsold output goes into stock, up to warehouse capacity, instead of being lost. Prices may react to stock levels (weeks of use held) as well as to the gap between supply and demand.
4. **Buying ahead.** Holders buy more than they use now when it pays: for example, when the price is below what they expect, or when stocks fall below a target of N weeks of use. This decision rule is the hard part: such rules are known to cause inventory cycles (everyone stocks up, prices spike, everyone stops, prices crash), and the model is already sensitive ([decision 49](../design/decisions.md)).
5. **Robot bodies become a stock (refactor).** The separate robot count becomes the stock of the `robot_bodies` good:
   - bought bodies go into stock; robots at work are bodies drawn from that stock each week, idle bodies stay in it;
   - wear (`robots.retire_rate`) becomes depreciation of the stock;
   - open: whether robot bodies need warehouse space (idle robots sit where they work, on the factory floor; requiring warehouses would suddenly force owners to build them for robots they already have), or are exempt like installed capital.
   - Robot pops (*Robotic workers*) and their running costs stay as they are: only robots at work pay running costs ([spec worker-pops](worker-pops.md)).
6. **Trade.** Global goods are held per region. Open: whether a region draws on its own stock before importing, and whether stocks can be shipped.
7. **Money.** Stocks are an asset of their holders, valued at current prices. The money check (money only moves, never appears) and owners' income must count buying into and selling from stock correctly.

### Data / parameters
- `data/buildings.yaml`: `warehouse` (build cost, depreciation, storage per unit of capacity).
- `data/goods.yaml`: per good, `storable` (and perhaps `spoilage` per week).
- `data/params.yaml`: the buying-ahead rule (target weeks of stock, price expectation speed), the price response to stock levels.
- Starting stocks in 2026 from data (rough weeks of use per good), and starting warehouse capacity.

### Indicators / API / dashboard
- Indicators: `stock.<good>` (units held), `stock_weeks.<good>` (weeks of use held), warehouse capacity and fill.
- Industry tab: warehouses as a building card; the **Capital held** card (today robot bodies only) becomes a stocks card listing every good held, with in-use and idle for robot bodies.
- Markets tab: stock held next to price, supply and demand.

### Saves
- A new state field for stocks per region and good. Saves without it load with stocks from the robot count (robot bodies) and zero for other goods.

## Building plan
1. **Refactor (no behaviour change):** stocks and warehouses with all stocks at zero and no buying ahead; robot bodies moved into the stock of `robot_bodies`. Proven by running old and new code side by side and comparing every indicator week by week (the model is chaotic, so tolerances on long runs don't work).
2. **Feature:** turn on storing unsold output, buying ahead and warehouses, tune for stability, and accept that results shift.

## Invariants (proposal)
- Stocks are never negative and never exceed warehouse capacity (for goods that need it).
- Money is conserved with stocks bought and sold.
- With buying ahead off and no starting stocks, the game plays exactly as before (step 1).
- Robot bodies held = robots at work + idle bodies.

## Open questions
- Who holds stocks: only owners, also the government (strategic reserves as a lever: food, energy), households?
- The buying-ahead rule, and how to keep it from causing inventory cycles.
- Do prices react to stock levels, and how strongly?
- Do robot bodies (and later other installed capital) need warehouse space?
- Spoilage per good; which goods are storable at all (compute? energy?).
- Starting stocks and warehouse capacity for 2026, and where the data comes from.
- Trade: drawing on own stock before importing; shipping stocks between regions.
- Should agents' compute capacity (data centres) be treated the same way as robot bodies, as capital that is held idle?
