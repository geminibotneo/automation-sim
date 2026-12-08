# Research: follows costs, grows with profits, technology is regional

**Status:** done (approved 2026-12-06)
**Date:** 2026-12-06

## Why
Research used to be fixed: owners always spent 6% of their investment on it, always split 40/30/30 between the agent, robot and production tracks, and there was one world technology level, so research paid off for everyone, not for whoever paid for it. Nothing made owners say "manual work is expensive, let's put money into robot research".

Decided 2026-12-06:
- research follows costs: expensive knowledge work pulls research towards agents, expensive manual work towards robots, expensive inputs towards production;
- it also grows with owners' profits (bills alone made research fall from 6% to 2% of investment once agents made office work cheap, while owners got richer);
- technology is **regional**: research benefits the region that pays for it first, and spills over to the others. That is also what makes research worth paying for.

Runaway growth is acceptable ("we are modelling a singularity"); if it gets out of hand it is a later fix.

## What changes

### Model
1. **The bills research could cut.** Each region tracks three bills a week, smoothed like other owner signals and counted at planned output:
    - **knowledge work:** all knowledge work needed × the knowledge wage (whether humans or agents do it);
    - **manual work:** all manual work needed × the manual wage;
    - **goods inputs:** what producers spend on goods (production technology cuts these).

2. **How much owners spend on research:**

    ```
    research budget = max( 2026 budget × Σ_track base share × (bill / 2026 bill),   6% × investment )
    ```

    *Since [spec researchers](researchers.md): the floor is each region's own 2026 share of investment, which follows R&D data (share of GDP) instead of a world 6%.*

    kept between **1% and 30%** of investment; the rest goes to buildings and robots. So owners always put at least the 2026 share of their investment into research (it grows with their profits), and more when the costs research could cut grow faster than that.

3. **Which research.** Each track gets `base share × (bill / 2026 bill)`, normalized. The base shares are 40/30/30, so 2026 is unchanged.

4. **Government research** ([`rd_funding`](../playing/levers.md#rd_funding)) is added to its own region's research and split the same way.

    *Since [spec researchers](researchers.md): research buys research work (researchers or agents) and knowledge work for support staff, not only knowledge work; the government's share is part of each region's 2026 R&D total.*

5. **Regional technology.** Each region has its own level `T` per track, all starting at 1 in 2026:

    ```
    ΔT_r = rate · (RD_r / RD_ref)^α · T_r^β · (1 − T_r / T_max)  +  spill · (T_frontier − T_r)
    ```

    - `RD_ref` is the 2026 research of the region that buys the most research units (East Asia, whose knowledge work is cheapest), so it advances at the old world speed and others more slowly (α = 0.5).
    - `T_frontier` is the highest level of any region on that track; `spill` closes 20% of the gap a year.

6. **Agents are owned regionally and work worldwide.** Each region's agents have **their owners' agent technology** (output, compute per agent, capability) and go where they earn most. Where agents from several owners work, the most capable of them sets the share of the work agents can do.

7. **Robots and production** use their own region's technology. Owners research only for their own region.

Knowledge workers work only in their own region, and their output per worker differs a lot (`output_per_worker` in `data/pops.yaml`). An agent working in a region does `q × that region's output per worker`.

### Data and parameters
- `data/tech.yaml`: `spillover_per_year: 0.2`; the track `rd_share` values are the base shares.
- `data/params.yaml`: `investment.rd_share: 0.06` (the 2026 share and the floor; since [spec researchers](researchers.md) only for old saves, the 2026 share follows `rd_gdp_share`), `rd_min: 0.01`, `rd_max: 0.30`, `rd_bill_smoothing: 0.05` (owners' view of the bills follows them over about 20 weeks).

### Indicators, API, dashboard
- `tech.*`, `capability.agents`, `capability.robots`: per region; the world value is the frontier.
- `research_share`, `research_split.*` (agent, robot, production), `research_bill.*` (knowledge, manual, inputs, against 2026).
- Overview → Technology: the region's levels next to the frontier, and its research split. World view: the frontier and the gap of the furthest region behind.

### Saves
Saves with one world level per track copy it to every region on load.

## Done when
- **2026 starts as before:** research is 6% of investment and split 40/30/30 in every region (since [spec researchers](researchers.md): each region's own 2026 share, split 40/30/30).
- **The leader's pace:** agents can do 96% of knowledge work in the leading region between 2031 and 2036.
- **Research follows costs (test):** raising Europe's `minimum_wage` to 0.9 raises the robot track's share of Europe's research within two years.
- **Spillover (test):** a region that does no research closes about 20% of its gap to the frontier in a year.
- **Floor (test):** research never falls below 6% of investment (since [spec researchers](researchers.md): the region's own 2026 share).

## Decided in review
- **Rule for the budget size:** the floor (above) beat "budget grows with √bills × √investment", which was worse on every count. In the default game the floor always binds, so the bills decide only the split; policies that raise costs (high minimum wages) can lift research above 6%.
- **The 30% cap** stays as a guard.
- **Research as a real investment choice** (comparing its expected return with buildings and robots) is not done; revisit if the floor feels too mechanical.
- **Retraining** (half of jobless office workers become manual workers within about 8 months, keeping manual wages low) is left for a separate decision.

## Outcome
Research follows the bills as intended: robot research rises when manual work is the big cost (late 2030s), agent research shrinks once agents make office work cheap, production research takes over in the 2040s. Research is above 6% only in Africa (up to 8.9%) and Latin America (up to 6.3%) for a while. Poorer regions are two to three years behind the leader. The regional results are sensitive to small rule changes ([known issues](../design/known-issues.md)); current numbers are on the [baseline](../design/baseline.md) page.
