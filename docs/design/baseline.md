# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0008](../specs/0008-agents-stay-put.md) (agents stay where they work). Values are at the start of each year; technology is the leading region's level.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 10% | 2% | 24% | 23% | 26% |
| Agents (millions, world) | 30 | 963 | 753 | 329 | 194 | 172 | 163 |
| Robots (millions, world) | 4 | 3 | 7 | 25 | 585 | 940 | 1,072 |
| Robots' share of manual work | 0% | 0% | 1% | 2% | 46% | 59% | 61% |
| GDP (bn credits / week, current prices) | 1,535 | 1,520 | 1,951 | 2,009 | 2,163 | 2,858 | 2,801 |
| Real GDP (2026 prices) | 1,544 | 1,459 | 1,853 | 2,078 | 2,374 | 2,999 | 3,331 |
| Real household consumption | 938 | 737 | 791 | 969 | 845 | 902 | 982 |
| Consumer prices (2026 = 1) | 0.99 | 1.07 | 1.13 | 1.16 | 1.06 | 1.28 | 1.11 |
| Government debt / GDP | 0.00 | 0.02 | 0.04 | 0.06 | 0.07 | 0.09 | 0.08 |
| Average wellbeing | 0.94 | 0.88 | 0.87 | 0.92 | 0.85 | 0.80 | 0.82 |
| Needs met by public services | 41% | 37% | 37% | 33% | 34% | 35% | 32% |
| Owners' share of income | 34% | 50% | 59% | 48% | 70% | 80% | 81% |
| Research, share of owners' investment | 6% | 6% | 6% | 6% | 6% | 6% | 6% |
| Research split agent / robot / production | 40/30/30 | 32/31/36 | 13/41/46 | 10/48/42 | 13/44/43 | 13/28/60 | 17/31/52 |
| Agent technology (leader) | 1.3 | 3.0 | 7.4 | 14.5 | 21.9 | 27.6 | 29.2 |
| Robot technology (leader) | 1.2 | 2.2 | 6.2 | 16.2 | 25.4 | 28.8 | 29.6 |

## The story
- **Agents take office work in the early-to-mid 2030s.** East Asia leads (its knowledge work is cheapest, so its research buys the most); agents there can do 96% of knowledge work in August 2034, North America and Europe a few months later, the poorer regions in 2036–2037. Office workers retrain for manual work; unemployment peaks at 14% in 2031 and falls to about 2% by the late 2030s.
- **Research follows the bills.** Owners keep spending 6% of their investment on research. Once agents make office work cheap, agent research shrinks; robot research grows to almost half of all research by the late 2030s, while manual work is the big cost; production research takes over in the 2040s, when goods inputs are the biggest bill.
- **Robots take manual work from about 2040,** where wages are high enough to make them pay: North America 74% of manual work by 2050, South Asia and Africa almost none (wages there stay below robots' running cost).
- **More gets made, but owners take most.** Real output grows 2.3×, household consumption ends about 11% above 2026, and owners take 81% of income.

## The regions in 2050

| | unemployment | wellbeing | robots' share of manual work |
|---|---|---|---|
| North America | 43% | 0.57 | 74% |
| Europe | 7% | 0.89 | 31% |
| East Asia | 37% | 0.62 | 73% |
| South Asia | 14% | 0.92 | 1% |
| Latin America | 23% | 0.91 | 37% |
| Africa | 14% | 0.92 | 1% |
| Middle East | 30% | 0.90 | 40% |

The poorer regions are two to three years behind the leader in technology through the 2040s (Africa reaches East Asia's 2040 agent level in early 2043).

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
