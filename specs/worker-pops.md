# Worker pops and labor

**Status:** live
**Date:** 2026-12-10

## Why
Worker pops and the kinds of work they sell are defined in data rather than hardcoded, so adding a new occupation (like `researchers`, or future roles) requires minimal code changes. Wages adjust to labor demand and partly track consumer prices, with a real minimum wage floor so automation shows up as unemployment rather than collapsing wages to zero.

## How it works

### Model
1. **Data-driven worker pops.** `data/pops.yaml` defines an ordered list of worker pops. Each worker pop sells one unique kind of work (`knowledge_workers → knowledge_work`, `manual_workers → manual_work`, `researchers → research_work`). Owners (capitalists) remain a separate non-working pop.
2. **Mental vs. physical work.** Each kind of work is tagged `mental` (local humans, or **agents** from any region) or `physical` (local humans, or **robots** in that region).
3. **Machine allocation.** Agents choose the `(region, mental work)` pair with the highest after-tax earnings; robots choose among physical works in their own region, best-paid first. Machines move freely between kinds of work they are capable of without retraining. Machines switch gradually by the one rule of [gig-labor-market](gig-labor-market.md) (`s` = `switching.sensitivity`):
   - margin `m = earnings after automation tax / running cost − 1`;
   - while the best work with room has `m > 0`, `min(s × m, 1)` of the idle machines enter service; at work with `m < 0`, `min(s × −m, 1)` of the machines in service leave it; machines left without work leave service at once;
   - machines in service work up to the `φ × work` limit; their work goes first and humans share the rest;
   - an agent moves to a better placement at `min(s × (better / current − 1), 1)` a week (movers that find no room go back).
4. **Idle machines.**
   - **Agents** are added gradually: owners add up to `agents.growth_max` (2%) a week while there is profitable work nobody does. Agents left without work after placement are **idle**: a reserve owners keep and pay for in full (compute and energy), ready to work again as soon as work returns. While there are idle agents, the fleet shrinks by at most `agents.idle_trim_max` (1%) a week.
   - **Robots** are bodies, capital bought with `robot_bodies` that wears out at `robots.retire_rate` a week. Only robots in service pay running costs (compute, energy, machines); an idle body is switched off and costs nothing. Every body lives in commercial storage ([stockpiling](stockpiling.md)); robots without room wear at `robots.unhoused_wear`. Idle bodies are capital, not a pop.
   - The 2026 calibration assumes every machine works; the first weeks settle the difference.
5. **Per-work capability.** Machine tech level `T` sets a general logistic curve; each kind of work scales its midpoint by `difficulty`:
   ```
   φ[work] = φ_max / (1 + exp(−k · (ln T − ln(phi_half · difficulty[work]))))
   ```
   Output per machine (`q`), compute, and energy remain per machine. Where agents from multiple owners work on the same kind of work in a region, the most capable sets `φ`.
6. **Wages and price pass-through.** Work is priced like any good: each week, wages move with `(planned work − supply) / supply`, where supply is the machines' work plus the roster hours the unwilling share doesn't withhold ([underemployment](underemployment.md)), plus `wages.price_link × ΔCPI/CPI` (default `0.7`), floored at the indexed minimum wage (`minimum_wage × 2026 regional average wage × CPI`, [government](government.md)).
7. **Retraining by income gap.** Each roster pays `income = worked share × full-week wage after tax + idle share × benefit`. People looking for work (idle roster time in full-time people, and people off the roster who aren't between jobs) move from pop `a` to pop `b` at `looking[a] × min(s × gap, 1) × retrain_in[b] × (1 + retrain_subsidy_boost × retraining_subsidy)`, with `gap = max(income[b] / income[a] / r − 1, 0)`. Movers join `b`'s roster with their savings, age mix and pantries.
   - `r = max(premium[b] / premium[a], 1)`, with each pop's 2026 full-week wage after tax as its premium: moving up the pay ladder needs more than the 2026 premium, moving down any gain. This **stands in for the cost of training** until a household-wealth spec prices education; without it, idle manual workers flood the small, better-paid pops (South Asia's research roster doubled in six months).
8. **Living standard.** Regional living standard scales from one named pop's 2026 output per worker (`living_standard_pop: manual_workers`, ÷ 850).
9. **Labor shortage threshold.** A labor fill counts as short only below `1 − 1e-9` to avoid floating-point rounding knife-edges locking goods shortages in as labor shortages.

### Data / parameters
- `data/pops.yaml`: `workers` map (`work`, `kind`, `share`, `output_per_worker`, `difficulty`, `retrain_in`) and `living_standard_pop`. Every worker pop must have matching entries in `households.savings`, `income_tax`, and `needs.class_multiplier` (missing entries fail at load).
- `data/goods.yaml`: every `work` named in `workers` is a labor good.
- `data/params.yaml`: `wages.price_link`, `switching.sensitivity`, `labor.retrain_subsidy_boost`, `investment.rd_work_share`.
- `data/tech.yaml`: `agents.growth_max`, `agents.idle_trim_max`, `robots.retire_rate`, `robots.unhoused_wear`.

### Indicators / API / dashboard
- Generic dotted indicators generated over `workers`: `workers.<pop>`, `employment_rate.<pop>`, `wage.<work>`, `wage_index.<work>`, `labor_fill.<work>`, `machine_share.<work>`, `capability.<work>` (plus general `capability.agents`, `capability.robots`), and `research_bill.mental` / `research_bill.physical`.
- Region and map APIs expose worker pops and labor entries generically so the dashboard, charts, and run report build from the list.
- **Machine pops by role.** The Pops tab and `/api/state/pops` show machines as one pop per worker pop they stand in for, named by kind: `agentic_<pop>` for mental work (*Agentic knowledge workers*, *Agentic researchers*) and `robotic_<pop>` for physical work (*Robotic manual workers*), counted where their owners live, with their earnings and automation tax for that work. Roles are a view of the week's placement, not separate stocks (machines still switch work freely, rule 3).
  - An agent role pop holds the agents doing that work and the **idle agents that last did it**, with the share at work (`machine_working_share.<pop>`), like a human pop's employment rate. Agents a role lost since last week are idle in that role first; other idle agents (new ones, or more than the roles lost) are spread by the working shares. The agent role pops add up to all agents.
  - A robot role pop holds the robots at work on that work.
  - Indicators `machines.<pop>` give each pop's size history. Saves from before these indicators show one *Agents* and one *Robots* pop until the next simulated week.
- **Robot bodies as capital.** Idle robot bodies (`robots_idle`) are listed under the Pops tab's machines as a muted line, not a pop, and in the Goods tab as owners' stock of `robot_bodies` ([spec stockpiling](stockpiling.md)): bodies held, at work and idle. `robots` counts all bodies and `robots_deployed` those at work.
- **Pops treemap** sizes every tile by its true share, with no minimum tile size; pops under 0.5% of the population get no tile, so the map has no slivers. The list below it shows every pop.

### Saves
- Robots in service and each pop's 2026 premium are saved; older saves start robots in service from the robots at work and take premiums from 2026 wages.
- Pop arrays map by pop name on load; legacy indicator names (e.g. `knowledge_workers`, `wage_knowledge`, `agent_work_share`) are renamed automatically; missing per-work agent placements initialize from per-region placements.

## Invariants
- **Running costs:** every agent pays running costs, idle ones included; of the robots, only those at work do (`tests/test_sim.py::test_idle_robots_cost_nothing`).
- **Role pops add up:** agent role pops to all agents, robot role pops to the robots at work; idle agents stay in the role they lost (`test_machine_pops_by_role`, `test_idle_agents_keep_their_role`).
- **Data-only extensibility:** adding a new worker pop solely in config runs cleanly with conserved money and people, machine participation, and generated indicators (`tests/test_worker_pops.py`).
- **Difficulty curve:** a work with `difficulty < 1` has a higher `φ` at the same `T`.
- **Retraining:** jobless workers move only into pops with unfilled openings, at each destination's `retrain_in`.
- **Save compatibility:** saves from before the generic pop list load and continue under the dotted indicator names.
