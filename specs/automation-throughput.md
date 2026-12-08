# Automation throughput

**Status:** live
**Date:** 2026-12-08

## Why
Without throughput scaling, automation only replaces human labor slots while each building's output stays capped at `cap × util × mix`, limiting real GDP growth to physical building construction. Allowing automated upstream lines to run harder (e.g. 24/7 robotic operation and faster automated buildout) enables sustained 10%+ annual real GDP growth once automation scales up, without adding hidden redistribution—preserving the gameplay tension between an owner-led boom and policy-driven shared prosperity.

## How it works

### Model
1. **Per-line throughput ceiling.** Each output line in `data/buildings.yaml` has a `throughput_max` (default `1.0`). The six upstream input and capital lines (`energy`, `raw_materials`, `chips`, `compute`, `machines`, `construction_points`) are set to **`1.5`**. Other lines stay at `1.0` (a factory's `machines` line scales independently of its consumer goods lines).
2. **Weekly productivity factor.** Each week, for each output line:
   ```
   productivity = 1 + (throughput_max − 1) × automation
   ```
   where `automation` is the prior week's regional labor-weighted automation share for that line. Zero automation gives `1.0`.
3. **Where `productivity` applies:**
   - **Planned output:** `Q0 = cap × util × mix × productivity`. Each extra unit of output still requires its full labor and material recipe, and market clearing still determines actual output and sales.
   - **Investment ROI:** scales margin per unit of capacity by `productivity`.
   - **Competitive margin benchmark:** utilization and factory output-mix use `mrel_ref = mrel0 / productivity` (a building producing `P×` as much per unit of capacity needs `1/P` the unit margin to earn its normal return on capital; leaving `mrel0` unscaled falsely throttles automated lines).
4. **Budget interaction:** no automatic government surplus rebate; surpluses follow the standard [government](government.md) rules.

### Data / parameters
- `data/buildings.yaml`: `throughput_max` per output line (`1.5` for the six upstream lines, `1.0` default).

### Indicators / API / dashboard
- Industry API and dashboard show effective throughput per unit of capacity alongside installed capacity so players can distinguish new construction from automation-driven throughput gains.

### Saves
- Prior-week automation shares are persisted so saving and reloading mid-run produces identical next-tick results.

## Invariants
- **Targeted scaling:** throughput scales with prior-week automation, applies only to lines with `throughput_max > 1`, remains bounded by labor and material inputs, and keeps utilization and factory `machines` mix centered at `mrel_ref = mrel0 / productivity` without throttling (`tests/test_throughput.py`).
- **Accounting and saves:** `money_check` and mid-run save/load continuation stay exact.
- **Growth without runaway instability:** the default `1.5×` calibration sustains 10%+ annual real GDP growth once automation scales while keeping CPI readable and triggering no automatic run-report check flags.
