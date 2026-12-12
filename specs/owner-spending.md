# Owner spending, saving and giving

**Status:** draft
**Date:** 2026-12-12

## Why
Owners consumed a fixed 30% of their income however rich they got, and 2% of their cash pile was drawn every week, about a third of it into consumption. All owner money therefore came back as spending sooner or later. With profits growing 11× in North America by 2044, owners' consumption grew with them and hid the demand problem of a laissez-faire automated economy: workers' spending collapsed while owners' spending kept production running.

Real households spend more as they get richer, but more slowly than their income grows (consumption rises with about the 0.7 power of lifetime income in US data, Straub 2019). Owners now satiate the same way. What they don't spend or invest stays as idle cash, except a share they give away, so a shortfall of demand shows up as money piling up rather than being hidden.

## How it works

### Model
Tick phase: the budgets step of the week (`World.step`, where `owner_consumption` and `owner_balance_draw` are applied today), from 2026. Each week, per region:

1. **Needs first.** Owners buy their basic and everyday needs as today (3× the basket, spec [consumer-goods](consumer-goods.md)); these are fixed quantities.
2. **Luxury budget follows income with satiation:**
   ```
   luxury[r] = luxury0[r] · (y[r] / y0[r]) ^ η
   ```
   `y` is owners' smoothed net income per owner; `y0` and `luxury0` are the 2026 values (2026 luxury spending is set by the calibrated budget, `owner_consumption` × income minus needs). `η = owner_luxury_eta` (0.7). Owners' consumption budget = needs + luxury, never more than income + cash.
3. **Investment** as in spec [owner-investment](owner-investment.md): `owner_investment` of income funds research, maintenance and the capacity gaps demand creates. **Cash only backs investment:** when income falls short of what the investment plan wants, owners draw on cash for it. Cash is never drawn into consumption (`owner_balance_draw` is used only for investment).
4. **Surplus and giving.** `surplus = income − consumption − investment spent` (≥ 0). Owners give `owner_giving_share` (0.10) of it away; the rest is added to cash.
5. **Donations are paid as basic income in the owners' region:** per working-age person of every worker pop, the same way the `basic_income` lever pays (households with and without a job alike). They are private money: no tax, not in the government budget.
6. **Calibration.** In 2026 owners spend what they earn by construction, so the surplus and giving start near zero. Today's charity is already in the 2026 data as services and health care demand.

### Data / parameters
- `data/params.yaml` `households`: `owner_luxury_eta: 0.7`, `owner_giving_share: 0.10`; `owner_consumption` now only sets 2026 luxury spending.
- **Start-of-game scenarios:** `owner_luxury_eta` and `owner_giving_share` can be overridden when a game starts (a new `scenario` field on `POST /api/new` and a new `--scenario` flag on `sim.run`), with presets *"Owners hoard"* (η 0, giving 0), *default* (0.7, 0.10), *"Owners never tire of luxury"* (η 1) and *"Benevolent owners"* (giving 1). They are not levers: they are assumptions about behaviour, fixed for the game.

### Indicators / API / dashboard
- `owner_luxury_spending`, `owner_cash`, `owner_surplus`, `philanthropy` (bn/week, per region and world); `philanthropy_per_person`.
- Budget view: philanthropy shown next to public basic income, marked as private.
- `owner_cash` relative to GDP is the headline measure of the demand gap.

## Invariants
- In the first week of 2026 (`y = y0`) owners' consumption equals the calibrated budget, so the 2026 start is unchanged.
- Owners' luxury spending never exceeds `luxury0 · (y/y0)^η`; owners' consumption is never funded from cash.
- Money is conserved: surplus = giving + change in cash (the money-conservation test still holds).
- `owner_giving_share = 0` pays no donations; `1` adds nothing to cash from the surplus.

## Open questions
- **Where donations go:** basic income for now; later free services (hospitals, schools), other regions, or foundations that hold wealth.
- **What owners' cash does long term:** the planned household-wealth spec gives savings somewhere to go (shares, homes), which may replace idle cash.
- **A small base of giving in 2026** if early-game philanthropy should be visible.
