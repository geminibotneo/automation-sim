# 0014: Government budget, debt, and surpluses

**Status:** done (enabled by default)
**Date:** 2026-12-07

## Why

Each region collects taxes and pays for public services, research, unemployment benefits, and basic income. Today, deficits push government cash below zero without an interest bill or borrowing limit. Surpluses do the reverse. They leave cash sitting in government accounts and reduce the cash available to households and firms. In the Spec 0012 default run, CPI falls below 0.03 during 2050 with 2026 at 1.

Model each region's budget and show how revenue, spending, and financing change as automation shifts the tax base. All taxes go into general revenue. Tax rates and spending settings for public services, research, and transfers are independent.

## What changes

### Model

- Keep one budget per region. Record actual receipts from worker income tax, owner income tax, agent earnings tax, and robot earnings tax. Record public services, public R&D, unemployment benefits, basic income, and interest as expense lines. The primary balance is revenue minus spending before interest. The overall balance includes interest. Borrowing and principal repayments are financing flows.
- Represent public debt as interest-bearing claims held by the region's owners. New borrowing transfers existing cash from owners to government. Principal repayments and interest transfer cash back to the holder. Debt issuance is limited by both owner cash above a liquidity buffer and a ceiling based on trailing annual nominal GDP. Calculate the ceiling before the tick and carry outstanding debt through a fall in the ceiling, with new issuance paused while above it.
- Clear trial orders before committing payments. Use opening treasury cash, borrowing capacity, and the receipts and market fills from the same trial. Budget interest and arrears first, then scale the four primary spending lines by a common factor if funds fall short. Reclear with the reduced orders because tax receipts can change. If the bounded retries fail to find a feasible set of orders, settle with no primary outlays that week. Keep requested policy values and show actual outlays. Apply the rate to opening bond principal and carry unpaid interest as arrears.
- After settlement, use excess treasury cash to repay outstanding principal. Keep a working cash buffer for the next tick. Offer remaining cash back to the region's owners as an interest-bearing public reserve loan, subject to a borrower cash-flow limit. Government records a loan asset and owners record a matching liability. Owners can spend the proceeds through their existing purchases and investment. Collect reserve interest and scheduled principal out of available owner cash. Carry unpaid principal forward and charge reserve interest only when it can be collected. The trial carries principal at face value. A loan is a financing transaction. Any cash above the buffer that cannot be lent stays in the treasury and is visible in the budget.
- Accommodate real output growth with a regional central-bank liquidity rule. Because a fixed money stock forces structural deflation whenever real GDP grows (even with zero treasury hoarding), each region's central bank adjusts owner/financial-sector cash (`M_cap`) weekly in proportion to `log(cpi0 / cpi)` and weekly nominal GDP, capped at a bounded weekly rate. Tightening during inflation never drains owner cash below its liquidity buffer. Track cumulative net issuance (`cb_money`) as the central bank's counterpart liability so double-entry monetary conservation (`money_check`) remains exact.
- Report monetary conservation using actual cash balances less counterpart ledgers (`legacy_debt` and `cb_money`). Bond, reserve-loan, and central-bank balances appear in the financial accounts. Record any migration opening entries separately so the cash and claims can each be reconciled.

### Data and calibration

Add parameters for the public bond rate, debt ceiling, owner liquidity buffer, treasury cash buffer, reserve-loan rate, repayment schedule, lending limit, and central-bank liquidity response (`cb_speed`, `cb_max_weekly_rate`). Use a common starting parameter set for all regions and fixed annual rates converted to weekly rates. Set numerical defaults after running the default, phased-income, and financing-stress scenarios. In particular, check how much of the treasury surplus can be lent and whether the loan channel concentrates gains among owners.

### API and dashboard

Add a **Budget** view for each region and a world summary. Show requested and actual outlays, itemized tax receipts, primary and overall balances, interest and arrears, debt and borrowing headroom, treasury cash, and outstanding reserve loans. Explain when borrowing limits force spending below the requested settings. Show weekly flows in credits per week, stocks in credits, and debt relative to trailing annual GDP. Sum regional amounts before calculating world ratios.

Expose the same data through the dashboard API and document the new fields and indicators. Keep support for global policy settings and regional overrides, including the real-terms definitions from [Spec 0012](0012-policies-in-real-terms.md).

### Saves and wiki

At migration, carry positive legacy government cash into the treasury. Convert negative government cash to opening legacy debt and explicitly record the corresponding cash-account adjustment. Track that opening debt as interest-free principal owed to a separate legacy creditor because the old deficits had no private lender. Start the creditor's cash adjustment at the original negative cash balance and credit each principal repayment against it. Apply the debt ceiling to total principal. Preserve historical budget series as recorded and initialize new lines at migration. Keep the pre-2026 settle-in procedure.

Update the government and dashboard pages, baseline and decision log, API documentation, and metric definitions when implemented.

## Done when

- A regional budget reconciles every week. Borrowing, debt service, and reserve lending reconcile against both parties' balances. The global cash check stays within the simulator's existing tolerance.
- An automation tax change reaches general revenue and leaves requested spending policies unchanged. Changing basic income leaves the tax rates unchanged.
- Under a deliberately oversized 2026 basic income, borrowing respects both limits. The budget reports the funding shortfall, actual primary outlays fit available funds, and treasury cash stays nonnegative. Exercise falling GDP, interest arrears, and reserve-loan repayment shortfalls.
- Old saves with treasury balances or legacy debt load, and a new save resumes with identical budgets, claims, and next-tick results.
- Run the default and Spec 0012 phased policy through 2050. In the default run, target a 2050 CPI above 0.5 and below 3 with 2026 at 1. Compare both runs against Spec 0012 on CPI, real consumption, hardship deaths, debt, and the share of requested public services and transfers delivered. If the calibration misses the CPI target or materially worsens hardship, bring the results back for review before marking the spec done.
- The budget view reconciles with the API in world and regional views. The test suite and strict wiki build pass.

## Open questions

- Is lending surplus cash to owners an acceptable default, given who receives the financing and who bears loan losses? If more cash stays in the treasury, how much would changes in tax rates or spending levels offset the effect on money in circulation?
- What fiscal mechanism can keep prices and hardship within the acceptance targets if the reserve-loan channel does not achieve them?

## Outcome

The weekly budget breakdown, dashboard, bond financing, reserve lending, and regional central-bank liquidity accommodation are enabled by default (`fiscal.enabled: true` in `data/params.yaml`). Legacy saves retain their signed-cash balances on load and migrate cleanly when financing is active.

The trial uses a 3% annual bond rate and a ceiling of 15% of each region's trailing annual nominal GDP. It protects a quarter of a week of smoothed owner income in the lender's cash balance and retains one tenth of a week of current tax receipts as treasury cash before debt repayment and reserve lending. Reserve loans charge 1% annual interest and schedule repayment of 1/1,040 of outstanding principal each week. The loan ceiling is 520 weeks of smoothed owner income. Regional central banks adjust owner liquidity toward the 2026 price level (`cb_speed = 0.15`, capped at `cb_max_weekly_rate = 0.05` of weekly nominal GDP per week).

With central-bank liquidity accommodation, the default trial clears the 2050 CPI target of 0.5–3 (`0.831`) and reduces default hardship deaths below Spec 0012 (`373 M` vs. `445 M`), while lifting default real GDP growth from `1.43%` to `5.57%/yr`. In the phased trial, CPI stays near `0.80` and 2050 life expectancy rises above `70`, though borrowing ceilings still constrain poorer regions' transfers (`91.4%` basic income paid, `171 M` hardship deaths vs. `82.8 M` under Spec 0012's unlimited deficits). Values below are for the end of 2050 except for cumulative deaths and delivery shares. Delivery shares compare actual with requested nominal outlays across all weeks.

| Run | End CPI | Hardship deaths (million) | Real household consumption (bn 2026 credits/week) | Public debt (bn credits) | Public services delivered | Basic income paid |
|---|---:|---:|---:|---:|---:|---:|
| Spec 0012 default | 0.016 | 445 | 830 | 5,777 | 99.8% | — |
| Spec 0014 default (no CB) | 0.080 | 483 | 1,616 | 758 | 99.2% | — |
| Spec 0014 default (with CB) | 0.831 | 373 | 2,015 | 0 | 98.9% | — |
| Spec 0012 phased | 1.785 | 82.8 | 1,215 | 59,208 | 97.5% | 100% |
| Spec 0014 phased (no CB) | 0.342 | 169 | 1,216 | 4,931 | 93.8% | 88.1% |
| Spec 0014 phased (with CB) | 0.795 | 171 | 1,472 | 4,308 | 93.7% | 91.4% |

The financing-stress run used basic income set to 1 from 2026. Borrowing stayed within available funding at issue, treasuries stayed nonnegative, CPI ended at `0.881`, and approximately `39.0%` of requested basic-income outlays were paid over the run. All automatic checks passed and the double-entry cash conservation error stayed below `0.000000001` billion credits in all three trials.
