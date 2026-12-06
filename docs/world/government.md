# Government

Each region has a government with its own cash and its own [lever](../playing/levers.md) values (the global value unless the region has an override).

## Revenue
- **Income tax** on workers' wages and on owners' profit ([`income_tax`](../playing/levers.md#income_tax)).
- **Automation tax** on agents' and robots' earnings ([`automation_tax`](../playing/levers.md#automation_tax)).

## Spending
- **Transfers:** unemployment benefit per jobless worker (lever × the region's current average wage) and basic income.
- **R&D funding:** lever × revenue.
- **Public services:** purchases of services (60%) and health care (40%):

    ```
    public purchases = public_spending × the region's 2026 share of revenue × revenue
    ```

    The 2026 share (83–92%, per region) is what was left after transfers and R&D in 2026, so the default (1) balances the budget at the start. After that, transfers and R&D **don't** reduce public services; if they grow, the government runs a deficit ([decision 22](../design/decisions.md)). During the settle-in before 2026 the old rule (what's left after transfers) applies.

The plan uses smoothed revenue, so spending doesn't jump with every week's numbers.

## Public services reach people
What the government receives each week is **shared out equally per person** in the region (owners included) the following week. It counts toward each person's needs before they shop: someone who receives 40 credits of health care only buys the rest of their health care need. Provision beyond a person's need is lost. In 2026 public services meet about 40% of people's basic and everyday needs. Indicators: `public_provision_per_person`, `public_share_of_needs` ([decision 23](../design/decisions.md)).

## Balance and debt
Revenue minus spending changes the government's cash. Negative cash is **debt**; `debt_to_gdp` compares it with a year's GDP. Governments can run deficits without limit: there are no interest rates or bond markets yet.
