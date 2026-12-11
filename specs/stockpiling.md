# Stockpiling and warehouses

**Status:** approved
**Date:** 2026-12-11

## Why
Today every good is produced, bought, and consumed in the same week: unsold output vanishes and nobody holds reserves against supply shocks or income drops. Meanwhile, `robot_bodies` is tracked as a one-off capital counter outside the goods system. Adding per-region commercial and household stockpiles—backed by built-in storage on existing buildings and dedicated **warehouses** built through the [discrete buildings](buildings.md) system—gives the economy real physical buffers, absorbs temporary gluts and shortages, protects households during layoffs or disruptions, and unifies held capital goods with physical inventories under a dedicated **Goods** tab.

## How it works

### Model
1. **Storable goods (8 physical traded goods).**
   - Storable goods are marked `storable: true` in `data/goods.yaml`:
     - **Consumer goods (4):** `food`, `clothing`, `electronics`, `household_goods` (held by both owners and households).
     - **Input & capital goods (4):** `raw_materials`, `chips`, `machines`, `robot_bodies` (held by owners).
   - Non-storable goods: `energy`, `compute`, all regional goods (`services`, `health_care`, `housing`, `construction_points`), and all labor types (`knowledge_work`, `manual_work`, `research_work`).

2. **Two fungible storage pools backed by discrete buildings.**
   - Storage uses a single fungible unit per pool (1 unit of any storable good = 1 unit of storage).
   - Built on top of [discrete buildings](buildings.md): every building type in `data/buildings.yaml` can declare `storage_per_building` (storage units provided by each operational building; derelict buildings provide none).
   - **Commercial storage** (`cap_comm[r]`): sum of storage across `warehouse` buildings (dedicated high-capacity storage complexes) plus built-in on-site storage on productive buildings (`farm`, `mine`, `factory`, `chip_fab`, `power_plant`, `data_centre`, `medical_centre`, `service_hub`, `construction_yard`). Holds owners' stocks `stock_comm[r, g]` across all 8 storable goods.
   - **Household storage** (`cap_hh[r]`): built-in storage provided by operational `house` buildings (`buildings[r, house] * storage_per_building[house]`). Split across pop groups `p` in proportion to each pop's share of regional housing consumption (falling back to population share if housing consumption is zero), giving each pop group a storage cap `cap_hh_pop[r, p]` for its pantry `stock_hh[r, p, g]` across the 4 storable consumer goods.
   - If operational buildings become derelict and storage capacity drops below currently held stock, existing stock is not abruptly deleted; new deposits are simply blocked until stock falls below capacity through consumption, release, or spoilage.

3. **Warehouses and fill-rate investment.**
   - `warehouse` is a discrete building type in `data/buildings.yaml` with `outputs: {}` and a large `storage_per_building` (its `unit_capacity`), built from `construction_points` and subject to the same maintenance, `wear`, `derelicts`, `repair_progress` (`repair_cost_share = 0.30`), and `derelict_decay` rules as every other building in [buildings.md](buildings.md).
   - Because warehouses have no direct output margin, they plug into the Phase 4 ROI investment allocator via a **fill-rate ROI proxy**:
     ```
     fill = used_comm_storage / max(cap_comm, 1e-12)
     roi[r, warehouse] = roi0[r, warehouse] + warehouse_roi_slope * (fill - warehouse_target_fill)
     ```
     where `roi0[r, warehouse]` is initialized to the region's average building ROI at calibration and `warehouse_target_fill ≈ 0.75`. When commercial storage fills past target, warehouse ROI rises smoothly above normal and attracts construction points; when underused, ROI falls below normal and owners stop building them.

4. **Commercial stockpiling (target-buffer rule & local-first trade).**
   - Each region tracks a smoothed weekly regional use `use_s[r, g]` for each storable good and a target commercial buffer `target_comm[r, g] = target_weeks_comm[g] * use_s[r, g]` (capped by available commercial storage).
   - **Restocking demand:** When `stock_comm[r, g] < target_comm[r, g]` and commercial storage has headroom, owners add gentle restocking demand:
     ```
     q_restock[r, g] = lambda_restock * (target_comm[r, g] - stock_comm[r, g])
     ```
     capped by remaining commercial storage headroom and funded from owner working-capital / investment cash (so money moves from buying owners to sellers).
   - **Local-first buffer release:** Before region `r` imports a global good `g` from the world market (incurring transport surcharge), if local demand exceeds local output (`D_local > Q_local`), local commercial stock releases up to `min(stock_comm[r, g], D_local - Q_local)` directly to local buyers at the local price, crediting region `r`'s owners.
   - **World export of excess stock:** If `stock_comm[r, g] > target_comm[r, g]` and the world market has net excess demand (`D_world > Q_world`), excess stock up to `lambda_release * (stock_comm[r, g] - target_comm[r, g])` (or up to full excess during shortages) is offered to the world pool; sold units are credited to region `r`'s owners and included in `net_exports.<good>`.
   - **Unsold output:** After market clearing, any unsold output `(1 - SR) * Q` of a storable good is deposited into `stock_comm[r, g]` up to remaining commercial storage headroom (allocated proportionally if multiple goods compete for the last units of space); any remainder above capacity is lost as before.
   - **Price feedback (indirect only):** Prices continue to adjust solely from market excess demand `(D - S)` in `_clear` (where `D` includes restocking demand and `S` includes released stock). There is no separate direct price-to-stock-level nudge, avoiding inventory-cycle amplification.

5. **Household stockpiling (per-pop pantries).**
   - Each pop group `(r, p)` holds `stock_hh[r, p, g]` for the 4 storable consumer goods (`food`, `clothing`, `electronics`, `household_goods`), with target pantry `target_hh[r, p, g] = target_weeks_hh[g] * normal_cons[r, p, g]`, capped by `cap_hh_pop[r, p]`.
   - **Building the pantry:** When a pop's pantry is below target and it has household storage headroom, it allocates a gentle restocking demand `lambda_hh_restock * (target_hh - stock_hh)` out of its normal weekly consumption budget `budget[r, p]`.
   - **Drawing down during hardship or shortages:** Whenever delivered market consumption `q_got` falls short of the pop's desired consumption (whether from a market shortage `F < 1` or an income drop / layoff), the pop draws `min(stock_hh[r, p, g], shortfall)` from its own pantry to top up actual consumption (`q_consumed = q_got + q_drawn`). Wellbeing, basic-needs fulfilment, and famine mortality read `q_consumed`, so pantries directly buffer households against temporary shocks.

6. **Robot bodies unified into the stock system.**
   - Active robots (`robots_active[r]`, deployed as *Robotic worker* pops) and idle robot bodies (`stock_comm[r, robot_bodies]`) together form a region's total robot fleet (`total_bodies = robots_active + stock_comm[robot_bodies]`).
   - Newly purchased `robot_bodies` enter `stock_comm[r, robot_bodies]` and are deployed into `robots_active` when profitable; unneeded robots return to `stock_comm[r, robot_bodies]`.
   - **Storage & wear:** Only **idle** `robot_bodies` count toward commercial storage usage (working robots are deployed on the floor). Active robots continue to retire at `robots.retire_rate` and pay running costs; idle robot bodies pay no running costs and experience zero (or negligible, configurable) wear. Returning a robot to idle never deletes it even if commercial storage is full—it still counts toward used storage, preventing further deposits until space opens.

7. **Spoilage and obsolescence.**
   - Applied once per tick to both `stock_comm` and `stock_hh` via per-good weekly `spoilage` rates in `data/goods.yaml`:
     - `food`: perishable (~`0.02`–`0.03`/week).
     - Manufactured tech & consumer goods (`chips`, `electronics`, `clothing`, `household_goods`): light obsolescence/damage (~`0.002`–`0.005`/week).
     - Durable industrial goods (`raw_materials`, `machines`) and idle `robot_bodies`: `0.0` (or negligible).
   - Spoilage removes physical units only; no money is created or destroyed.

8. **2026 calibration & money conservation.**
   - Calibration initializes modest starting commercial stocks (`init_weeks_comm` weeks of regional use) and household pantries (`init_weeks_hh` weeks of consumption), and sizes initial `warehouse` buildings so each region starts near ~65–75% commercial storage fill (after accounting for built-in storage on other buildings).
   - Every cash flow—commercial restocking purchases, local-first and export stock sales, and household pantry purchases—clears through existing owner and household cash balances (`M_cap`, `M_pop`), preserving `money_check` identically.

### Data / parameters
- `data/goods.yaml`: per good, `storable: true | false` and `spoilage` (weekly decay fraction).
- `data/buildings.yaml`:
  - New `warehouse` building type (`build_cost`, `depreciation`, `unit_capacity` / `storage_per_building`, `outputs: {}`).
  - `storage_per_building` on existing building types (including `house` for household storage and productive buildings for on-site commercial storage).
- `data/params.yaml` (under `stockpiling`):
  - `enabled`: boolean toggle (used to validate Step 1 refactor parity before turning the feature on).
  - `target_weeks_comm` (default or per-good target commercial buffer in weeks of use), `lambda_restock`, `lambda_release`.
  - `target_weeks_hh` (target household pantry in weeks of consumption), `lambda_hh_restock`.
  - `warehouse_target_fill` (~`0.75`), `warehouse_roi_slope`.
  - `init_weeks_comm`, `init_weeks_hh` for 2026 calibration.

### Indicators / API / dashboard
- **Indicators (`data/metrics.yaml`):**
  - `stock_comm.<good>` (bn units held commercially), `stock_hh.<good>` (bn units held by households, consumer goods only), `stock_weeks.<good>` (total weeks of regional use held).
  - `storage_comm_cap`, `storage_comm_used`, `storage_hh_cap`, `storage_hh_used`.
  - `buildings.warehouse`, `buildings_derelict.warehouse`, `buildings_progress.warehouse` (via [buildings.md](buildings.md)).
- **API:**
  - `GET /api/state/regions/{region}`: adds `storage` (`commercial` and `household` capacity, used, fill %, and warehouse vs. on-site breakdown) and `goods_stock` (per storable good: commercial stock, household stock with per-pop breakdown, weeks of cover, weekly stored/drawn/spoiled flows, plus active vs. idle counts for `robot_bodies`).
  - `GET /api/state/goods`: world-level stockpile totals, global weeks of cover, and regional breakdown of reserves and storage fill for the world **Goods** view.
- **Dashboard:**
  - **`Buildings` tab** ([buildings.md](buildings.md)): includes **Warehouses** as a building card (operational count, under construction, derelicts, maintenance, storage provided) and shows built-in storage on other building cards.
  - **New `Goods` tab** placed right after `Buildings` (`Overview` · `Pops` · `Buildings` · `Goods` · `Industry` · `Charts` · `Markets` · `Budget` · `Policy` · `Events`):
    - *Region selected:* Commercial and Household storage fill bars (showing warehouse vs. on-site building storage), followed by all 8 storable goods grouped into **Consumer goods**, **Inputs**, and **Capital goods**—each showing commercial stock, household pantry (with per-pop breakdown for consumer goods), weeks of cover, net weekly flow/spoilage, and deployed vs. idle split for `robot_bodies`.
    - *World selected:* Global stockpile totals and weeks of cover per good, plus a regional breakdown of reserves and commercial/household storage fill %.
  - **`Industry` tab** ([industry-and-trade-view.md](industry-and-trade-view.md)): removes `Capital held` (now part of `Goods`), keeping output and trade treemaps.
  - **`Markets` tab:** shows weeks of stock held alongside price, supply, and demand for storable goods.

### Saves
- Persist `stock_comm` (`[R, G]`) and `stock_hh` (`[R, NP, G]`) in save state (warehouse building state persists via the building arrays from [buildings.md](buildings.md)).
- Legacy saves without stock fields migrate cleanly on load with `stock_comm = 0` (except any idle robot bodies if present), `stock_hh = 0`, and `warehouse` buildings at `0` (while built-in storage on existing buildings is immediately active).

## Building plan
1. **Step 1 — Refactor (zero behaviour change):** Add `stock_comm`, `stock_hh`, `warehouse` building type, built-in building storage, and unify `robot_bodies` into the stock model with `stockpiling.enabled: false`. Verify exact week-by-week indicator parity against the pre-refactor baseline.
2. **Step 2 — Enable stockpiling & `Goods` tab:** Turn on `stockpiling.enabled: true` (unsold-output storage, spoilage, target-buffer restocking, local-first release, household pantries, warehouse fill-rate ROI), add API endpoints and the `Goods` tab, and tune parameters for stability on the 2026–2050 baseline run.

## Invariants
- **Non-negative stocks:** `stock_comm ≥ 0` and `stock_hh ≥ 0` every week; non-storable goods always remain `0`.
- **Storage headroom respected:** No new deposits are added to commercial or household stock once the respective pool is at or above capacity (`cap_comm` / `cap_hh_pop`).
- **Robot body conservation:** `total_robot_bodies == robots_active + stock_comm[robot_bodies]` every week; only `robots_active` pay running costs and retire at `retire_rate`.
- **Money conservation:** `money_check` stays within tolerance every week across commercial restocking, local-first release, export sales, household pantry purchases, and spoilage.
- **Step 1 parity:** With `stockpiling.enabled: false`, the simulation reproduces the pre-refactor run identically.
- **Saves & baseline stability:** Mid-run save/reload resumes identically; legacy saves load cleanly; default 2026–2050 run remains free of inventory-cycle blowups and passes all run-report checks.

## Open questions
- Exact numeric tuning for `storage_per_building`, `spoilage` rates, `target_weeks_comm` / `target_weeks_hh`, `lambda_restock` / `lambda_release`, and `warehouse_roi_slope` to be calibrated on the 2026–2050 baseline during implementation.
- Future follow-up: government strategic reserves (policy lever for state food/energy stockpiles) once the government sector expands.
