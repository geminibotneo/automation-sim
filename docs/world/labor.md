# Labor, wages and jobs

## Who does the work
Every production line needs some kinds of work (today knowledge work and manual work, see [Buildings](buildings.md)); research buys research work (from researchers and agents) and knowledge work for support staff ([spec research](../specs/research.md)). Each kind of work is sold by one [worker pop](pops.md#worker-pops-are-a-list) and is **mental** or **physical**. Each week:

### Machines
- **Agents are owned by a region and work worldwide.** Each region's agents carry its [agent technology](technology.md#machines-carry-their-owners-technology), and each goes where it earns most **after the work region's automation tax**: agents do mental work, and an agent picks a region and a kind of mental work, earning `q_agent[owner] · output_per_worker[region, work] · wage[region, work] · (1 − automation_tax.agents[region])` and costs its compute and energy ([spec government](../specs/government.md)). In a region where agents from several owners work, agents can do at most the share of the work the most capable of them can do.
- **Agents stay where they work.** Each week at most 3% of an owner's agents in a region move elsewhere (about half within six months); the rest stay as long as they are profitable there and the work is there, and agents beyond the work are freed. New and freed agents go where they earn most after tax. Before, every agent was placed afresh several times a week, and a region where agents earned least could lose all of them for a week. The 3% is `agent_move_per_week` in `data/tech.yaml`.
- **Robots** do physical work in their owners' region (the best-paid physical work first), earn after `automation_tax.robots`, and cost compute, energy and machines.
- **Deployment ramp:** machines are fully deployed once they earn 20% more than their running cost, partly between 0 and 20%, and not at all below. So machines don't all switch on or off at once ([decision 11](../design/decisions.md)). The 20% is `deploy_ramp` in `data/tech.yaml`.
- In each region machines can do at most a share **φ** (their *capability*) of each kind of work demanded. φ grows with [technology](technology.md), depends on how hard the work is for machines, and reaches 100%.

### Humans
- **Employed humans fill the rest**, up to what the people currently employed can do. Hiring and layoffs happen at the end of the week (below), so employment follows demand with a lag.
- If labor is short, output falls to what the available labor allows ([Buildings](buildings.md#how-much-gets-produced)). The `labor_fill.<work>` indicators show the share of the planned work that got done; the dashboard warns when it drops below 95%.

## Wages
Each region has a knowledge wage and a manual wage. They move with the labor market and partly with consumer prices ([spec worker-pops](../specs/worker-pops.md)):

```
w ← w · (1 + 0.02 · clip((D − supply) / supply, −0.3, +0.3) + price_link · ΔCPI / CPI)
```

where **D is the planned labor demand**: the work needed for the output that goods allow, before any labor shortage cuts it (the same figure that sets open jobs, below). So a shortage raises wages instead of hiding itself: measured on the cut-back output, the work needed always looked covered ([decision 24](../design/decisions.md)). **Supply = employed humans + machine labor + jobless workers above the region's 2026 unemployment rate**. Counting the extra jobless is **wage competition**: people who lost their job compete for the remaining ones and push wages down ([decision 9](../design/decisions.md)). The weight of the jobless is `wages.unemployed_pressure` and the price pass-through share is `wages.price_link` (0.7) in `data/params.yaml`.

The wage indices (`wage_index.<work>`) compare wages with 2026.

## Minimum wage
Wages never fall below `minimum_wage × the region's 2026 average wage × consumer prices (2026 = 1)` (the [`minimum_wage` lever](../playing/levers.md#minimum_wage), default 0.3; [spec government](../specs/government.md)). Below the floor, jobless people stay jobless instead of undercutting machines, so automation shows up as **unemployment**. Only jobless people willing to work at the current wage push it down: when the benefit pays more, the same share that would quit holds back. Without a floor, humans were rehired at a few percent of the 2026 wage, cheaper than robots, and automation showed up as a wage collapse instead ([decision 15](../design/decisions.md)).

## Hiring, layoffs and retraining
At the end of each week, per worker pop:

Employment is at will on both sides ([spec underemployment](../specs/underemployment.md)):

- **Jobs kept:** firms keep jobs for the work humans did, averaged over about 4 weeks (never below this week's work). Work that falls short of the employed's time is **idle time**, paid by the [unemployment benefit](../playing/levers.md#unemployment_benefit) (`underemployment.<pop>`).
- **Layoffs:** employed people beyond the jobs kept are let go the same week. A one-week dip becomes idle time; a lasting fall becomes layoffs.
- **Quitting:** when the benefit pays more than a full week's wage after tax, the share of the employed equal to the benefit's lead quits each week (`quits.<pop>`).
- **Hiring:** 20% a week of open jobs, filled from the pop's own jobless, slowed by the benefit's lead the same way. Jobs are open only where every employed person was busy (a labor shortage); they are counted at the output goods allow (ignoring the labor shortage itself), so a labor shortage leads to hiring instead of a permanent cut ([decision 13](../design/decisions.md)).
- **Retraining:** jobless people move into another worker pop when it has open jobs it can't fill from its own jobless (slowed by that pop's benefit lead), at that pop's entry rate `retrain_in`: 0.3% a week into knowledge work, 2% into manual work, 0.05% into research ([spec research](../specs/research.md)). With more than two pops, each pop's jobless and each pop's open jobs are shared out in proportion ([spec worker-pops](../specs/worker-pops.md)). The [`retraining_subsidy`](../playing/levers.md#retraining_subsidy) lever speeds this up to four times. Their savings and age mix move with them. Only humans retrain: machines move between the kinds of work they can do.

Layoff, hiring, staffing and quitting parameters are in `data/params.yaml` under `labor`; entry rates in `data/pops.yaml`.
