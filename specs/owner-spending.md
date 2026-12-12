# Owner spending, saving and giving

**Status:** live
**Date:** 2026-12-12

## Why
Owners consumed a fixed 30% of their income however rich they got, and 2% of their cash pile was drawn every week, about a third of it into consumption. All owner money therefore came back as spending sooner or later. With profits growing 11× in North America by 2044, owners' consumption grew with them and hid the demand problem of a laissez-faire automated economy: workers' spending collapsed while owners' spending kept production running.

Real households spend more as they get richer, but more slowly than their income grows (consumption rises with about the 0.7 power of lifetime income in US data, Straub 2019). Owners now satiate the same way. What they don't spend or invest stays as idle cash, except a share they give away, so a shortfall of demand shows up as money piling up rather than being hidden.

## How it works

### Model
Tick phase: the budgets step of the week (`World.step`), from the settle-in on. Each week, per region:

1. **Owners' spending satiates.** Their consumption budget is
   ```
   C = c0 · (y / y0) ^ η · cpi · owners,   at most their smoothed net income
   ```
   `y` is owners' smoothed net income per owner in real terms (deflated by the region's consumer prices, `cpi`); `y0` is its 2026 value (set at calibration). `c0 = owner_consumption / (owner_consumption + owner_investment) · y0` is their 2026 spending per owner: the old steady state (30% of income plus the consumption share of the cash draw), so the 2026 start is unchanged. `η = owner_luxury_eta` (0.7). It applies to their whole consumption; their needs are a small part of it, and spending is shared over needs, comfort and luxury as for everyone (spec [consumer-goods](consumer-goods.md)).
2. **Cash only backs investment.** Investment money is `owner_investment` (65%) of smoothed net income plus the investment share of the weekly draw on cash (`owner_balance_draw` × cash × 65/95), used as in spec [owner-investment](owner-investment.md). The consumption share of the draw is no longer spent: cash never funds consumption.
3. **Surplus and giving.** `surplus = max(net income − consumption − investment, research and restocking spent, 0)`: what owners would add to their cash this week. They give `owner_giving_share` (0.10) of it away; the rest is added to cash. Money that reaches owners' cash in other ways (bond repayments and interest, the central bank's liquidity, spec [government](government.md)) is not surplus.
4. **Gifts are paid like basic income in the owners' region:** split over worker pops by working-age people, and within each pop over households with and without a job, as the `basic_income` lever pays. They are private money: no tax, not in the government budget.
5. **Calibration.** In 2026 owners spend what they earn by construction, so the surplus and giving start near zero. Today's charity is already in the 2026 data as services and health care demand.

### Data / parameters
- `data/params.yaml` `households`: `owner_luxury_eta: 0.7`, `owner_giving_share: 0.10`; `owner_consumption` now only sets owners' 2026 spending; `owner_balance_draw` only funds investment.
- **Start-of-game scenarios** (`scenarios` in `data/params.yaml`): named overrides of params, chosen when a game starts (`sim.run --scenario`, `POST /api/new {seed, scenario}`, the *Owners* choice in the dashboard's New game menu) and fixed for the game: `owners_hoard` (η 0, giving 0), `insatiable_owners` (η 1), `benevolent_owners` (giving 1). They are not levers: they are assumptions about behaviour. `Config(scenario=...)` applies them.

### Indicators / API / dashboard
- `owner_spending`, `owner_surplus`, `philanthropy` (bn/week), `owner_cash` (bn) and `owner_cash_to_gdp` (weeks of GDP, the headline measure of the demand gap).
- Pops view: workers' income lists *Philanthropy (owners' gifts)* next to basic income.
- `clock_info` reports the game's `scenario`; the map view lists the scenarios for the New game menu.

## Invariants
- At the 2026 start (`y = y0`) owners spend what they spent before this spec.
- Owners' consumption never exceeds their smoothed net income and is never funded from cash.
- Philanthropy is exactly `owner_giving_share` × surplus every week; money is conserved (`tests/test_owner_spending.py`).
- Scenarios only override their params; an unknown scenario is refused.

## Open questions
- **Where gifts go:** basic income for now; later free services (hospitals, schools), other regions, or foundations that hold wealth.
- **Gifts out of cash windfalls.** In the baseline, North American owners' surplus is zero after the early 2030s: they invest from their cash, while the central bank's liquidity against deflation lands in their cash and piles up (35 weeks of GDP by 2050). Giving a share of the change in cash, not of the surplus, would pass part of that money on.
- **What owners' cash does long term:** the planned household-wealth spec gives savings somewhere to go (shares, homes), which may replace idle cash.
- **A small base of giving in 2026** if early-game philanthropy should be visible.
