# Storage rent

**Status:** draft (set aside)
**Date:** 2026-12-11

> **Set aside 2026-12-11.** The storage bottleneck came from robots taking their body cost in storage (a truckload of bulk goods per humanoid). Robots now take a fixed `robots.storage_per_robot` ([spec gig-labor-market](gig-labor-market.md) step 9), and storage no longer limits automation. A trial build also showed that a rent moving like a goods price winds up against a storage supply that takes a year or more to build (fill swung 15–100%); rent set directly from fill (`(space wanted / target)^4`, floor at wear, cap 10×) kept the big regions 60–100% full. Revisit if goods storage gets tight.

## Why
Warehouses make nothing, so nothing pays them. Every other building's return comes from what it sells; a warehouse's return is a made-up fill-rate number ([spec stockpiling](stockpiling.md), step 3) that is at most about the normal return plus 0.25. Robots, meanwhile, live in commercial storage ([spec gig-labor-market](gig-labor-market.md)) and subtract a fixed, cost-based rent that never reflects scarcity. In the 2026–2050 baseline, North America's commercial storage sits 93–100% full for years, robots return 200–770% a year but can buy only the free room, and warehouses (about 30%) lose the investment ranking to buildings returning 40%. The robots that would pay for the space are blocked, and the space they would pay for is never built.

This spec gives storage a **price**: one rent per unit of commercial storage space per region. It rises while space is short and falls while it is spare, like a goods price. Warehouses earn it, robots pay it, and both see the same number, so when storage is the bottleneck, building storage becomes the best use of money.

## How it works

### Model
1. **One rent per region.** `rent[r]` is credits per unit of commercial storage space per week.
   - **2026 start:** the cost of providing the space, the robot rent used until now: warehouse build cost per unit of space × the region's construction-points price × (warehouse depreciation + the warehouses' normal return a week).
   - Saves made before this spec start from the same cost-based rent at load.

2. **Space wanted.** Each week, the commercial space owners want:
   - the robot fleet's space (`stock_comm[r, robot_bodies]`);
   - plus the space of the robots owners want to buy but can't fit: the robot gap their target stock leaves (`rob_target − robots`, at least 0) × body units;
   - plus the goods buffer targets (`target_comm`, before they are scaled down to fit).

3. **Weekly rent update** (after markets, with the other prices):
   ```
   excess = clip(space_wanted / (storage_comm_cap × warehouse_target_fill) − 1, −clip, clip)
   rent  ← max(rent × (1 + rent_eta × excess), min_price)
   ```
   - `rent_eta` (0.1) is faster than goods prices (0.04): space can't be imported, so the local price carries the whole adjustment. With `clip` 0.3 rent moves at most 3% a week (×4 in about 11 months).
   - The blocked robots in `space_wanted` let the excess go above what a full warehouse can show as fill.

4. **Warehouses earn the rent** (replaces the fill-rate return of [stockpiling](stockpiling.md) step 3):
   ```
   roi[r, warehouse] = (rent[r] / space_cost[r] − warehouse depreciation) × 52
   space_cost[r] = warehouse build cost / storage_per_building × construction-points price
   ```
   At the cost-based rent this equals the warehouses' normal return (`roi0`), as the fill-rate return did at target fill. The hurdle is unchanged.
   - **Warehouse target stock:** enough warehouses for `space_wanted` (not only the space in use) at `warehouse_target_fill`, after on-site storage. The blocked robots therefore also open a gap owners can fund.

5. **Robots pay the rent.** The robot return ([owner-investment](owner-investment.md) step 6) subtracts `body units × rent[r]` per robot instead of the fixed cost-based rent.

6. **Rent is an internal price.** All owners of a region are one pool, so rent paid by robot owners and goods holders to warehouse owners nets to zero: no money moves between pops and no account changes. Rent only changes the returns owners compare when they invest.
   - On-site storage in other buildings earns no rent in their returns; their return comes from their output.
   - How space is shared does not change: robots keep their place first, goods buffers are scaled down to fit, and unsold output fills what is left ([stockpiling](stockpiling.md) steps 4 and 6).

### Data / parameters
- `data/params.yaml` `stockpiling`: `rent_eta` (0.1). `rent_clip` reuses `prices.clip`, `min_price` reuses `prices.min_price`.
- `warehouse_roi_slope` is removed. `warehouse_target_fill` stays (the fill rent aims for).

### Indicators / API / dashboard
- `storage_rent` per region: rent per unit of space per week, and as a multiple of the cost-based rent (`storage_rent_index`, 1 = cost of providing the space).
- `storage_wanted` per region: space wanted ÷ commercial storage.
- **Goods tab:** the commercial storage bar shows the rent and space wanted next to the fill.
- **Investment tab:** the warehouse row's return reads "rent earned"; the robot row's return shows the rent it pays.

### Saves
- `rent` (`[R]`) is saved. Older saves start it at the cost-based rent (step 1).

## Invariants
- At the 2026 start, rent equals the cost-based rent and the warehouse return equals its normal return.
- Rent rises in a week where space wanted exceeds storage at target fill and falls in a week where it is below; it never moves more than `rent_eta × clip` in a week.
- The robot return and the warehouse return use the same `rent[r]`.
- Rent creates and destroys no money: money is conserved as before.
- With storage full and robots blocked, rent rises until warehouses rank above robots or the blocked robots stop wanting space.

## Open questions
- **Rent sizes goods buffers.** Owners could hold fewer weeks of goods when rent is high, so goods and robots compete for space through the price (set aside 2026-12-11; option 2 of the design session). Later still, the price could decide all sharing of space, with no robots-first rule.
- **Rent as a real money flow** once the household-wealth spec lets different savers own different assets: warehouse owners then earn rent from others.
