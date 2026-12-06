# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0009](../specs/0009-who-goes-short.md) (who goes short). Values are at the start of each year; technology is the leading region's level.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 9% | 3% | 24% | 24% | 32% |
| Agents (millions, world) | 30 | 969 | 758 | 326 | 192 | 170 | 155 |
| Robots (millions, world) | 4 | 3 | 7 | 31 | 557 | 902 | 1,027 |
| Robots' share of manual work | 0% | 0% | 1% | 3% | 44% | 58% | 64% |
| GDP (bn credits / week, current prices) | 1,535 | 1,535 | 1,953 | 2,028 | 2,158 | 2,805 | 2,825 |
| Real GDP (2026 prices) | 1,544 | 1,473 | 1,854 | 2,099 | 2,359 | 2,900 | 3,170 |
| Real household consumption | 938 | 750 | 797 | 978 | 854 | 871 | 929 |
| Consumer prices (2026 = 1) | 0.99 | 1.07 | 1.14 | 1.13 | 1.07 | 1.35 | 1.16 |
| Government debt / GDP | 0.00 | 0.02 | 0.04 | 0.06 | 0.07 | 0.09 | 0.09 |
| Average wellbeing | 0.90 | 0.82 | 0.82 | 0.89 | 0.80 | 0.74 | 0.73 |
| Can't afford all basic needs | 10% | 20% | 20% | 11% | 28% | 45% | 48% |
| Get less than half of basic needs | 0% | 1% | 1% | 0% | 2% | 8% | 8% |
| Needs met by public services | 41% | 38% | 37% | 33% | 34% | 35% | 32% |
| Owners' share of income | 34% | 50% | 58% | 48% | 70% | 80% | 82% |
| Research, share of owners' investment | 6% | 6% | 6% | 6% | 6% | 6% | 6% |
| Research split agent / robot / production | 40/30/30 | 32/31/36 | 13/41/46 | 11/48/41 | 13/43/43 | 13/26/61 | 18/30/53 |
| Agent technology (leader) | 1.3 | 3.0 | 7.4 | 14.4 | 21.9 | 27.5 | 29.2 |
| Robot technology (leader) | 1.2 | 2.2 | 6.1 | 15.8 | 25.1 | 28.6 | 29.5 |

## The story
- **Agents take office work in the early-to-mid 2030s.** East Asia leads (its knowledge work is cheapest, so its research buys the most); agents there can do 96% of knowledge work in August 2034, North America and Europe a few months later, the poorer regions in 2036–2037. Office workers retrain for manual work; unemployment peaks at 14% in 2031 and falls to about 3% by the late 2030s.
- **Research follows the bills.** Owners keep spending 6% of their investment on research. Once agents make office work cheap, agent research shrinks; robot research grows to almost half of all research by the late 2030s, while manual work is the big cost; production research takes over in the 2040s, when goods inputs are the biggest bill.
- **Robots take manual work from about 2040,** where wages are high enough to make them pay: North America 77% of manual work by 2050, South Asia and Africa almost none (wages there stay below robots' running cost).
- **More gets made, but owners take most.** Real output grows 2.1×, household consumption ends about 3% above 2026, and owners take 82% of income.
- **Many go without.** In 2026, 10% of the world can't afford all its basic needs (today's undernourishment). By 2045 that is about 90% in North America and East Asia, where a third and a fifth get less than half; by 2050 it is 48% worldwide. Wages at the minimum leave even most employed North Americans short.

## The regions in 2050

| | unemployment | wellbeing | can't afford all basic needs | less than half | robots' share of manual work |
|---|---|---|---|---|---|
| North America | 51% | 0.52 | 88% | 34% | 77% |
| Europe | 6% | 0.74 | 46% | 2% | 27% |
| East Asia | 56% | 0.56 | 89% | 21% | 81% |
| South Asia | 12% | 0.81 | 25% | 1% | 0% |
| Latin America | 18% | 0.84 | 25% | 1% | 21% |
| Africa | 12% | 0.82 | 22% | 1% | 0% |
| Middle East | 21% | 0.84 | 22% | 0% | 19% |

The poorer regions are two to three years behind the leader in technology through the 2040s (Africa reaches East Asia's 2040 agent level in early 2043).

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
