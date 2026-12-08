# Researchers: research is its own work, done by its own pop

**Status:** done (approved 2026-12-08)
**Date:** 2026-12-08

## Why
All white-collar work is one kind of work today: research buys `knowledge_work` from the same market as office work, at the same wage, done by the same pop, and agents can do the same share of both. A main premise of AI is that cheap intelligence means a lot more research; to show that, the game first has to see research separately: who does it, what it costs, how much of it agents do, and what happens to the people who do it now.

Decided 2026-12-08:
- researchers are their own **pop** selling their own **work** (`research_work`), built on [spec worker-pops](worker-pops.md);
- 2026 numbers come from **data**: researchers per 1,000 employed, and R&D spending as a share of GDP (changed while building, see decision 52 below);
- research is **easier for agents than office work**: the clean, checkable, intelligence-only parts of research (math, code, ML engineering) are being automated now, while office work is slower to automate. Recent signs: an AI disproved Erdős's unit distance conjecture (May 2026); AI research agents improve their own scaffolding (AIDE², September 2026);
- how much research owners buy, and the capital it needs (labs), stay as they are; they are the next spec (*research rework*, below).

## What changes

### Model
1. **A third worker pop, `researchers`**, selling `research_work` (mental). Researchers are carved out of today's knowledge workers: in 2026 the two together are as many as knowledge workers are today.
2. **Research buys research work.** The share of research spending that buys work (`rd_work_share`, 0.7) buys `research_work` instead of `knowledge_work`; the rest still buys compute. Government research (`rd_funding`) too.
3. **2026 research spending follows R&D data** (decided while building, 2026-12-08; it was "researchers' wages ÷ `rd_work_share`"). Each region spends its R&D share of GDP (`rd_gdp_share`). Of the 70% that buys work, the research work its researchers and research agents do is paid first; the rest buys **knowledge work (support staff: technicians, assistants)**, in each region's fixed 2026 proportion. The government pays `rd_funding` × revenue, owners the rest. So the 2026 research share of investment differs by region instead of a world 6%; afterwards the rules of [spec research](research.md) apply with each region's own 2026 share as its floor (between `rd_min` and `rd_max`).

    Why: researchers' wages ÷ 0.7 gave about half of real R&D in North America and Europe and a third to a sixth elsewhere, since R&D also pays technicians, staff and equipment; in South Asia, Latin America, Africa and the Middle East the government's default 2% of revenue alone cost more than all their researchers, so owners would have paid nothing and research wages would have jumped in 2026.
4. **Agents can do research earlier than office work:** `difficulty` for research below 1, tuned so that in the leading region agents can do 96% of research **about four years before** 96% of office work (reached: three years, see Outcome).
5. **Research is the hardest work to enter:** `retrain_in` 0.05% a week. Jobless researchers retrain into knowledge work at its usual rate.
6. **Agent research** is pulled by the bill for all mental work (office and research).

The reference for technology progress (`RD_ref`) stays "the 2026 research of the region that bought the most", which will probably become North America instead of East Asia. The leader still advances at the old world speed; others are further behind in units, and spillover matters more for them.

### Data and parameters
- `data/pops.yaml`, a `researchers` entry: `work: research_work`, `kind: mental`, `share` per region (of the non-owner population, taken out of `knowledge_workers`'s share), output per worker 1.3× the knowledge workers', `difficulty: 0.45` (tuned), `retrain_in: 0.0005`. It is listed after manual workers, so existing pop and good indices don't move.
- `data/params.yaml`: `investment.rd_work: research_work`, `rd_support_work: knowledge_work`, `rd_gdp_share` per region (rough UNESCO / OECD GERD: North America 3.4%, Europe 2.2%, East Asia 2.6%, South Asia 0.65%, Latin America 0.6%, Africa 0.4%, Middle East & North Africa 0.9%).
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
- `investment.rd_share` (0.06) is no longer the 2026 value; it is kept only to convert the research budget of old saves.

### Indicators, API, dashboard
All from the generic list ([spec worker-pops](worker-pops.md)): `workers.researchers`, `employment_rate.researchers`, `wage.research_work`, `wage_index.research_work`, `capability.research_work`, `machine_share.research_work`, `labor_fill.research_work`. The pop appears on the map, the pop pages and in the summary like the others.

New:
- `research_units`: research done per region per week, in 2026 units (1 = the region's 2026 research), so "how much more research" is one number.
- Overview → Technology: research units against 2026, and the share of research work done by agents (`research.units`, `research.by_agents` in `/api/state/overview`). Charts: research done (2026 = 1); researchers employed and the research wage appear in the existing per-pop charts.

### Saves
Saves without researchers take them out of knowledge workers by the 2026 shares (people, jobs, savings and income; per-person values and prices are copied), with each region's 2026 research share and split from a fresh calibration; the owners' 2026 research budget is rescaled from 6% to the region's own share.

## Done when
- **2026 starts as before** within 2% on GDP, prices, wages, unemployment and the workforce; researchers match the data shares; research spending is the R&D share of GDP (or at least what researchers and research agents cost), with researchers paid first.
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
- **2026 starts as before.** Compared with the code before this spec, in the first week and after a year: world GDP within 0.4%, prices within 0.2%, wages within 0.5%, world unemployment 8.2% instead of 8.1%. About 8.7 million researchers. Research spending is 35 instead of 24 bn credits a week (10% of owners' investment instead of 6%), because it now follows R&D data: owners' 2026 share is 16% in North America, 12% in East Asia, 10% in Europe, 1–3% elsewhere; the government pays 13–20% of research in rich regions and half to 70% in poorer ones. East Asia still buys the most research units, so it stays `RD_ref`.
- **Research comes first, by three years, not four.** In North America (the leader) agents can do 96% of research in late 2030 and 96% of office work in late 2033 (the code before: office work late 2034). Every region reaches research first (test). At difficulty 0.6 (the spec's guess) the lead was two years; four years would need difficulty about 0.35, with agents able to do about 45% of research already in 2026. That isn't plausible with one curve shape for all work, so 0.45 was chosen (26% in 2026). Separating them further needs a steeper or jagged curve ([open question 13](../design/open-questions.md)).
- **Research grows when agents do it.** Agents do 91% of the world's research work by 2030 and all of it by 2035. North America does 2.5× its 2026 research in 2030, 9× in 2035, about 100× in 2050; Europe and East Asia about 30× in 2050; South Asia and Africa only 1–3×, since their budgets stay small.
- **Today's researchers lose out first.** North America's researchers are 86% employed a year in (normal: 95%); by 2050 half of the world's researchers have no job and the research wage is about a third of 2026.
- **The default game changes**, within the model's sensitivity ([known issues](../design/known-issues.md)): in 2050 world unemployment 15% instead of 28%, life expectancy 65 instead of 54, deaths from hardship since 2026 255 instead of 342 million. Three tests had fixed numbers from the old baseline and were updated: the hardship-death range (now 200–600 million), the phased basic-income policy (205 million deaths against 255 in the baseline; before 186 against 342, so the policy now saves fewer lives because the baseline is better), and the agent-tax test (agents leaving a taxed North America now go to other regions in general, not always to Europe).
- **The run report** grew past 300 KB with the new pop's indicators; its limit is now 330 KB ([decision 54](../design/decisions.md)).
