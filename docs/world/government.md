# Government

Each region has a government with its own cash and its own [lever](../playing/levers.md) values (the global value unless the region has an override).

## Revenue
- **Income tax** on workers' wages and on owners' profit ([`income_tax`](../playing/levers.md#income_tax)).
- **Automation tax** on agents' and robots' earnings ([`automation_tax`](../playing/levers.md#automation_tax)).

## Spending, in order
1. **Transfers:** unemployment benefit per jobless worker (lever × the region's current average wage) and basic income.
2. **R&D funding:** lever × revenue.
3. **Public spending:** purchases of services (60%) and health care (40%), lever × the revenue left after transfers and R&D. The default, 1, is a balanced budget ([decision 7](../design/decisions.md)).

The plan uses smoothed revenue, so spending doesn't jump with every week's numbers.

## Balance and debt
Revenue minus spending changes the government's cash. Negative cash is **debt**; `debt_to_gdp` compares it with a year's GDP. Governments can run deficits without limit: there are no interest rates or bond markets yet.
