# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0006](../specs/0006-research-grows-with-profits.md) (research at least 6% of investment). Values are at the start of each year; technology is the leading region's level.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 10% | 3% | 19% | 26% | 23% |
| Agents (millions, world) | 30 | 950 | 765 | 324 | 193 | 172 | 167 |
| Robots (millions, world) | 4 | 3 | 7 | 21 | 539 | 980 | 1,128 |
| Robots' share of manual work | 0% | 0% | 1% | 2% | 44% | 63% | 63% |
| GDP (bn credits / week, current prices) | 1,535 | 1,519 | 1,926 | 2,018 | 2,161 | 2,903 | 2,909 |
| Real GDP (2026 prices) | 1,544 | 1,462 | 1,833 | 2,049 | 2,401 | 2,960 | 3,407 |
| Real household consumption | 938 | 741 | 788 | 950 | 891 | 855 | 982 |
| Consumer prices (2026 = 1) | 0.99 | 1.07 | 1.12 | 1.17 | 1.04 | 1.30 | 1.13 |
| Government debt / GDP | 0.00 | 0.02 | 0.03 | 0.06 | 0.07 | 0.09 | 0.08 |
| Average wellbeing | 0.94 | 0.88 | 0.86 | 0.91 | 0.90 | 0.77 | 0.79 |
| Needs met by public services | 41% | 38% | 37% | 33% | 34% | 36% | 32% |
| Owners' share of income | 34% | 50% | 58% | 48% | 69% | 83% | 83% |
| Research, share of owners' investment | 6% | 6% | 6% | 6% | 6% | 6% | 6% |
| Research split agent / robot / production | 40/30/30 | 32/31/36 | 13/41/46 | 11/47/42 | 13/45/42 | 12/26/62 | 17/29/54 |
| Agent technology (leader) | 1.3 | 3.0 | 7.3 | 14.4 | 21.6 | 27.4 | 29.1 |
| Robot technology (leader) | 1.2 | 2.2 | 6.1 | 16.0 | 25.1 | 28.7 | 29.6 |

## The story
- **Agents take office work in the early-to-mid 2030s.** East Asia leads (its knowledge work is cheapest, so its research buys the most); agents there can do 96% of knowledge work in late 2034, North America and Europe a few months later, the poorer regions in 2036–2037. Office workers retrain for manual work; unemployment peaks at 14% in 2031 and falls to about 3% by the late 2030s.
- **Research follows the bills.** Owners keep spending 6% of their investment on research. Once agents make office work cheap, agent research shrinks; robot research grows to almost half of all research by the late 2030s, while manual work is the big cost; production research takes over in the 2040s, when goods inputs are the biggest bill.
- **Robots take manual work from about 2040,** where wages are high enough to make them pay: North America 85% of manual work by 2050, South Asia and Africa almost none (wages there stay below robots' running cost).
- **More gets made, but owners take most.** Real output grows 2.2×, household consumption ends about 5% above 2026, and owners take 83% of income.

## The regions in 2050

| | unemployment | wellbeing | robots' share of manual work |
|---|---|---|---|
| North America | 67% | 0.54 | 85% |
| Europe | 2% | 0.81 | 34% |
| East Asia | 37% | 0.63 | 73% |
| South Asia | 13% | 0.90 | 1% |
| Latin America | 14% | 0.85 | 43% |
| Africa | 24% | 0.81 | 0% |
| Middle East | 28% | 0.91 | 44% |

The poorer regions are two to three years behind the leader in technology through the 2040s (Africa reaches East Asia's 2040 agent level in early 2043).

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
