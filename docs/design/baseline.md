# Baseline run

What happens if nobody touches a lever (default levers, minimum wage 0.3). These are **napkin numbers, not a forecast**: the starting data are rough estimates. Updated with spec [0010](../specs/0010-people.md) (people are born, age and die). Values are at the start of each year; technology is the leading region's level.

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| Population (millions, world) | 7,266 | 7,482 | 7,623 | 7,756 | 7,876 | 7,922 | 7,955 |
| Life expectancy (world) | 72.6 | 67.9 | 68.5 | 70.2 | 64.5 | 60.4 | 64.1 |
| Deaths from hardship (millions a year) | 0.4 | 14 | 12 | 7 | 28 | 43 | 26 |
| Children and retired per working-age person | 0.73 | 0.77 | 0.80 | 0.82 | 0.85 | 0.86 | 0.87 |
| World unemployment | 8% | 14% | 9% | 4% | 23% | 23% | 17% |
| Agents (millions, world) | 31 | 951 | 749 | 319 | 185 | 156 | 152 |
| Robots (millions, world) | 4 | 4 | 8 | 67 | 617 | 927 | 1,083 |
| Robots' share of manual work | 0% | 0% | 1% | 6% | 46% | 59% | 58% |
| GDP (bn credits / week, current prices) | 1,537 | 1,521 | 1,916 | 1,884 | 2,123 | 2,614 | 2,361 |
| Real GDP (2026 prices) | 1,543 | 1,461 | 1,842 | 2,022 | 2,378 | 3,023 | 3,450 |
| Real household consumption | 937 | 758 | 805 | 944 | 841 | 916 | 1,025 |
| Consumer prices (2026 = 1) | 0.99 | 1.06 | 1.12 | 1.10 | 1.11 | 1.11 | 0.97 |
| Government debt / GDP | 0.00 | 0.02 | 0.03 | 0.05 | 0.07 | 0.07 | 0.07 |
| Average wellbeing | 0.89 | 0.81 | 0.81 | 0.85 | 0.76 | 0.74 | 0.79 |
| Can't afford all basic needs | 10% | 23% | 25% | 20% | 41% | 42% | 38% |
| Get less than half of basic needs | 0% | 2% | 1% | 1% | 3% | 5% | 3% |
| Needs met by public services | 40% | 38% | 36% | 33% | 33% | 35% | 31% |
| Owners' share of income | 34% | 49% | 58% | 49% | 71% | 81% | 79% |
| Research, share of owners' investment | 6% | 6% | 6% | 6% | 6% | 6% | 6% |
| Agent technology (leader) | 1.3 | 3.0 | 7.2 | 13.5 | 21.6 | 27.7 | 29.3 |

## The story
- **Agents take office work in the early-to-mid 2030s.** East Asia leads; agents there can do 96% of knowledge work in September 2034, the other regions a few months to three years later. Office workers retrain for manual work; unemployment peaks at 14% in 2031 and falls to about 4% by the late 2030s.
- **Research follows the bills:** agent research first, then robots while manual work is the big cost, then production in the 2040s.
- **Robots take manual work from about 2040** where wages are high enough to make them pay: North America 68% and East Asia 77% of manual work by 2050, South Asia and Africa almost none.
- **More gets made, but owners take most.** Real output grows 2.2×, household consumption ends about 9% above 2026, and owners take about 80% of income.
- **Many go without, and that costs lives.** In 2026, 10% of the world can't afford all its basic needs (today's undernourishment); in the 2040s over 40% do. About **415 million people die from hardship** from 2026 to 2050: 143 million in East Asia and 43 million in North America, almost all in the 2040s famine years (North America's life expectancy falls to 37 in early 2046, East Asia's to 44 in 2047), and 132 million in Africa, spread over the whole period: its population grows faster than its jobs.
- **Populations:** the world grows to about 8 billion by 2050 (UN projections: about 9.7 billion, with falling birth rates and no famines). Africa grows 56%, South Asia 11%; East Asia shrinks 17%, Europe and North America 10% each.

## The regions in 2050

| | population (change since 2026) | life expectancy | deaths from hardship 2026–2050 | unemployment | wellbeing | can't afford all basic needs | less than half | robots' share of manual work |
|---|---|---|---|---|---|---|---|---|
| North America | 343 M (−10%) | 64.6 | 43 M | 1% | 0.68 | 66% | 5% | 68% |
| Europe | 538 M (−10%) | 75.6 | 15 M | 18% | 0.81 | 33% | 1% | 51% |
| East Asia | 1,410 M (−17%) | 63.4 | 143 M | 42% | 0.69 | 61% | 5% | 77% |
| South Asia | 2,267 M (+11%) | 66.1 | 53 M | 17% | 0.83 | 26% | 1% | 2% |
| Latin America | 707 M (+7%) | 68.3 | 12 M | 33% | 0.81 | 39% | 2% | 49% |
| Africa | 1,954 M (+56%) | 53.1 | 132 M | 21% | 0.77 | 40% | 6% | 0% |
| Middle East | 751 M (+34%) | 71.1 | 17 M | 33% | 0.84 | 31% | 0% | 32% |

The poorer regions are two to three years behind the leader in technology through the 2040s (Africa reaches East Asia's 2040 agent level in early 2043).

To reproduce: `.venv/bin/python -m sim.run --out out/baseline` (see [Running](../dev/running.md#batch-runs)).
