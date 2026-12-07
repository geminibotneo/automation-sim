# Government: taxes, public services, budget and debt

**Status:** done (enabled by default, `fiscal.enabled: true`)
**Date:** 2026-12-07

## Why
Each region's government taxes and spends. Four things went wrong while it was a simple cash account:

- **Nobody received what the government bought.** Public services and health care counted toward nobody's needs; they disappeared, while the government competed with households for the same goods.
- **Public spending was tied to revenue.** First as a share of what was left after transfers (so a basic income of 0.3 cut public purchases from 316 to 1 bn credits a week and doubled unemployment), then as a share of all revenue (so ~90% of every new automation-tax credit went into extra services nobody needed, instead of freeing money for transfers).
- **The automation tax didn't touch automation.** It was taken from owners' profit but never entered a robot's return or deployment, so it cut the building of farms and power plants as much as robots; and agents were taxed in their owner's home region, not where they worked.
- **Deficits cost nothing and surpluses drained money.** Deficits pushed government cash below zero with no interest or limit; unspent surpluses sat in government accounts, so as real output grew prices fell towards 0.03 of 2026 by 2050.

Decided: public services are delivered to people, in real terms per person; the automation tax is a tax on automation, collected where machines work; all taxes go into general revenue, and tax rates and spending settings are independent levers; deficits are financed by interest-bearing debt with limits.

## What changes

### Revenue
- **Income tax** on workers' wages and owners' profit ([`income_tax`](../playing/levers.md#income_tax)).
- **Automation tax** ([`automation_tax`](../playing/levers.md#automation_tax)) on agents' and robots' earnings, before they reach their owners:
    - **robots:** owners count `(1 − automation_tax.robots)` when deciding how many robots to deploy and in new-robot returns;
    - **agents:** taxed by the **work region**. Deployment, placement and growth use the after-tax value `v × (1 − automation_tax.agents[work region])`, so regions compete on the rate, and the work region's government collects the tax.

### Spending
- **Public services in real terms:** `public_spending = 1` buys each region's 2026 real units per person of `services` (60%) and `health_care` (40%), scaled by current population. During the settle-in before 2026 public spending balances the budget after transfers.
- **Public services reach people:** what the government receives is shared **equally per person** (owners included) and counts toward needs before people shop. Provision beyond a person's need for that good is lost. In 2026 public services meet about 40% of basic and everyday needs.
- **Transfers** (unemployment benefit, basic income) follow prices ([indexation](indexation.md)). **R&D funding** goes to the region's [research](research.md).

### Budget, debt and money
- **One budget per region**, with actual receipts per tax and expense lines for public services, public R&D, unemployment benefits, basic income and interest. Primary balance = revenue − spending before interest; the overall balance includes interest. Borrowing and principal repayments are financing flows.
- **Debt** is interest-bearing bonds held by the region's owners: borrowing moves existing cash from owners to the government. New issuance is limited by owner cash above a liquidity buffer and by a ceiling on debt / trailing annual nominal GDP (computed before the tick; outstanding debt is carried through a fall in the ceiling, with new issuance paused).
- **Settling a week:** trial orders are cleared first. Interest and arrears are paid first; if funds fall short, the four primary spending lines are scaled by a common factor and the market is cleared again. If the bounded retries find no feasible orders, no primary outlays are made that week. Requested policy values are kept and actual outlays are shown; unpaid interest becomes arrears.
- **Surpluses:** after settlement, treasury cash above a working buffer repays principal, then is lent to the region's owners as interest-bearing **reserve loans**, within a cash-flow limit. Cash that can't be lent stays in the treasury and shows in the budget.
- **Regional central banks** adjust owners' cash weekly in proportion to `log(cpi0 / cpi)` and weekly nominal GDP, capped at a weekly rate, so real growth doesn't force deflation; tightening never takes owner cash below its liquidity buffer. Net issuance is tracked in `cb_money` so `money_check` stays exact.
- `fiscal.enabled: false` restores the legacy signed-cash balance.

### Data and parameters
- `data/levers.yaml`: `public_spending` ("1 = each region's 2026 real services and health care per person"), `automation_tax` (agents taxed where they work).
- `data/params.yaml`, `fiscal`: 3% annual bond rate; debt ceiling 15% of trailing annual GDP; owner liquidity buffer a quarter of a week of smoothed owner income; treasury buffer a tenth of a week of tax receipts; reserve loans at 1% a year, repaid 1/1,040 of principal a week, up to 520 weeks of smoothed owner income; `cb_speed: 0.15`, `cb_max_weekly_rate: 0.05`.

### Indicators, API and dashboard
- `public_provision_per_person`, `public_share_of_needs`, and the budget lines, debt and reserve loans in `/api/metrics`.
- Pop pages: a "public services (in kind)" income line; goods rows show provided and bought separately.
- A **Budget** view per region and for the world: requested and actual outlays, tax receipts by tax, primary and overall balance, interest and arrears, debt and borrowing headroom, treasury cash, reserve loans, and why spending fell short of the settings. World ratios are computed from summed regional amounts.

### Saves
- Saves without 2026 CPI or real public provision per person take them from the save's first-week CPI and its `prov_pp`.
- Positive legacy government cash goes into the treasury. Negative cash becomes interest-free legacy debt owed to a separate creditor ledger, which records the offsetting cash adjustment and receives principal repayments; it counts toward the debt ceiling.

## Done when
- **2026 starts as before** within 2%; wellbeing at the start may rise because public services count.
- **Basic income doesn't crowd out public services (test):** requested real public services per person are unchanged by basic income.
- **The automation tax slows automation (test):** with `automation_tax` 0.5 there are fewer robots in 2050 than in the baseline.
- **Regional agent tax (test):** raising `automation_tax.agents` in one region steers agents to lower-tax regions, the work region collects the tax, and `money_check` stays near zero.
- **The budget reconciles (tests):** every week, per region; borrowing, debt service and reserve lending reconcile against both parties; an oversized basic income keeps borrowing within both limits, actual outlays within funds and treasury cash nonnegative, including falling GDP, interest arrears and loan repayment shortfalls.
- **Taxes and spending are independent (test):** a change in the automation tax reaches revenue without changing requested spending; a change in basic income leaves tax rates alone.
- **Saves (test):** old saves with treasury balances or legacy debt load; a new save resumes with identical budgets and claims.
- **Default run:** 2050 CPI between 0.5 and 3 (2026 = 1).

## Open questions
- Is lending surpluses to owners an acceptable default, given who receives the money and who bears loan losses?
- Who should receive public services: equally per person (now), or more to people with less income?

## Outcome
Measured before [automation throughput](automation-throughput.md) was added; with it, the default game ends 2050 at CPI 0.60 with 347 M deaths from hardship.

- **Default game:** 2050 CPI 0.83, real GDP growth 5.6% a year (1.4% when surpluses drained money), 373 M deaths from hardship (445 M before the budget rules), no public debt by 2050, 99% of requested public services delivered.
- **Phased policy** (`automation_tax` 0.5 and `unemployment_benefit` 0.6 from 2026, `basic_income` 0.15 in 2035 → 0.30 in 2042): CPI about 0.8, life expectancy above 70, but the borrowing ceiling limits poorer regions: 91% of requested basic income is paid, 171 M deaths from hardship (83 M with unlimited free deficits).
- **Financing stress** (basic income 1 from 2026): borrowing stays within funds, treasuries stay nonnegative, CPI ends at 0.88, about 39% of requested basic income is paid. Cash is conserved to below 1e−9 bn credits.
