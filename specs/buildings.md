# Discrete buildings

**Status:** live
**Date:** 2026-12-11

## Why
Today each region's buildings are a single continuous capacity float that grows fractionally every week and melts away smoothly by depreciation. Replacing continuous capacity with discrete building complexes—tracked per region and building type like pops—gives the economy tangible real-estate capital with real construction lead times, explicit maintenance, repairable derelicts, and tech-driven building efficiency, while laying the groundwork for future sub-regional splits and building-level events.

## How it works

### Model
1. **Per-`(region, type)` aggregate state.** To keep the simulation fast and vectorized, buildings are tracked per `(region, building_type)` rather than as individual object instances:
   - `buildings` (`int`): operational building complexes (large continental-scale complexes: mega-factories, data-centre campuses, housing districts).
   - `build_progress` (`float ≥ 0`): accumulated construction toward the next building(s). Each whole unit (`floor(build_progress)`) comes online as a new operational building, leaving the fractional remainder.
   - `derelicts` (`int`): operational buildings that have fallen into disrepair from missed maintenance. They produce nothing and require no maintenance.
   - `wear` (`float ∈ [0, 1)`): accumulated unmaintained depreciation in building-equivalents. Each whole unit moves a building from `buildings` into `derelicts`.
   - `repair_progress` (`float ≥ 0`): accumulated repair work on derelict buildings. Each whole unit restores a derelict building to `buildings`.
   - `derelict_decay` (`float ∈ [0, 1)`): accumulated decay of unrepaired derelicts. Each whole unit permanently demolishes a derelict building.
2. **Unit capacity and building efficiency.**
   - Each building type in `data/buildings.yaml` defines `unit_capacity` (output units/week per building at 2026 technology `T_production = 1`), scaled so major regions start in 2026 with roughly **50–200 operational buildings per type**.
   - One building costs `unit_build_cost = unit_capacity × build_cost` construction points.
   - Production technology increases output per building via a modest efficiency multiplier:
     ```
     building_efficiency = T_production ^ production_capacity_exp
     ```
     This stacks with `T_production`'s non-labor input reduction (`production_input_exp`) and [automation throughput](automation-throughput.md):
     ```
     productivity = building_efficiency × (1 + (throughput_max − 1) × automation)
     ```
   - Base capacity is `cap_base = buildings × unit_capacity`. Planned output is `Q0 = cap_base × util × mix × productivity`, and `mrel_ref = mrel0 / productivity` (preventing false throttling as efficiency rises).
3. **2026 calibration.**
   - Calibration computes each region's target 2026 base capacity `cap0` as before, then converts to building units `raw = cap0 / unit_capacity`.
   - `buildings = floor(raw)` and `build_progress = raw − buildings` (so the fractional remainder starts as a building partway through construction). `derelicts`, `wear`, `repair_progress`, and `derelict_decay` start at `0`.
4. **Maintenance, repair, construction, and decay (tick Phase 4 & Phase 9).**
   - **Maintenance first:** Each operational building requires `unit_build_cost × depreciation` construction points per week to stay maintained. In Phase 4 (investment), non-R&D investment is split between construction and robots by ROI and capital weight (using `buildings × unit_build_cost` as existing building capital); within construction spending, owners reserve spending for maintenance before allocating the remainder across building types by ROI (if construction investment cannot cover full maintenance, maintenance spending is scaled proportionally across types). In Phase 9, delivered construction points (`cp_got`) cover maintenance first.
   - **Disrepair (derelicts):** Any maintenance shortfall for type `b` adds `shortfall_cp / unit_build_cost` to `wear`. Whenever `wear ≥ 1`, `n = min(buildings, floor(wear))` buildings move from `buildings` to `derelicts` and `wear -= n`. (When `buildings == 0`, `wear = 0`.)
   - **New investment & repair priority:** Remaining investment is allocated across building types by ROI and capital weight (using `buildings × unit_build_cost` as existing capital, just as before). When construction points arrive for type `b`:
     - If `derelicts > 0`, points go to **repair first** at `repair_cost_share = 0.30` of `unit_build_cost`. Each whole unit of `repair_progress` restores one building from `derelicts` to `buildings`. Once all derelicts of type `b` are restored, any leftover points flow into `build_progress`.
     - Otherwise, points advance `build_progress` by `cp / unit_build_cost`. Each whole unit brings a new building online (`buildings += 1`).
   - **Derelict decay:** Unrepaired derelicts decay at the building type's normal `depreciation` rate (`derelict_decay += derelicts × depreciation`). Each whole unit permanently removes a derelict building (`derelicts -= 1`). When `derelicts == 0`, `derelict_decay = 0` and `repair_progress = 0`.
   - **Money conservation:** All construction spending (maintenance, repair, and new builds) buys `construction_points` on the local market through the existing investment channel, so `money_check` holds identically.

### Data / parameters
- `data/buildings.yaml`: `unit_capacity` per building type (tuned for ~50–200 operational buildings per type in major regions in 2026).
- `data/params.yaml` (under `investment` or `buildings`): `repair_cost_share: 0.30`.
- `data/tech.yaml`: `production_capacity_exp: 0.09` (modest positive exponent tuned on the baseline 2026–2050 run).

### Indicators / API / dashboard
- **Indicators (`data/metrics.yaml`):**
  - `buildings.<type>`: operational building count (per region and world total).
  - `buildings_derelict.<type>`: derelict building count.
  - `buildings_progress.<type>`: fractional construction progress toward the next building.
  - Existing `capacity.<type>` remains recorded (effective capacity `buildings × unit_capacity × building_efficiency`) for chart and report continuity.
- **API:**
  - `GET /api/state/regions/{region}`: each entry in `industries` includes `buildings`, `under_construction` (`build_progress`), `derelicts`, `repair_progress`, `unit_capacity`, `building_efficiency`, and `maintenance_fill` (`0–1`), alongside existing capacity, utilization, throughput, jobs, and outputs.
  - `GET /api/state/map`: each region includes `buildings` (and `derelicts`) per type for the world Buildings view.
- **Dashboard:**
  - **New `Buildings` tab** placed right after `Pops` (`Overview` · `Pops` · `Buildings` · `Industry` · `Charts` · `Markets` · `Budget` · `Policy` · `Events`).
  - *Region selected:* Displays each building type's operational count, under-construction progress bar, derelict count (and repair progress when active), maintenance warning if under-maintained, capacity, tech efficiency / throughput, utilization, jobs, margin, and factory output mix.
  - *World selected:* Regional breakdown by building type showing operational counts, under construction, and derelicts across all regions (including housing).
  - **`Industry` tab** ([industry-and-trade-view.md](industry-and-trade-view.md)): Keeps the output treemap and trade treemaps (exports/imports), removing the duplicated building cards (idle robot bodies are in the `Goods` tab, [spec stockpiling](stockpiling.md)).
  - Map overlay chips are unchanged.

### Saves
- Persist `buildings`, `build_progress`, `derelicts`, `wear`, `repair_progress`, and `derelict_decay` in save state.
- Legacy saves without these fields migrate on load by converting `cap / unit_capacity` into `buildings = floor(...)` and `build_progress = frac(...)`, with `derelicts = wear = repair_progress = derelict_decay = 0`.

## Invariants
- **Non-negative integers:** `buildings` and `derelicts` are always non-negative integers; `wear` and `derelict_decay` stay in `[0, 1)`; `build_progress` and `repair_progress` are non-negative.
- **Discrete completion:** capacity only increases in whole-building steps (plus continuous `building_efficiency` growth) when `build_progress` or `repair_progress` crosses an integer threshold.
- **Maintenance conservation:** when construction points clear (`F == 1`) and owners fund full maintenance, `wear` stays 0 and no buildings become derelict.
- **Repair cheaper than building:** restoring a derelict costs `repair_cost_share` (30%) of `unit_build_cost` and takes priority over new construction for the same building type.
- **Money conservation & saves:** `money_check` stays within tolerance every week; mid-run save/reload resumes identically; legacy saves load cleanly.
- **Baseline stability:** default 2026–2050 run remains well-calibrated with no new run-report check failures; all local-good sectors start with at least 1 operational building in every region.

## Open questions
- Future follow-up: sub-regional placement (countries/states/cities) and building-level events/modifiers once regions are subdivided.
