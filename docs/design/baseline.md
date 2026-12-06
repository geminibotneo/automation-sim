# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0005](../specs/0005-research-follows-costs.md) (research follows costs, technology is regional). Values are at the start of each year; technology is the leading region's level.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 13% | 14% | 4% | 17% | 27% | 23% |
| Agents (millions, world) | 30 | 862 | 860 | 467 | 255 | 190 | 178 |
| Robots (millions, world) | 4 | 3 | 7 | 24 | 525 | 1,040 | 1,195 |
| Robots' share of manual work | 0% | 0% | 0% | 2% | 39% | 66% | 66% |
| GDP (bn credits / week, current prices) | 1,535 | 1,514 | 1,770 | 1,913 | 2,086 | 2,710 | 2,777 |
| Real GDP (2026 prices) | 1,544 | 1,456 | 1,700 | 1,929 | 2,251 | 2,732 | 3,203 |
| Real household consumption | 938 | 748 | 764 | 905 | 884 | 851 | 964 |
| Consumer prices (2026 = 1) | 0.99 | 1.07 | 1.15 | 1.10 | 1.04 | 1.21 | 1.12 |
| Government debt / GDP | 0.00 | 0.02 | 0.04 | 0.06 | 0.07 | 0.09 | 0.09 |
| Average wellbeing | 0.94 | 0.88 | 0.78 | 0.90 | 0.90 | 0.78 | 0.80 |
| Needs met by public services | 41% | 38% | 34% | 34% | 34% | 36% | 33% |
| Owners' share of income | 34% | 49% | 56% | 49% | 67% | 84% | 84% |
| Research, share of owners' investment | 6% | 3.9% | 2.9% | 3.5% | 2.3% | 1.8% | 1.9% |
| Research split agent / robot / production | 40/30/30 | 33/31/36 | 13/41/46 | 11/47/42 | 13/44/43 | 13/26/61 | 16/28/56 |
| Agent technology (leader) | 1.3 | 2.8 | 5.9 | 10.6 | 16.6 | 22.5 | 25.8 |
| Robot technology (leader) | 1.2 | 2.1 | 4.4 | 10.8 | 19.2 | 24.8 | 27.0 |

## The story
- **Agents take office work in the early-to-mid 2030s.** East Asia leads (its knowledge work is cheapest, so its research budget buys the most); agents there can do 96% of knowledge work around 2036, North America and Europe a few months later, the poorer regions around 2038. Office workers retrain for manual work; unemployment peaks at 14% in 2035 and falls to about 4% by the late 2030s.
- **Research follows the bills.** Once agents make office work cheap, the knowledge-work bill falls by 70% and agent research shrinks; robot research grows to almost half of all research by the late 2030s, while manual work is the big cost, and production research takes over in the 2040s, when goods inputs are the biggest bill. Total research falls from 6% to about 2% of owners' investment: research follows costs, not owners' income.
- **Robots take manual work in the 2040s,** where wages are high enough to make them pay: North America 85% of manual work by 2050, South Asia and Africa none (wages there stay below robots' running cost).
- **More gets made, but owners take most.** Real output doubles, household consumption ends about 3% above 2026, and owners take 84% of income.

## The regions in 2050

| | unemployment | wellbeing | robots' share of manual work |
|---|---|---|---|
| North America | 65% | 0.55 | 85% |
| Europe | 42% | 0.60 | 64% |
| East Asia | 34% | 0.64 | 71% |
| South Asia | 12% | 0.91 | 0% |
| Latin America | 12% | 0.93 | 33% |
| Africa | 22% | 0.87 | 0% |
| Middle East | 33% | 0.91 | 54% |

The poorer regions are about two to three years behind the leader in technology through the 2040s (Africa reaches East Asia's 2040 agent level in late 2042).

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
