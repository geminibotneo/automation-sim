# Eight Futures of the Machine Age (2026–2050)

> **Interactive Browser Report:** Open [`index.html`](index.html) directly in any browser (works offline via `file://`, over HTTP, or publicly via [HTMLPreview](https://htmlpreview.github.io/?https://github.com/mumov/automation-sim/blob/main/experiments/machine-age-futures/index.html)).

## What We Did

We ran **eight contrasting 2026–2050 futures** on the unmodified `automation-sim` engine (`seed = 1`, `fiscal.auto_balance = true`, 1,304 weekly ticks across 7 world regions and 6 social classes) to test how **policy regimes**, **policy timing**, **owner archetypes**, and **regional tax fragmentation** shape human survival and prosperity during full AI & robotics automation:

1. **Laissez-Faire Drift** (`baseline`) — Control: default levers and default owners (`η = 0.7`, 10% surplus given).
2. **Zero-Floor Market Clearing** (`market_clearing`) — Abolish `minimum_wage` and `unemployment_benefit` (0.0) so human wages fall freely to compete with machines.
3. **The Empire Builders** (`empire_builders`) — Default levers, but owners cap luxury at 2026 levels (`η = 0`), give nothing away, and reinvest all spare cash.
4. **Billionaire Philanthropy** (`philanthropists`) — Default levers, but owners give away 100% of weekly surplus + 10%/yr of spare cash as private UBI (50% home region, 50% global).
5. **Global Robot Tax & UBI** (`robot_tax_ubi`) — Early phased automation tax (25%→55% starting 2028) funding UBI (0.25→0.65) and retraining.
6. **Sequenced Dividend (Harvest After Buildout)** (`sequenced_dividend`) — Delay automation taxes until 2036 so the robot buildout scales first, then phase automation tax (20%→45%) and UBI (0.15→0.45).
7. **Abundance & Public Dividend** (`abundance_dividend`) — High public R&D (15% of revenue) + expanded public healthcare/services (1.25×→1.75×) + automation tax (35%→45%) & UBI (0.20→0.70).
8. **The Tax-Haven Split (West vs. Rest)** (`regional_tax_war`) — North America & Europe enact a 60% automation tax + 0.60 UBI + 1.35× public services while the rest of the world stays at 0% automation tax.

---

## 2050 Scoreboard

| Future | Category | Real GDP (×2026) | Hardship Deaths (2026–2050) | 2050 Life Exp. | 2050 Wellbeing | 2050 Unemp. | 2050 Gini | 2050 Robots | Tax Scale |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Billionaire Philanthropy** | Owner Archetype | **6.78×** | **25.0M** | **74.1 yr** | **0.941** | 58.1% | 0.877 | 7.43B | 0.20× |
| **Sequenced Dividend** | Policy | **3.21×** | **171.9M** | **65.2 yr** | **0.753** | 53.9% | 0.798 | 2.19B | 0.81× |
| **The Tax-Haven Split** | Fragmentation | 1.90× | 459.0M | 65.8 yr | 0.771 | 28.0% | 0.886 | 2.65B | 1.60× |
| **Global Robot Tax & UBI** | Policy | 0.47× | 484.8M | 65.0 yr | 0.656 | 61.8% | 0.360 | 17M | 3.00× |
| **Laissez-Faire Drift** | Control | 8.69× | 534.3M | 46.2 yr | 0.761 | 68.8% | 0.984 | 6.08B | 0.10× |
| **Abundance & Public Dividend** | Policy | 0.62× | 614.5M | 65.7 yr | 0.752 | 51.8% | 0.373 | 8M | 3.00× |
| **Zero-Floor Market Clearing** | Policy | 2.45× | 717.0M | 48.3 yr | 0.704 | 32.8% | 0.943 | 6.36B | 0.12× |
| **The Empire Builders** | Owner Archetype | **12.44×** | **733.8M** | 64.4 yr | 0.735 | **12.4%** | 0.986 | **8.93B** | 0.07× |

![The Prosperity vs. Survival Frontier](charts/01_pareto_frontier.png)

---

## Six Core Learnings

### 1. The Premature Tax Trap (Sequencing Matters More Than Rate)
Introducing a global automation tax and UBI early in 2028–2036 (`robot_tax_ubi`, `abundance_dividend`) triggers the balanced-budget rule (`gov_tax_scale → 3.00×`, pushing owner income tax to 90%) *before* the machine base has scaled. Owner cash hits zero, robot construction collapses to **8M–17M units** (vs. **6.08B** in baseline), and Real GDP shrinks below 2026 levels (**0.47×–0.62×**). Simply delaying the same instruments until 2036–2044 (`sequenced_dividend`) yields a **6.9× larger economy** (**3.21×** Real GDP, **2.19B** robots) and saves **313 million more lives**.

![Macroeconomic and Humanitarian Trajectories](charts/02_trajectories.png)

### 2. The Empire Builder Paradox (12.4× GDP, 734M Deaths)
When capital owners cap their luxury spending (`η = 0`), give nothing away, and reinvest every spare credit (`empire_builders`), the world builds **8.93 billion robots**, achieves **12.44× Real GDP**, and keeps unemployment at just **12.4%** — yet suffers the **worst humanitarian disaster of all eight futures (733.8M hardship deaths, Gini 0.986)** because real household consumption collapses below 2026 levels.

### 3. The Borders Problem (Why Philanthropy Beat National UBI in Africa)
`sequenced_dividend` is a massive success across North America (0.989 wellbeing, 0.4M deaths), Europe (0.962, 0.2M), East Asia (0.980, 0.2M), and Latin America (0.872, 0.2M) — yet still leaves **Africa with 148.6M hardship deaths** because national automation taxes can only redistribute *local* machine rents. By contrast, `philanthropists` shares **50% of owner surplus globally**, giving Africa purchasing power that unlocks **700M African robots** (6.68× Real GDP) and cuts African hardship deaths by **96% (to 8.4M)**.

![The Geography of Survival](charts/03_regional_heatmap.png)

### 4. The Artisan Escape Valve (Human-Only Work Booms 12×–17×)
Because `artisan_work` cannot be automated (`φ_max = 0`), rising luxury spending turns artisans from 70M workers in 2026 into **863M** (Baseline), **1,038M** (Philanthropists), and **1,179M** (Zero Floor) by 2050, with **0.95–0.96 wellbeing** — rivaling capitalists. Only when owners refuse luxury (`empire_builders`) does this escape valve vanish (65M artisans, 0.595 wellbeing).

![Human-Only Work and Class Outcomes](charts/04_artisan_escape_valve.png)

### 5. The Working-Poor Illusion
Abolishing the minimum wage and unemployment benefits (`market_clearing`) cuts 2050 unemployment in half (**32.8%** vs. **68.8%** baseline), yet **increases hardship deaths from 534M to 717M**. Competing with near-zero-marginal-cost machines keeps humans employed at starvation wages while devastating knowledge workers (0.454 wellbeing) and researchers (0.431).

### 6. The Tax-Haven Free-Rider Effect
In `regional_tax_war`, North America and Europe enact a 60% automation tax + 0.60 UBI while the rest of the world stays at 0%. The West suffers **0.0M hardship deaths** and achieves **0.89–0.93 wellbeing** despite **92–94% unemployment**, because untaxed **East Asia** (3.83× Real GDP, 1.77B robots, 10.6% unemployment) builds the global robot supply chain and exports cheap goods.

---

## Reproducing This Experiment

```bash
.venv/bin/python experiments/machine-age-futures/run_experiment.py
.venv/bin/python experiments/machine-age-futures/make_charts.py
```

### Files in This Folder
- [`index.html`](index.html) — Self-contained interactive browser report (sortable scoreboard, Pareto bubble explorer, regional/world time-series explorer, interactive heatmap, class charts, and scenario recipes).
- [`data.js`](data.js) / [`data.json`](data.json) — Complete annual dataset (2026–2050) for all 8 scenarios and 7 regions.
- [`summary.csv`](summary.csv) — Flat 2050 summary table for spreadsheets or downstream analysis.
- [`run_experiment.py`](run_experiment.py) — Parallel simulation runner.
- [`make_charts.py`](make_charts.py) — Publication-grade static PNG generator (`charts/`).
