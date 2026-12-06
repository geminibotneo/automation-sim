# Technology

There are three global technology tracks, defined in `data/tech.yaml`. Each is a level **T** that starts at 1. The [technology reference page](../reference/technology.md) has every parameter and a table of the curves.

```
ΔT = rate · (RD / RD_2026)^α · T^β · (1 − T / T_max)       per week
```

- **RD** is the research bought this week: knowledge work and compute, paid by the owners' R&D budget plus the government's [`rd_funding`](../playing/levers.md#rd_funding). Each track gets a fixed share of it (`rd_share`).
- `T^β` makes progress build on itself; `(1 − T/T_max)` slows it near the ceiling.
- Agents can do R&D work too, which feeds back into agent technology.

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
- **One agent does one knowledge worker's work around 2034**, rising to about 8.5 by the early 2040s. Agent capability passes 96% around 2033.
- **One robot does one manual worker's work around 2037**, rising to about 1.8. Robot capability passes 95% around 2037.

These dates come from the baseline run and move with policy, because R&D spending depends on the economy.
