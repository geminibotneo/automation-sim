# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0004](../specs/0004-shortages-send-signals.md) (labor shortages send signals). Values are at the start of each year.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 15% | 9% | 3% | 16% | 27% | 12% |
| Agents (millions, world) | 30 | 957 | 466 | 142 | 118 | 148 | 172 |
| Robots (millions, world) | 4 | 4 | 8 | 23 | 398 | 977 | 1,045 |
| Robots' share of manual work | 0% | 0% | 1% | 3% | 38% | 63% | 56% |
| GDP (bn credits / week, current prices) | 1,535 | 1,519 | 2,047 | 2,067 | 2,124 | 2,833 | 2,942 |
| Real GDP (2026 prices) | 1,544 | 1,462 | 1,922 | 2,047 | 2,450 | 3,080 | 3,658 |
| Real household consumption | 938 | 727 | 787 | 914 | 946 | 894 | 996 |
| Consumer prices (2026 = 1) | 0.99 | 1.07 | 1.20 | 1.24 | 1.05 | 1.16 | 1.08 |
| Government debt / GDP | 0.00 | 0.02 | 0.04 | 0.05 | 0.08 | 0.08 | 0.07 |
| Average wellbeing | 0.94 | 0.87 | 0.87 | 0.91 | 0.90 | 0.80 | 0.80 |
| Needs met by public services | 41% | 37% | 36% | 33% | 34% | 37% | 33% |
| Owners' share of income | 34% | 52% | 60% | 49% | 64% | 85% | 84% |

## The story
- **Agents take office work in the early 2030s.** Knowledge workers lose their jobs and most retrain for manual work, so unemployment peaks at about 15% in 2031 and then falls to about 3% by the late 2030s. A billion agents need a lot of electricity, and power plants are slow to build, so prices rise about 20% by the mid-2030s.
- **Robots take manual work in the 2040s.** Unemployment rises to about 34% around 2046, then falls back to 12% by 2050 as the economy keeps growing and minimum-wage humans are hired alongside robots.
- **More gets made; people get a little more.** Real output grows 2.4×, household consumption ends about 6% above 2026, and owners take 84% of income.

## The regions in 2050

| | unemployment | wellbeing | robots' share of manual work |
|---|---|---|---|
| North America | 69% | 0.52 | 88% |
| Europe | 2% | 0.72 | 44% |
| East Asia | 0% | 0.70 | 51% |
| South Asia | 2% | 0.92 | 10% |
| Latin America | 1% | 0.90 | 36% |
| Africa | 21% | 0.92 | 4% |
| Middle East | 3% | 0.82 | 45% |

North America automates furthest: its unemployment peaks at about 95% in 2046–2048. Before spec 0004, the poorer regions swung between normal life and collapse in the 2040s; they no longer do.

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
