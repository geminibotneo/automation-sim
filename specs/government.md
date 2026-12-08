# Government

**Status:** live
**Date:** 2026-12-08

## Why
Each region's government taxes, delivers public services, pays transfers, funds R&D, and manages its budget. Tax rates and spending settings are independent levers; public services and transfers are defined in real terms so inflation or deflation cannot silently gut or explode them; and deficits are financed by interest-bearing debt with hard limits while surpluses recycle instead of draining money from the economy.

## How it works

### Model
1. **Revenue.**
   - **Income tax** ([`income_tax`](../playing/levers.md#income_tax)) on workers' wages and owners' profits.
   - **Automation tax** ([`automation_tax`](../playing/levers.md#automation_tax)) on machine earnings before they reach owners:
     - *robots:* owners factor `(1 − automation_tax.robots)` into deployment and new-robot ROI;
     - *agents:* taxed by the **work region**, so deployment, placement, and growth use `v × (1 − automation_tax.agents[work region])` and the work region collects the revenue.
2. **Real public services.** `public_spending = 1` buys each region's 2026 real units per person of `services` (60%) and `health_care` (40%), scaled by current population (during pre-2026 settle-in, public spending balances the budget after transfers). Delivered goods are shared **equally per person** (owners included) and count toward needs before households shop; unused excess is lost.
3. **Indexed transfers and wage floor.** `unemployment_benefit`, `basic_income`, and `minimum_wage` are each a share of the region's **2026 average wage × consumer prices (2026 = 1)**, keeping their real purchasing power as prices and current wages move. Public R&D (`rd_funding`) feeds the region's [research](research.md).
4. **Budget, debt, and settlement.**
   - One budget per region: tax receipts by tax; expense lines for public services, public R&D, unemployment benefits, basic income, and bond interest. `primary balance = revenue − non-interest spending`; `overall balance` includes interest. Borrowing and principal repayments are financing flows.
   - **Debt** is interest-bearing bonds held by the region's owners. New issuance is capped by (a) owner cash above a liquidity buffer and (b) a ceiling on `debt / trailing annual nominal GDP` (computed before the tick; existing debt is carried if the ceiling falls, with new issuance paused).
   - **Weekly settlement:** trial orders clear first. Interest and arrears are paid first; if funds fall short, the four primary spending lines scale by a common factor and the market clears again (bounded retries; if infeasible, zero primary outlays that week). Requested settings are preserved, actual outlays are shown, and unpaid interest accrues as arrears.
   - **Surpluses:** treasury cash above a working buffer repays principal first, then is lent to the region's owners as interest-bearing **reserve loans** within a cash-flow limit. Excess stays in the treasury.
   - `fiscal.enabled: false` restores the legacy signed-cash account.
5. **Regional central-bank liquidity.** Each week, regional central banks adjust owners' cash in proportion to `log(cpi0 / cpi)` and weekly nominal GDP (capped at `cb_max_weekly_rate`), preventing real growth from causing runaway deflation. Tightening never pulls owner cash below its liquidity buffer. Net issuance is tracked in `cb_money` so `money_check` remains exact.

### Data / parameters
- `data/levers.yaml`: `income_tax`, `automation_tax`, `public_spending`, `unemployment_benefit`, `basic_income`, `minimum_wage`, `rd_funding`.
- `data/params.yaml`, `fiscal`: `enabled`, bond rate (3%/yr), debt ceiling (15% of trailing annual GDP), owner liquidity buffer, treasury buffer, reserve loan rate/repayment/cap, `cb_speed`, `cb_max_weekly_rate`.

### Indicators / API / dashboard
- `public_provision_per_person`, `public_share_of_needs`, plus budget receipts, outlays, primary/overall balance, interest/arrears, debt, headroom, treasury cash, and reserve loans in `/api/metrics`.
- **Pop pages:** in-kind public services income line; goods rows separate provided vs. bought.
- **Budget view** (per region and world): requested vs. actual outlays, receipts by tax, balances, debt/headroom, treasury cash, reserve loans, and any financing shortfall reason. World ratios are computed from summed regional amounts.

### Saves
- Saves missing 2026 CPI or real public provision take them from first-week CPI and `prov_pp`.
- Positive legacy government cash moves into the treasury; negative cash becomes interest-free legacy debt on a separate creditor ledger that counts toward the debt ceiling and receives principal repayments.

## Invariants
- **Independence:** changing `basic_income` does not crowd out requested real public services or change tax rates; changing `automation_tax` changes revenue without altering requested spending (`tests/test_fiscal.py`).
- **Automation tax bites:** `automation_tax` reduces robot deployment; raising `automation_tax.agents` in one region steers agents to other regions while the work region collects the tax.
- **Real indexation:** doubling prices doubles the minimum wage; raising prices 50% while average wages fall 50% leaves real benefit purchasing power unchanged (`tests/test_sim.py`).
- **Accounting and limits:** budgets reconcile per region every week; debt and reserve-loan flows reconcile against both parties; treasury cash stays nonnegative and borrowing stays within liquidity and debt-ceiling limits even under falling GDP, arrears, or extreme basic income; `money_check` stays near zero (`tests/test_fiscal.py`).
- **Price stability:** in the default run, 2050 CPI stays within `[0.5, 3.0]` (2026 = 1).
- **Save compatibility:** legacy cash/debt saves load cleanly and new saves resume identically.

## Open questions
- Should treasury surpluses keep going to owners as reserve loans by default, given who receives the cash and who bears loan losses?
- Should public services remain equal per person, or be weighted toward lower-income households?
