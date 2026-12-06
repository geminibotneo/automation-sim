# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 10% | 14% | 43% | 56% | 65% |
| Agents (millions, world) | 83 | 988 | 383 | 131 | 96 | 88 | 76 |
| Robots (millions, world) | 4 | 4 | 50 | 231 | 795 | 1,304 | 1,284 |
| World GDP (bn credits / week) | 1,524 | 1,365 | 1,322 | 1,258 | 1,007 | 779 | 668 |
| Consumer prices (2026 = 1) | 0.97 | 0.93 | 0.72 | 0.58 | 0.55 | 0.37 | 0.26 |

## North America
- Knowledge workers lose almost all jobs by 2035; their wage falls to the minimum wage (about 20% of 2026).
- Manual employment falls from 87% (2035) to 1% (2050) as robots take over; the manual wage settles at the minimum (about 44% of 2026).

## The world
- By 2050 unemployment is about 99% in North America, Europe and East Asia, 96–98% in Latin America and the Middle East, but 19% in South Asia and 36% in Africa, where low 2026 wages keep humans cheaper than robots.
- **Agents peak around 2031 and then shrink**, even though they do almost all knowledge work: each one does more work as technology improves, and demand for knowledge work doesn't grow.
- **Demand crisis:** GDP more than halves; most income goes to owners and to benefits. Deflation lets benefits buy more over time, so human wellbeing partly recovers after about 2043.

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
