# Technology

There are three technology tracks, defined in `data/tech.yaml`. **Each region has its own level T** on each track; all start at 1 in 2026 ([spec 0005](../specs/0005-research-follows-costs.md)). The [technology reference page](../reference/technology.md) has every parameter and a table of the curves.

```
ΔT_r = rate · (RD_r / RD_ref)^α · T_r^β · (1 − T_r / T_max)  +  spill · (T_frontier − T_r)       per week
```

- **RD_r** is the research the region bought this week for the track: knowledge work and compute, paid by its owners' R&D budget plus its government's [`rd_funding`](../playing/levers.md#rd_funding). How much is spent, and how it is split over the tracks, is decided by the owners ([below](#who-pays-for-research)).
- **RD_ref** is the 2026 research of the region that bought the most (East Asia, where knowledge work is cheapest), so the 2026 leader advances at the speed the whole world used to. Others advance more slowly, in proportion to their research (α = 0.5: four times the research, twice the speed).
- **Spillover:** regions behind the leader (`T_frontier`, the highest level) close 20% of the gap a year (`spillover_per_year`).
- `T^β` makes progress build on itself; `(1 − T/T_max)` slows it near the ceiling.
- Agents can do R&D work too, which feeds back into agent technology.

## Who pays for research
Owners spend on research according to the costs it could cut ([decision 25](../design/decisions.md)). Each region tracks three **bills** (smoothed, at planned output):

| Bill | Research it pulls |
|---|---|
| all knowledge work needed × the knowledge wage (whether humans or agents do it) | agent |
| all manual work needed × the manual wage | robot |
| producers' spending on goods inputs | production |

```
research budget = 2026 budget × Σ_track  base share × (bill / 2026 bill)
```

The base shares are 40/30/30, so in 2026 every region spends 6% of its investment on research, split 40/30/30. Afterwards research grows with the bills, not with owners' income, and is kept between 1% and 30% of investment. Each track gets `base share × bill / 2026 bill`, normalized: when manual work gets expensive, research moves towards robots.

## Machines carry their owners' technology
- A region's **agents** have its agent technology (output per agent, compute per agent, capability) and still work wherever in the world they earn most ([Labor](labor.md#machines)).
- **Robots** and **production recipes** use their own region's levels.

| Track | Drives | Main curves |
|---|---|---|
| **agent** | agents | output per agent `q = q0 · T^q_exp`; compute per agent `compute0 · T^compute_exp`; capability φ |
| **robot** | robots | output per robot `q = q0 · T^q_exp`; compute per robot; body cost `body_cost0 · T^body_cost_exp`; capability φ |
| **production** | all recipes | every non-labor input × `T^production_input_exp` |

## Capability φ
φ is the share of knowledge (or manual) work machines **can** do:

```
φ = φ_max / (1 + exp(−k · (ln T − ln T_half)))
```

Both reach **100%**: there is no permanent "humans only" share ([decision 10](../design/decisions.md)).

## When machines catch up (baseline run)
In the leading region (East Asia):

- **Agent capability passes 96% around 2036** (North America and Europe a few months later, the poorer regions around 2038). By 2050 one agent does the work of 6–7 knowledge workers.
- **Robot capability passes 95% around 2039** (the poorer regions 2041–2042). By 2050 one robot does about 1.7 manual workers' work.

These dates come from the baseline run and move with policy, because research follows the economy.
