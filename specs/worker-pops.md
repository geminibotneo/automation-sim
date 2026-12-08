# Worker pops: a list in data, not code

**Status:** approved (2026-12-08)
**Date:** 2026-12-08

## Why
The pop record is already generic on the dashboard and in `/api/state/pops`, and needs, households, going-without and age groups already loop over pops. The economics don't: the code knows exactly two worker pops and two kinds of work (`CAP, KW, MW = 0, 1, 2` in `sim/config.py`), and about 110 lines of `sim/world.py` write the same formula twice, once for knowledge work and once for manual work (labor supply, wages, hiring, retraining, household incomes, indicators). `data/pops.yaml` has one column per pop (`knowledge_share`, `prod_knowledge`, `prod_manual`) instead of one entry per pop.

More pops are planned: researchers next ([spec researchers](researchers.md)), later perhaps entertainers, lawyers, soldiers. Each one done by hand would add another copy of every formula. Decided 2026-12-08: make worker pops generic first, as a refactor that **changes no behaviour**, so a new pop becomes mostly data.

## What changes

### Model
1. **Worker pops are a list.** Each worker pop sells exactly one kind of work, which no other pop sells. Today: `knowledge_workers → knowledge_work`, `manual_workers → manual_work`. Owners (capitalists) stay a separate pop in code: they sell no work, aren't hired and don't retrain.
2. **Each kind of work is mental or physical.** This one attribute decides which machines can do it:
    - **mental:** local humans, or **agents** from any region (agents are owned regionally and work worldwide, as now);
    - **physical:** local humans, or **robots** in that region.
3. **Agents choose a region and a kind of work.** Each agent goes where it earns most after the work region's automation tax, over all region × mental-work pairs; robots choose among physical work in their region. Agents stay put as now (`agent_move_per_week` applies to the pair). Machines don't retrain: they can move between kinds of work they're capable of.
4. **Capability per kind of work.** The machine's tech level T sets a general curve, as now; each kind of work has a `difficulty` that scales its midpoint:

    ```
    φ[work] = φ_max / (1 + exp(−k · (ln T − ln(phi_half · difficulty[work]))))
    ```

    `difficulty` 1 is the machine's general curve. Knowledge and manual work both have difficulty 1, so nothing changes. Output per machine (`q`), compute and energy stay per machine. Where agents from several owners work on a kind of work, the most capable sets its φ, as now.
5. **Wages, hiring, layoffs, wage competition, the minimum wage, benefits, household incomes and savings** run over the list with today's formulas. The research bill that pulls agent research becomes "all mental work × its wage"; the one that pulls robot research becomes "all physical work × its wage" (identical today).
6. **Retraining by destination.** Each worker pop has an entry rate `retrain_in`. Jobless people of any worker pop move into pops whose open jobs that pop can't fill from its own jobless, at the destination's rate, split by how many jobs each destination can't fill. `retraining_subsidy` scales every rate as now. Today: knowledge 0.3%/week, manual 2%/week.
7. **The living standard** follows the output per worker of one named pop (`living_standard_pop: manual_workers`, ÷ 850), as now.

### Data and parameters
`data/pops.yaml` becomes:

```yaml
pops:
  capitalist_share: [...]          # unchanged
  unemployed_share: [...]          # unchanged, per region
  participation:    [...]
  undernourished:   [...]
  agents: [...]
  robots: [...]
workers:                           # share: of the non-owner population; shares add up to 1
  knowledge_workers:
    work: knowledge_work
    kind: mental
    share: [0.38, 0.33, 0.20, 0.08, 0.15, 0.06, 0.15]
    output_per_worker: [1900, 1350, 650, 180, 420, 140, 650]
    difficulty: 1.0
    retrain_in: 0.003
  manual_workers:
    work: manual_work
    kind: physical
    share: rest
    output_per_worker: [850, 650, 300, 70, 190, 55, 260]
    difficulty: 1.0
    retrain_in: 0.02
living_standard_pop: manual_workers
```

- `labor.retrain_to_knowledge` / `retrain_to_manual` move into `retrain_in`.
- `households.savings`, `income_tax` and the needs class multipliers stay keyed by pop name; a pop missing from one is an error at load.
- `investment.rd_knowledge_share` is renamed `rd_work_share` (the share of research spending that buys work; the rest buys compute).
- Goods: every `work` named in `workers` is a labor good. `is_labor`, `KWG` and `MWG` give way to the list.

### Indicators and API: generic dotted names
Old names are renamed when a save loads; the dashboard, run report and `server/views.py` loop over the list.

| Old | New |
|---|---|
| `knowledge_workers`, `manual_workers` | `workers.<pop>` |
| `wage_knowledge`, `wage_manual` | `wage.<work>` |
| `knowledge_wage_index`, `manual_wage_index` | `wage_index.<work>` |
| `labor_fill.knowledge`, `labor_fill.manual` | `labor_fill.<work>` |
| `agent_work_share`, `robot_work_share` | `machine_share.<work>` |
| `agent_capability`, `robot_capability` | `capability.agents`, `capability.robots` (the general curve, difficulty 1), plus `capability.<work>` |
| `research_bill.knowledge`, `research_bill.manual` | `research_bill.mental`, `research_bill.physical` |
| `employment_rate.*` | unchanged (already per pop) |

### Saves
Saves keep loading: pop arrays are mapped by name, renamed history keys are renamed, and missing per-work agent placements start from the per-region placement in the save.

## Done when
- **No change in behaviour (test):** the 2026 start matches today's to rounding; the default run to 2050 matches today's headline indicators (GDP, unemployment, wages, prices, population, deaths from hardship, tech levels per region) within 0.1% each year. Any larger difference is explained before merging.
- **A third pop is data only (test):** a test config adds a mental worker pop with share > 0; the game runs, money and people are conserved, agents work in it, and its indicators appear. No code names it.
- **Retraining (test):** with two pops the flows match today's rule; with three, jobless people move only to pops with jobs they can't fill, at the destination's rate.
- **Difficulty (test):** a kind of work with difficulty < 1 has a higher φ at the same T.
- **Old saves (test):** a save from before the refactor loads and plays on, with its history under the new names.
- The wiki pages *Pops*, *Labor*, *Technology*, *Indicators*, *API* describe the list; a decision log entry explains why.

## Outcome
To be filled in after implementation.
