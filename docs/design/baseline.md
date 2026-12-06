# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0003](../specs/0003-public-services.md) (public spending from all revenue, public services delivered to people). Values are at the start of each year.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 7% | 2% | 21% | 23% | 38% |
| Agents (millions, world) | 30 | 909 | 439 | 138 | 104 | 140 | 122 |
| Robots (millions, world) | 4 | 3 | 6 | 20 | 390 | 915 | 1,020 |
| GDP (bn credits / week, current prices) | 1,540 | 1,500 | 1,830 | 1,480 | 1,330 | 1,770 | 1,910 |
| Real GDP (2026 prices) | 1,550 | 1,470 | 1,930 | 2,020 | 2,310 | 2,860 | 2,920 |
| Real household consumption | 938 | 714 | 771 | 868 | 931 | 860 | 787 |
| Consumer prices (2026 = 1) | 0.99 | 1.06 | 1.08 | 0.92 | 0.64 | 0.80 | 0.79 |
| Government debt / GDP | 0.00 | 0.02 | 0.03 | 0.04 | 0.07 | 0.10 | 0.09 |
| Average wellbeing | 0.94 | 0.87 | 0.87 | 0.86 | 0.84 | 0.71 | 0.41 |
| Needs met by public services | 41% | 37% | 36% | 32% | 35% | 37% | 27% |

## The story
- **Public services keep people employed for longer.** The government keeps buying services and health care as a share of its revenue, and delivers them to people. Robots take over manual work about five years later than under the old budget rule, and unemployment stays low until the early 2040s.
- **More gets made, but people don't get more.** Real output nearly doubles; households' real consumption ends lower than in 2026. Owners take most income (89% by 2050): wages are at the minimum wage, while prices fall much less than they used to, because government and owners keep demand up.
- **The late 2040s swing.** From about 2044, wellbeing jumps between 0.4 and 0.7 and unemployment between 23% and 40% from one year to the next (a [known issue](known-issues.md)). The 2050 column catches a low point.

## North America and the regions
These numbers changed with spec 0003 and will be updated after the swings are understood; see the spec's outcome for the measurements.

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
