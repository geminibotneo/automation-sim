# Levers

Levers are the player's only controls. They are defined in `data/levers.yaml`; the dashboard's Policy tab, the API and the rules text are all generated from that file. Exact ranges and defaults are on the [generated levers page](../reference/levers.md).

- Each lever has a **global value** and optional **per-region overrides**. An override wins for its region; removing it (value `null` in the API) falls back to the global value.
- Some levers have **keys**, one value per pop: `income_tax` per human pop, `automation_tax` for agents and robots.
- Changes take effect at the **next week** and are written to the action log.

## The levers

### `income_tax`
Tax on the income of each human pop: wages and benefits for workers, **profit** for owners (capitalists). It is the government's main revenue at the start.

### `automation_tax`
Tax on what agents and robots earn, taken **before** the earnings reach their owners. Agents work wherever they earn most, but their earnings are shared out to the regions that own them (in proportion to how many agents each region owns), and the tax is paid there. A high automation tax makes machines less profitable to deploy, so it also slows automation at the margin (see the [deployment ramp](../world/labor.md#machines)).

### `unemployment_benefit`
A weekly benefit for each jobless worker, as a share of the region's **current** average wage. When automation pushes wages down, benefits fall with them. ([Open question 4](../design/open-questions.md) asks whether it should be tied to the 2026 wage instead.)

### `minimum_wage`
The lowest wage anyone may be paid, as a share of the region's **2026** average wage. Wages never fall below it. Below the floor, jobless people stay jobless instead of undercutting machines, so automation shows up as **unemployment** rather than as a wage collapse. Set it to 0 to see the other outcome. See [Labor, wages and jobs](../world/labor.md#minimum-wage).

### `basic_income`
A weekly payment to every person in the worker pops, as a share of the region's average wage, times participation (so it is roughly per worker, spread over households). It is paid whether or not people have a job.

### `rd_funding`
Government research spending, as a share of tax revenue. It adds to the owners' own R&D **in its own region**, is split over the [technology](../world/technology.md) tracks like the owners' research, and reaches other regions only through spillover.

### `public_spending`
Public services and health care (60% services, 40% health care), bought from tax revenue and **delivered to everyone per person**, where they count toward people's needs. **1 = the same share of revenue as the region spent in 2026** (83–92%). Transfers and R&D don't reduce it, so a basic income or rising benefits run a deficit instead; debt has no cost yet. See [Government](../world/government.md).

### `retraining_subsidy`
Speeds up retraining: jobless workers switching between knowledge and manual work when the other kind has open jobs (0 = normal speed, 1 = four times as fast; the factor is `1 + retrain_subsidy_boost × lever`, with the boost in `data/params.yaml`). See [retraining](../world/labor.md#hiring-layoffs-and-retraining).

## How the budget fits together
Revenue (income tax + automation tax) pays for transfers (benefits and basic income), R&D funding and public services. Public services are a fixed share of revenue, so when transfers grow the government runs a deficit; negative cash is debt. See [Government](../world/government.md).
