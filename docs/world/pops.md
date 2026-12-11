# Pops

A **pop** is a group of similar people, or of similar machines, in one region. Starting values are in `data/pops.yaml` and on the [regions reference page](../reference/regions.md). The dashboard and the API (`/api/state/pops`) show humans and machines in **one record format**, so agent pops can later get the same kinds of decisions as human pops.

| Pop | Sells | Income | Notes |
|---|---|---|---|
| **capitalists** ("owners") | — | production profits, agents' and robots' earnings, logistics income | about 1% of people; grows with its own births |
| **knowledge_workers** | knowledge work (mental) | wages if employed, unemployment benefit if not, basic income | has an **employment rate** |
| **manual_workers** | manual work (physical) | same as knowledge workers | has an **employment rate** |
| **researchers** | research work (mental) | same as knowledge workers | about 1% of workers in rich regions, far fewer elsewhere ([spec research](../specs/research.md)) |
| **agents** | mental work × q | earnings go to their owners | one unit = one running AI agent instance |
| **robots** | physical work × q | earnings go to their owners | built from robot_bodies |

## Worker pops are a list
The worker pops are listed in `data/pops.yaml` under `workers` ([spec worker-pops](../specs/worker-pops.md)), and the code loops over that list, so a new pop is mostly data. Each worker pop sells **one kind of work**, which no other pop sells, and has:

- `kind`: **mental** work can be done by local humans or by agents from any region; **physical** work by local humans or by robots in the region. This one attribute decides which machines can do the work.
- `share` of the non-owner population and `output_per_worker` (the 2026 weekly wage) per region;
- `difficulty`: how hard the work is for machines (it shifts their capability curve, see [Technology](technology.md#capability));
- `retrain_in`: how easily people of other pops looking for work can move into it ([Labor](labor.md#rosters-quitting-and-retraining)).

Owners stay a separate pop in code: they sell no work, aren't hired and don't retrain.

| Worker pop | Work | Kind | Difficulty | `retrain_in` (a week) |
|---|---|---|---|---|
| knowledge_workers | knowledge work (office work) | mental | 1 | 0.3% |
| manual_workers | manual work | physical | 1 | 2% |
| researchers | research work | mental | 0.45 | 0.05% |

**Researchers** ([spec research](../specs/research.md)) were carved out of the knowledge workers in 2026. Their shares come from UNESCO / OECD researchers per 1,000 employed (North America 1%, Europe 0.9%, East Asia 0.4%, the Middle East & North Africa 0.15%, Latin America 0.08%, South Asia 0.03%, Africa 0.02%): about 9 million researchers. They earn 1.3 times what knowledge workers earn. Research is easier for agents than office work (difficulty 0.45, see [Technology](technology.md#capability)) and the hardest work for people to move into.

## Human pops
- Each worker pop has `N` (people) and `emp` (people in households whose worker has a job). **Employment rate = emp / N.**
- **There is no separate "unemployed" pop.** Jobless people stay in their pop and get benefits instead of wages, so a pop's needs met and wellbeing reflect the mix of both ([decision 8](../design/decisions.md)).
- **But they are separate households.** A worker pop's budget is split between households with a job (wages after tax) and without (benefit), each tracked with its own smoothed income per person; both get any basic income, and savings are shared per head. Incomes are spread within each group, so the game knows what share of people can't afford their basic needs ([Who goes short](needs.md#who-goes-short), [spec population](../specs/population.md)).
- **Age groups:** each pop has children (0–19), working-age people (20–64) and retired people (65+). The population changes with births and deaths ([People](people.md), [spec population](../specs/population.md)); people move between the worker pops by [retraining](labor.md#rosters-quitting-and-retraining). There is no migration yet.
- **Workers per person** (per pop) = working-age share × the share of working-age people in the labor force (set so 2026's workforce is as today, the old `participation`). The rest are dependents. Benefits go to jobless workers, `(N − emp) × workers per person`, and to the idle time of the employed ([spec underemployment](../specs/underemployment.md)).
- Each pop holds **savings**, which it spends down slowly (see [Owners' decisions](owners.md#budgets)).

## Agents and robots
- **Agents** are counted where their owners live, even when they work elsewhere. Each region's agents carry its agent technology and work wherever in the world they earn most. Owners add agents while agents pay off (see [Owners' decisions](owners.md)).
- **Robots** work in their owners' region. They are built from robot bodies bought with investment (one robot per `body_cost` credits of bodies) and 0.2% of them retire each week.
- One agent does `q_agent` of a human knowledge worker's work; one robot does `q_robot` of a manual worker's. Both grow with their owners' region's [technology](technology.md).
- Their earnings (minus the automation tax and their running costs: compute, energy and, for robots, machines) are income for their owners.
- The dashboard shows machines **by role**: one pop per worker pop they stand in for (*Agentic knowledge workers*, *Agentic researchers*, *Robotic manual workers*), A role is only this week's placement: agents and robots stay one stock each and switch work freely (indicators `machines.*`).
- **Idle machines.** Agents without work are a reserve their owners keep and pay for in full, ready to work again; while there are idle agents the fleet shrinks by at most 1% a week (`agents.idle_trim_max`). They stay in the role pop they last worked in, which shows the share at work. A robot out of service is a switched-off body: it costs nothing to run and doesn't wear out (`stockpiling.idle_robot_wear`). Every robot body, in service or idle, is owners' stock of robot bodies and takes commercial storage (the Goods tab); robots without room wear out faster ([spec stockpiling](../specs/stockpiling.md), [spec gig-labor-market](../specs/gig-labor-market.md)).
