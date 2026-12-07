# Pops

A **pop** is a group of similar people, or of similar machines, in one region. Starting values are in `data/pops.yaml` and on the [regions reference page](../reference/regions.md). The dashboard and the API (`/api/state/pops`) show humans and machines in **one record format**, so agent pops can later get the same kinds of decisions as human pops.

| Pop | Sells | Income | Notes |
|---|---|---|---|
| **capitalists** ("owners") | — | production profits, agents' and robots' earnings, logistics income | about 1% of people; grows with its own births |
| **knowledge_workers** | knowledge work | wages if employed, unemployment benefit if not, basic income | has an **employment rate** |
| **manual_workers** | manual work | same as knowledge workers | has an **employment rate** |
| **agents** | knowledge work × q | earnings go to their owners | one unit = one running AI agent instance |
| **robots** | manual work × q | earnings go to their owners | built from robot_bodies |

## Human pops
- Each worker pop has `N` (people) and `emp` (people in households whose worker has a job). **Employment rate = emp / N.**
- **There is no separate "unemployed" pop.** Jobless people stay in their pop and get benefits instead of wages, so a pop's needs met and wellbeing reflect the mix of both ([decision 8](../design/decisions.md)).
- **But they are separate households.** A worker pop's budget is split between households with a job (wages after tax) and without (benefit), each tracked with its own smoothed income per person; both get any basic income, and savings are shared per head. Incomes are spread within each group, so the game knows what share of people can't afford their basic needs ([Who goes short](needs.md#who-goes-short), [spec going-without](../specs/going-without.md)).
- **Age groups:** each pop has children (0–19), working-age people (20–64) and retired people (65+). The population changes with births and deaths ([People](people.md), [spec population](../specs/population.md)); people move between the two worker pops by [retraining](labor.md#hiring-layoffs-and-retraining). There is no migration yet.
- **Workers per person** (per pop) = working-age share × the share of working-age people in the labor force (set so 2026's workforce is as today, the old `participation`). The rest are dependents. Benefits go to jobless workers: `(N − emp) × workers per person`.
- Each pop holds **savings**, which it spends down slowly (see [Owners' decisions](owners.md#budgets)).

## Agents and robots
- **Agents** are counted where their owners live, even when they work elsewhere. Each region's agents carry its agent technology and work wherever in the world they earn most. Owners add agents while agents pay off (see [Owners' decisions](owners.md)).
- **Robots** work in their owners' region. They are built from robot bodies bought with investment (one robot per `body_cost` credits of bodies) and 0.2% of them retire each week.
- One agent does `q_agent` of a human knowledge worker's work; one robot does `q_robot` of a manual worker's. Both grow with their owners' region's [technology](technology.md).
- Their earnings (minus the automation tax and their running costs: compute, energy and, for robots, machines) are income for their owners.
