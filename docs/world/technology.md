# Technology

There are three technology tracks, defined in `data/tech.yaml`. **Each region has its own level T** on each track; all start at 1 in 2026 ([spec research](../specs/research.md)). The [technology reference page](../reference/technology.md) has every parameter and a table of the curves.

```
ΔT_r = rate · (RD_r / RD_ref)^α · T_r^β · (1 − T_r / T_max)  +  spill · (T_frontier − T_r)       per week
```

- **RD_r** is the research the region bought this week for the track: knowledge work and compute, paid by its owners' R&D budget plus its government's [`rd_funding`](../playing/levers.md#rd_funding). How much is spent, and how it is split over the tracks, is decided by the owners ([below](#who-pays-for-research)).
- **RD_ref** is the 2026 research of the region that bought the most (East Asia, where knowledge work is cheapest), so the 2026 leader advances at the speed the whole world used to. Others advance more slowly, in proportion to their research (α = 0.5: four times the research, twice the speed).
- **Spillover:** regions behind the leader (`T_frontier`, the highest level) close 20% of the gap a year (`spillover_per_year`).
- `T^β` makes progress build on itself; `(1 − T/T_max)` slows it near the ceiling.
- Agents can do the work research buys, which feeds back into agent technology.

## Who pays for research
Owners spend on research according to the costs it could cut ([decision 25](../design/decisions.md)). Each region tracks three **bills** (smoothed, at planned output):

| Bill | Research it pulls |
|---|---|
| all mental work needed × its wages (whether humans or agents do it) | agent |
| all physical work needed × its wages | robot |
| producers' spending on goods inputs | production |

```
research budget = max( 2026 budget × Σ_track  base share × (bill / 2026 bill),   6% × investment )
```

The base shares are 40/30/30, so in 2026 every region spends 6% of its investment on research, split 40/30/30. Afterwards owners always spend at least that 6%, so research grows with their profits ([spec research](../specs/research.md)); when the bills grow faster than their investment, research grows faster too. It is kept below 30% of investment. In the baseline the 6% floor almost always decides; only Africa (up to 9%) and Latin America go above it for a while. Each track gets `base share × bill / 2026 bill`, normalized: when manual work gets expensive, research moves towards robots.

## Machines carry their owners' technology
- A region's **agents** have its agent technology (output per agent, compute per agent, capability) and still work wherever in the world they earn most ([Labor](labor.md#machines)).
- **Robots** and **production recipes** use their own region's levels.

| Track | Drives | Main curves |
|---|---|---|
| **agent** | agents | output per agent `q = q0 · T^q_exp`; compute per agent `compute0 · T^compute_exp`; capability φ |
| **robot** | robots | output per robot `q = q0 · T^q_exp`; compute per robot; body cost `body_cost0 · T^body_cost_exp`; capability φ |
| **production** | all recipes | every non-labor input × `T^production_input_exp` |

## Capability φ
φ is the share of a kind of work machines **can** do: agents for mental work (from their agent technology), robots for physical work (from their robot technology):

```
φ[work] = φ_max / (1 + exp(−k · (ln T − ln(T_half · difficulty[work]))))
```

Each kind of work has a `difficulty` in `data/pops.yaml` ([spec worker-pops](../specs/worker-pops.md)): 1 is the machine's general curve (`capability.agents`, `capability.robots`), below 1 machines can do the work earlier. Knowledge and manual work both have difficulty 1.

Both reach **100%**: there is no permanent "humans only" share ([decision 10](../design/decisions.md)).

## When machines catch up (baseline run)
In the leading region (East Asia):

- **Agent capability passes 96% in late 2034** (North America and Europe a few months later, the poorer regions in 2036–2037). By 2050 one agent does the work of 7–8 knowledge workers.
- **Robot capability passes 95% in mid-2037** (the poorer regions 2039–2040). By 2050 one robot does about 1.8 manual workers' work.

These dates come from the baseline run and move with policy, because research follows the economy.
