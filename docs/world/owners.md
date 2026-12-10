# Owners' decisions

The owners (capitalists) of each region run its buildings, agents and robots. Every decision uses last week's prices and moves only **partway** each week. Each production line and investment option has a **normal margin or return**, measured at the end of the [settle-in period](calibration.md), and decisions react to the **difference from normal** ([decision 4](../design/decisions.md)). The speeds are in `data/params.yaml`.

## Utilization
```
target utilization = 0.95 + 3 · (margin − normal margin)
```
Utilization moves 10% of the way to its target each week.

## Factory output mix
```
target mix ∝ normal mix · exp((margin − normal margin) / 0.05  +  60 · (1 − producers' fill))
```
The mix moves 3% of the way each week.

The second term (`production.shortage_weight`) pulls factories towards outputs that **other producers are short of**, such as the `machines` good most industries need. Without it, a rise in consumer demand made factories switch from machines to consumer goods, and output fell everywhere before the price of machines could correct it ([decision 18](../design/decisions.md)). The score is capped at ±5.

## Agents
Owners add agents (up to 2% more a week) while their agents earn more **after the work region's automation tax** than they cost and there is knowledge work nobody does that agents could ([spec government](../specs/government.md)). Each region's owners grow their fleet by their own after-tax margin. That work is counted at the **planned** output, before a labor shortage cuts it, so a shortage of agents leads to more agents ([decision 24](../design/decisions.md)). The after-tax value robots could earn, which drives investment in robots, is counted the same way. Growth slows as the agent count nears that amount. Idle agents are kept as a paid reserve and trimmed by at most 1% a week (`agents.idle_trim_max`); only robots at work pay running costs ([spec worker-pops](../specs/worker-pops.md)). Agent growth is smoothed, because without smoothing it flipped every week ([decision 6](../design/decisions.md)).

## Budgets
- **Workers** spend `(1 − savings rate) × smoothed income + 2% of savings` a week. Savings rates: knowledge workers 8%, manual workers 4%.
- **Owners** consume 30% and invest 65% of their smoothed net income, plus 2% of their cash a week split the same way. Spending some of their cash fixed a leak that drained demand ([decision 7](../design/decisions.md)).

## Investment
- **R&D:** 6% of investment in 2026 and at least that afterwards; more when the region's knowledge-work, manual-work and goods-input bills grow faster than investment (at most 30%). It is split over the technology tracks by those bills (see [Technology](technology.md#who-pays-for-research)). R&D buys 70% knowledge work and 30% compute.
- The rest goes to building types and robots **in proportion to their existing capital**, tilted by `exp((smoothed ROI − normal ROI) / 0.03)`, capped at e^±4 ([decision 5](../design/decisions.md)).
- Building money buys **construction points**, robot money buys **robot bodies**.

!!! note "Not modelled yet"
    Owners investing in another region ([open question 2](../design/open-questions.md)).
