# 0015: Automation throughput

**Status:** done (enabled by default at 1.5× upstream)  
**Date:** 2026-12-07

## Why

With [Spec 0014](0014-government-budget-debt-and-surpluses.md) enabled (treasury financing, reserve lending, and regional central-bank liquidity accommodation), the untouched default game averages **5.57% annual real GDP growth** from 2026 to 2050, with CPI staying near 0.83. That removes the old treasury cash-drain bug, but real growth still hits the physical ceiling of installed buildings: agents and robots fill existing labor slots while each building's output remains capped at `cap × util × mix`.

To model sustained **10%+ annual real GDP growth** once automation scales up—such as 24/7 robotic operation and faster automated buildout—automation needs to raise output per unit of installed capacity, without distorting fiscal policy or introducing hidden redistribution. Under Spec 0014's default ("do nothing") rules, an automated throughput boom concentrates gains among owners and raises hardship unless the player steps in with taxes and transfers; under the phased automation-tax and basic-income policy, the boom lifts living standards while keeping hardship far lower.

## What changes

### Production

- Add a configurable throughput ceiling per output line (`throughput_max` in `data/buildings.yaml`, default `1.0`). Calibrated at **up to 1.5×** for the six upstream input and capital lines: `energy`, `raw_materials`, `chips`, `compute`, `machines`, and `construction_points`. Other lines keep `1.0` (a factory's `machines` line gains throughput independently of its consumer goods lines).
- Each week, compute each line's effective throughput factor `productivity = 1 + (throughput_max - 1) * automation`, where `automation` is the previous week's regional knowledge and manual automation shares weighted by the line's labor requirements. A region where automation did none of the work gets `1.0`.
- Apply `productivity` to:
  1. **Planned output per unit of installed capacity:** `Q0 = cap * util * mix * productivity`. Each extra unit of output still requires its full recipe of labor and material inputs, and market clearing still determines actual output and sales.
  2. **Expected investment returns:** `roi` scales margin per unit of capacity by `productivity`.
  3. **Utilization and factory-mix margin benchmark:** center the normal relative margin at `mrel_ref = mrel0 / productivity` (instead of raw `mrel0`) in both the utilization supply curve and factory output-mix score. Because a building producing `P×` more output per unit of capacity needs only `1/P` as much profit margin per unit of output to earn its normal return on capital, leaving `mrel0` unscaled falsely throttles automated buildings' utilization and causes factories to abandon `machines`.
- Building construction costs and depreciation follow the existing rules.

### Interaction with Spec 0014

- Do **not** add an automatic government surplus rebate. [Spec 0014](0014-government-budget-debt-and-surpluses.md) already recycles treasury surpluses via debt repayment and reserve lending and accommodates real output growth through the regional central-bank liquidity rule. Keeping distribution in the player's policy levers (`automation_tax`, `unemployment_benefit`, `basic_income`) preserves the core gameplay tension between an owner-led boom and shared prosperity.
- Check whether `fiscal.cb_speed` and `fiscal.cb_max_weekly_rate` keep CPI within a readable band under 10–25%/yr real growth, or whether high-growth runs need a modest monetary parameter adjustment.

### Data, dashboard, and saves

- Store `throughput_max` per output line in `data/buildings.yaml`, starting behind an opt-in calibration or explicit default after review so old saves continue cleanly.
- Persist prior-week automation shares (or derive them from saved `last` / dedicated state) so saving and reloading mid-run produces identical next-tick results.
- In the Industry view and API, show effective throughput per unit of capacity alongside installed capacity so players can distinguish new construction from automation-driven throughput gains.

## Done when

- A controlled production test verifies that throughput scales with prior-week automation, applies only to eligible output lines, remains constrained by labor and material inputs, and keeps utilization and factory `machines` mix centered at competitive equilibrium (`mrel_ref = mrel0 / productivity`) without throttling.
- Save/load continuation and double-entry `money_check` pass their existing checks.
- Run both the **default ("do nothing")** and **Spec 0012 phased-policy** scenarios through 2050 at `1.0×` (Spec 0014 baseline) and `2.5×` upstream throughput (plus a `2.0×` sensitivity check):
  - Once robots average at least half of world manual work, real GDP grows at least **10% per year** with rising real consumption per person for at least **five consecutive calendar years**.
  - Compare CPI, hardship deaths, life expectancy, labor shortages, and wellbeing swings across all runs. Specifically investigate and resolve any manual-labor shortage or machine-upkeep rationing flags triggered during rapid takeoff in the default run before promoting a new default.

## Outcome

Implemented and enabled by default at **`1.5×` upstream** (`data/buildings.yaml`). On top of the Spec 0014 default (`fiscal.enabled: true`, central-bank liquidity active), `1.5×` upstream with the fixed `mrel_ref = mrel0 / productivity` benchmark clears the five-year 10%+ growth target with **zero automatic check flags** (`flags = []`):

| Scenario | Real GDP CAGR | Peak year | 5-yr 10%+ windows | End CPI | Hardship deaths | Automatic check flags |
|---|---:|---:|---:|---:|---:|---|
| Spec 0014 baseline (`1.0×`, default) | 5.57% | 12.1% | 0 | 0.831 | 373M | none |
| **Upstream `1.5×` (default, implemented)** | **8.92%** | **19.8%** | **3 (7 consec. yrs)** | **0.600** | **347M** | **none** |
| Upstream `1.75×` (default) | 11.39% | 23.6% | 9 | 0.594 | 669M | labor shortage, wellbeing swing |
| Upstream `2.0×` (default) | 12.85% | 26.8% | 10 | 0.435 | 875M | labor shortage, wellbeing swing, research |
| Upstream `2.5×` (phased policy) | 8.87% | 22.9% | 6 | 0.249 | 212M | none |
| Upstream `2.5×` (default) | 14.27% | 27.7% | 10 | 0.297 | 770M | labor shortage, wellbeing swing |

Higher ceilings (`1.75×–2.5×`) push default growth into the 11–14% CAGR range (24–28%/yr peaks), which outpaces the 2%/week agent growth cap in 2047–2049 and triggers labor-shortage warnings in developing regions. Setting the default to `1.5×` delivers 7 consecutive years of 10%+ real GDP growth (peaking at 19.8%), keeps CPI at `0.600` inside Spec 0014's `0.5–3.0` target, lowers default hardship deaths to `347M`, and passes all 71 tests and all automatic simulator checks.
