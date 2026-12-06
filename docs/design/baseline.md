# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0002](../specs/0002-machines-bottleneck-real-output.md).

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 7% | 14% | 12% | 10% | 39% | 53% | 61% |
| Agents (millions, world) | 30 | 934 | 464 | 151 | 95 | 95 | 88 |
| Robots (millions, world) | 4 | 3 | 31 | 154 | 658 | 1,231 | 1,473 |
| GDP (bn credits / week, current prices) | 1,536 | 1,369 | 1,357 | 1,244 | 1,055 | 816 | 733 |
| Real GDP (2026 prices) | 1,549 | 1,479 | 1,797 | 1,975 | 2,014 | 2,294 | 2,538 |
| Real household consumption | 944 | 788 | 873 | 907 | 744 | 893 | 1,015 |
| Consumer prices (2026 = 1) | 0.99 | 0.97 | 0.85 | 0.72 | 0.62 | 0.39 | 0.29 |

## More gets made, but people don't get more
GDP in current prices halves, but prices fall to 0.29 of 2026, so **real output grows about 1.6×**. Households' real consumption stays about where it was (0.8–1.07×): the growth goes into new buildings, robots and research, owned by the owners. That gap, and not a lack of output, is the crisis in the baseline.

## North America
- Knowledge workers lose almost all jobs by 2034 (employment under 10%); their wage falls to the minimum wage (about 20% of 2026).
- Manual employment falls from 93% (2035) to 1% (2050) as robots take over; the manual wage settles at the minimum (about 44% of 2026).

## The world
- By 2050 unemployment is about 96–99% in North America, Europe, East Asia and the Middle East, 92% in Latin America, but 27% in South Asia and 5% in Africa, where low 2026 wages keep humans cheaper than robots.
- **Agents peak in late 2031 at about 990 million and then shrink**, even though they do almost all knowledge work: each one does more work as technology improves, and demand for knowledge work doesn't grow.
- Average wellbeing is lowest around 2044 (0.47) and recovers to 0.70 by 2050, as falling prices let benefits buy more.

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
