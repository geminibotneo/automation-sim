# 0005: Research follows costs, technology is regional

**Status:** done (approved 2026-12-06 with the proposed answers: retraining left to the gameplay chat, 30% cap kept, owners research only at home, the most capable agents set the limit)
**Date:** 2026-12-06

## Why
Research is not an owners' decision today:

- Owners always spend **6%** of their investment on R&D.
- It is always split **40% / 30% / 30%** between the agent, robot and production tracks.
- There is **one world technology level**, so research pays off for everyone, not for whoever paid for it.

So nothing makes owners say "manual work is expensive, let's put money into robot research". Building robots and choosing what factories make already respond to the market; research doesn't.

The decision (2026-12-06) is that research should follow costs:
- when knowledge work is expensive, more goes into agent research;
- when manual work is expensive, more goes into robot research;
- when demand is high and supply low (expensive inputs), more goes into production research.

Technology becomes **regional**: research benefits the region that pays for it first, and spills over to the others, closing **20% of the gap a year**. Regional technology is also what makes research worth paying for: with one world level, an owner who pays gets the same benefit as one who doesn't.

Runaway growth is acceptable ("we are modelling a singularity"); if it gets out of hand it is a later fix.

## What changes

### Model
1. **The bills research could cut.** Each region tracks three bills a week, smoothed like other owner signals and counted at planned output ([spec 0004](0004-shortages-send-signals.md)):
    - **knowledge work:** all knowledge work needed × the knowledge wage (whether humans or agents do it);
    - **manual work:** all manual work needed × the manual wage;
    - **goods inputs:** what producers spend on goods (production technology cuts these).

    A bill grows when there is more of that work or input, or when it gets more expensive.

2. **How much owners spend on research.**

    ```
    research budget = 2026 research budget × Σ_track  base share × (bill / 2026 bill)
    ```

    The base shares are today's 40/30/30. So in 2026 every region spends exactly what it spends today (6% of investment). After that, research grows with the costs it could cut, not with owners' income. It is kept between **1% and 30%** of investment; the rest goes to buildings and robots as today.

3. **Which research.** Each track gets `base share × (bill / 2026 bill)`, normalized. Expensive manual work, for example, pulls research towards robots.

4. **Government research** ([`rd_funding`](../playing/levers.md#rd_funding)) is added to its own region's research and split the same way.

5. **Regional technology.** Each region has its own level `T` per track:

    ```
    ΔT_r = rate · (RD_r / RD_ref)^α · T_r^β · (1 − T_r / T_max)  +  spill · (T_frontier − T_r)
    ```

    - `RD_r` is the research the region bought this week. `RD_ref` is the 2026 research of the region that spent most (North America), so the 2026 leader advances at today's speed and other regions more slowly, in proportion to their research (α = 0.5).
    - `T_frontier` is the highest level of any region on that track.
    - `spill` closes 20% of the gap a year (about 0.43% a week), a new parameter `spillover_per_year: 0.2` in `data/tech.yaml`.
    - All regions start at T = 1 in 2026.

6. **Agents are owned regionally and work worldwide.** Each region's agents have **their owners' agent technology**: their output per agent, compute per agent and capability. Deployment stays worldwide: each region's agents go where they earn most. In a region where agents from several owners work, agents may do at most the share of the work that the most capable of them can do.

7. **Robots and production** use their own region's technology (robots already work only at home).

Not changed: **knowledge workers already work only in their own region**, and their output per worker already differs a lot (2026: 1,900 credits a week in North America, 140 in Africa; `prod_knowledge` in `data/pops.yaml`). This reflects qualification as well as tools and prices. An agent working in a region does `q × that region's output per worker`, as today.

### Data and parameters
- `data/tech.yaml`: `spillover_per_year: 0.2`; the track `rd_share` values become the **base shares**.
- `data/params.yaml`: `investment.rd_share` (6%) stays as the 2026 calibration; new `investment.rd_min: 0.01`, `investment.rd_max: 0.30`.

### Indicators
- `tech.*`: per region; the world value is the **frontier** (the highest region).
- `agent_capability`, `robot_capability`: per region (owners' technology); world value the frontier.
- New `research_share`: research as a share of the owners' investment.
- New `research_split.*` (agent, robot, production): the share of research going to each track.
- New `research_bill.*` (knowledge, manual, inputs): the bills research could cut, against 2026.

### API and dashboard
- The new indicators appear in `/api/metrics`.
- Overview → Technology: the region's levels next to the frontier, and a bar for how its research is split. World view: the frontier and the gap of the furthest region behind.

### Saves
Old saves have one world level per track; it is copied to every region on load.

### Wiki
[Technology](../world/technology.md) (regional levels, spillover), [Owners](../world/owners.md) (research budget and split), [Pops](../world/pops.md) (agents carry their owners' technology), [Levers](../playing/levers.md) (`rd_funding` stays in its region), [Calibration](../world/calibration.md), the decision log, the baseline, known issues.

## Done when
- **2026 starts as before:** prices, wages, output and unemployment at week 0 within 2% of the current start; research is 6% of investment and split 40/30/30 in every region.
- **The leader keeps today's pace:** in the leading region, agents can do 96% of knowledge work between 2031 and 2036 (today: around 2033).
- **Research follows costs (new tests):**
    - raising Europe's `minimum_wage` to 0.9 raises the robot track's share of Europe's research within two years, compared with the baseline;
    - a region that does no research of its own closes about 20% of its gap to the frontier in a year (± 2 points).
- **Baseline:** money conserved; the new table goes on the baseline page, with the technology gap between the leader and the furthest region behind. No target for the gap: the point is to see it.
- All tests pass; the new indicators are described; the wiki builds.

## Open questions for review
1. **Retraining.** Today half of the jobless office workers become manual workers within about 8 months, which keeps manual wages low, so robot research gets little push. Proposed: leave it in this spec, and decide in the gameplay chat whether retraining should be limited (a separate spec).
2. **The 30% cap** on research as a share of investment. Proposed: keep it as a guard; raise it if it binds and the result looks too slow.
3. **Owners researching for other regions.** Owners only research for their own region (like [open question 2](../design/open-questions.md): no investing abroad). Proposed: keep.
4. **Capability where agents from several owners work:** the most capable sets the limit (proposed), or a work-weighted average.

## Outcome
Built as specified. 28 tests pass (4 new); money is conserved to about 1e−11. Saves made before this spec load: their world technology level is copied to every region, and research follows the bills from the week they are loaded.

Differences from the plan:
- **The 2026 leader is East Asia, not North America.** "The region that spent most" is measured in research units bought, and East Asia's cheaper knowledge work buys the most.
- **One more parameter:** `investment.rd_bill_smoothing: 0.05`, how fast owners' view of the bills follows the actual bills (about 20 weeks).

**Targets:**

| | result |
|---|---|
| 2026 starts as before | ✅ GDP 1,540, real GDP 1,546, unemployment 7.7%, prices 0.99, wages unchanged; research 6.0% of investment, split 40/30/30 in every region |
| The leader keeps today's pace (agents 96% between 2031 and 2036) | ✅ late 2035 (before: around 2033) |
| A minimum wage of 0.9 in Europe moves its research towards robots | ✅ (test) |
| A region without research progress closes 20% of its gap a year | ✅ (test) |
| Spec 0004's checks (no hidden shortages, wellbeing swings under 0.25 a year) | ✅ largest swing after 2040: 0.19 |

**What changed in the baseline** ([table](../design/baseline.md)):

| | spec 0004 | now |
|---|---|---|
| Agents can do 96% of knowledge work (leader) | ~2033 | ~2036 |
| Research, share of owners' investment, 2050 | 6% | 1.9% |
| Robot research, share of all research, late 2030s | 30% | 47% |
| World unemployment 2050 | 12% | 23% |
| World wellbeing 2050 | 0.80 | 0.80 |
| Real GDP 2050 (2026 prices) | 3,658 | 3,203 |

- **Research follows the bills as intended:** when manual work is the big cost (the late 2030s) robot research rises to 47%; agent research shrinks once agents make office work cheap; production research takes over in the 2040s.
- **But total research shrinks.** The knowledge bill falls by 70%, so research falls from 6% to about 2% of investment while owners' income share rises to 84%. Technology still reaches its ceilings, a few years later. Recorded as a [known issue](../design/known-issues.md) for review: should research also grow with owners' profits?
- **The regions differ.** Poorer regions are two to three years behind the leader. Robots never pay in South Asia and Africa, where wages stay below robots' running cost, so they keep their human manual workers; rich regions end with 34–65% unemployment.
