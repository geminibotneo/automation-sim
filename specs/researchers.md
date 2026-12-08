# Researchers: research is its own work, done by its own pop

**Status:** approved (2026-12-08)
**Date:** 2026-12-08

## Why
All white-collar work is one kind of work today: research buys `knowledge_work` from the same market as office work, at the same wage, done by the same pop, and agents can do the same share of both. A main premise of AI is that cheap intelligence means a lot more research; to show that, the game first has to see research separately: who does it, what it costs, how much of it agents do, and what happens to the people who do it now.

Decided 2026-12-08:
- researchers are their own **pop** selling their own **work** (`research_work`), built on [spec worker-pops](worker-pops.md);
- 2026 numbers come from **data** (researchers per 1,000 employed), and each region's 2026 research spending follows from them;
- research is **easier for agents than office work**: the clean, checkable, intelligence-only parts of research (math, code, ML engineering) are being automated now, while office work is slower to automate. Recent signs: an AI disproved Erdős's unit distance conjecture (May 2026); AI research agents improve their own scaffolding (AIDE², September 2026);
- how much research owners buy, and the capital it needs (labs), stay as they are; they are the next spec (*research rework*, below).

## What changes

### Model
1. **A third worker pop, `researchers`**, selling `research_work` (mental). Researchers are carved out of today's knowledge workers: in 2026 the two together are as many as knowledge workers are today.
2. **Research buys research work.** The share of research spending that buys work (`rd_work_share`, 0.7) buys `research_work` instead of `knowledge_work`; the rest still buys compute. Government research (`rd_funding`) too.
3. **2026 research spending follows the researchers.** Each region's 2026 research budget = what its employed researchers earn ÷ `rd_work_share`. So the 2026 research share of investment differs by region instead of a world 6%; afterwards the rules of [spec research](research.md) apply with each region's own 2026 share as its floor (between `rd_min` and `rd_max`).
4. **Agents can do research earlier than office work:** `difficulty` for research below 1, tuned so that in the leading region agents can do 96% of research **about four years before** 96% of office work.
5. **Research is the hardest work to enter:** `retrain_in` 0.05% a week. Jobless researchers retrain into knowledge work at its usual rate.
6. **Agent research** is pulled by the bill for all mental work (office and research).

The reference for technology progress (`RD_ref`) stays "the 2026 research of the region that bought the most", which will probably become North America instead of East Asia. The leader still advances at the old world speed; others are further behind in units, and spillover matters more for them.

### Data and parameters
- `data/pops.yaml`, a `researchers` entry: `work: research_work`, `kind: mental`, `share` per region (of the non-owner population, taken out of `knowledge_workers`'s share), output per worker 1.3× the knowledge workers', `difficulty` (tuned, about 0.6), `retrain_in: 0.0005`.
- Rough shares from UNESCO / OECD researchers per 1,000 employed:

    | Region | Per 1,000 employed | `share` |
    |---|---|---|
    | North America | ~10 | 0.010 |
    | Europe | ~9 | 0.009 |
    | East Asia | ~4 | 0.004 |
    | South Asia | ~0.3 | 0.0003 |
    | Latin America | ~0.8 | 0.0008 |
    | Africa | ~0.2 | 0.0002 |
    | Middle East & N. Africa | ~1.5 | 0.0015 |

- `data/goods.yaml`: `research_work` as a labor good.
- `income_tax.researchers` 0.22, `households.savings.researchers` 0.08, needs class multiplier 1.0 (as knowledge workers).
- `investment.rd_share` (0.06) is no longer the 2026 value; it is removed, or kept only as a fallback for saves.

### Indicators, API, dashboard
All from the generic list ([spec worker-pops](worker-pops.md)): `workers.researchers`, `employment_rate.researchers`, `wage.research_work`, `wage_index.research_work`, `capability.research_work`, `machine_share.research_work`, `labor_fill.research_work`. The pop appears on the map, the pop pages and in the summary like the others.

New:
- `research_units`: research done per region per week, in 2026 units (1 = the region's 2026 research), so "how much more research" is one number.
- Overview → Technology: research units against 2026, and the share done by agents. Charts: researchers employed, research wage against office wage.

### Saves
Saves without researchers take them out of knowledge workers by the 2026 shares (people, jobs and savings), with the region's 2026 research spending as computed on load.

## Done when
- **2026 starts as before** within 2% on GDP, prices, wages, unemployment and the workforce; researchers match the data shares; research spending is researchers' wages ÷ 0.7 plus nothing else.
- **Research first (test):** with the same agent tech level, φ for research is higher than for office work; in the baseline, research passes 96% before office work in every region.
- **The dates are reported, not pinned.** Cheap research speeds up agent tech, which moves office work's date too (the feedback loop is intended). Expected range: office work at 96% in the leader between 2030 and 2034, research about four years earlier. Outside that range, the spec is revisited, not silently tuned.
- **Research grows when agents do it (baseline):** `research_units` in the leading region is well above 1 by 2035.
- **Retraining (test):** jobless knowledge workers move into research only while research has jobs its own jobless can't fill, at 0.05% a week.
- **Old saves (test):** load and play on.
- Wiki: *Pops*, *Labor*, *Technology*, *Calibration*; decision log entry; [spec research](research.md) updated where it says research buys knowledge work and that 2026 is 6% everywhere.

## Not in this spec: research rework (next)
Planned as its own spec, decided 2026-12-08:
- **Research has two inputs: intelligence and capital (labs).** Fields differ in how much capital they need: math almost none, materials science a lot. Cheap intelligence first picks the low-hanging, intelligence-only fruit; then research is held back by capital.
- **Owners invest in research by how it has paid off:** they look at each field's recent returns and extrapolate; booming fields get more money, drying ones less. This replaces the 6% floor and the bill-driven split.

Until then, one research difficulty overstates how fast experimental research is automated.

## Outcome
To be filled in after implementation.
