# Worker pops and labor

**Status:** live
**Date:** 2026-12-08

## Why
Worker pops and the kinds of work they sell are defined in data rather than hardcoded, so adding a new occupation (like `researchers`, or future roles) requires minimal code changes. Wages adjust to labor demand and partly track consumer prices, with a real minimum wage floor so automation shows up as unemployment rather than collapsing wages to zero.

## How it works

### Model
1. **Data-driven worker pops.** `data/pops.yaml` defines an ordered list of worker pops. Each worker pop sells one unique kind of work (`knowledge_workers → knowledge_work`, `manual_workers → manual_work`, `researchers → research_work`). Owners (capitalists) remain a separate non-working pop.
2. **Mental vs. physical work.** Each kind of work is tagged `mental` (local humans, or **agents** from any region) or `physical` (local humans, or **robots** in that region).
3. **Machine allocation.** Agents choose the `(region, mental work)` pair with the highest after-tax earnings (subject to weekly movement cap `agent_move_per_week`); robots choose among physical works in their own region. Machines move freely between kinds of work they are capable of without retraining.
4. **Per-work capability.** Machine tech level `T` sets a general logistic curve; each kind of work scales its midpoint by `difficulty`:
   ```
   φ[work] = φ_max / (1 + exp(−k · (ln T − ln(phi_half · difficulty[work]))))
   ```
   Output per machine (`q`), compute, and energy remain per machine. Where agents from multiple owners work on the same kind of work in a region, the most capable sets `φ`.
5. **Wages and price pass-through.** Each week, wages move with labor-market tightness plus `wages.price_link × ΔCPI/CPI` (default `0.7`), floored at the indexed minimum wage (`minimum_wage × 2026 regional average wage × CPI`, [government](government.md)).
6. **Retraining by destination.** Each worker pop has an entry rate `retrain_in`. Jobless workers from any pop move into pops that have open jobs their own jobless cannot fill, at each destination's `retrain_in` (scaled by `retraining_subsidy`), split proportionally across unfilled openings. Savings and age mix move with retraining workers.
7. **Living standard.** Regional living standard scales from one named pop's 2026 output per worker (`living_standard_pop: manual_workers`, ÷ 850).
8. **Labor shortage threshold.** A labor fill counts as short only below `1 − 1e-9` to avoid floating-point rounding knife-edges locking goods shortages in as labor shortages.

### Data / parameters
- `data/pops.yaml`: `workers` map (`work`, `kind`, `share`, `output_per_worker`, `difficulty`, `retrain_in`) and `living_standard_pop`. Every worker pop must have matching entries in `households.savings`, `income_tax`, and `needs.class_multiplier` (missing entries fail at load).
- `data/goods.yaml`: every `work` named in `workers` is a labor good.
- `data/params.yaml`: `wages.price_link`, `labor.agent_move_per_week`, `investment.rd_work_share`.

### Indicators / API / dashboard
- Generic dotted indicators generated over `workers`: `workers.<pop>`, `employment_rate.<pop>`, `wage.<work>`, `wage_index.<work>`, `labor_fill.<work>`, `machine_share.<work>`, `capability.<work>` (plus general `capability.agents`, `capability.robots`), and `research_bill.mental` / `research_bill.physical`.
- Region and map APIs expose worker pops and labor entries generically so the dashboard, charts, and run report build from the list.

### Saves
- Pop arrays map by pop name on load; legacy indicator names (e.g. `knowledge_workers`, `wage_knowledge`, `agent_work_share`) are renamed automatically; missing per-work agent placements initialize from per-region placements.

## Invariants
- **Data-only extensibility:** adding a new worker pop solely in config runs cleanly with conserved money and people, machine participation, and generated indicators (`tests/test_worker_pops.py`).
- **Difficulty curve:** a work with `difficulty < 1` has a higher `φ` at the same `T`.
- **Retraining:** jobless workers move only into pops with unfilled openings, at each destination's `retrain_in`.
- **Save compatibility:** saves from before the generic pop list load and continue under the dotted indicator names.
