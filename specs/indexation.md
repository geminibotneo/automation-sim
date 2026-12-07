# Indexation: wages and transfers follow prices

**Status:** done
**Date:** 2026-12-07

## Why
About 40 headless runs with different levers showed that wage floors and transfers lost their meaning as prices and wages moved:

- **The minimum wage was fixed in 2026 credits.** Wages sit on it from about 2035 (knowledge work) and 2045 (manual work). Inflation eroded it; deflation raised it (in one run prices halved, the real minimum doubled, and 98% unemployment followed).
- **Benefits and basic income were a share of the *current* average wage**, which itself sinks to the minimum. A benefit "of 40%" ended up paying a third of what basic needs cost ([open question 4](../design/open-questions.md)).
- **Wages didn't follow prices.** Any extra demand cut real wages for good: a basic income of 0.3 raised prices 167-fold while wages stayed put.

## What changes

### Model
1. **The minimum wage follows prices:** floor = `minimum_wage` × the region's 2026 average wage × its consumer prices (2026 = 1).
2. **Benefits and basic income follow prices, not wages:** each is a share of the region's 2026 average wage × its consumer prices. In 2026 they pay what they paid before.
3. **Wages follow prices in part:** each week wages move with the labor market, plus `price_link` × that week's relative change in consumer prices (0 = no pass-through, 1 = full). The minimum wage applies on top.

### Data and parameters
- `data/params.yaml`: `wages.price_link: 0.7` (of 0.0–0.7 tried, 0.7 gave the lowest peak prices and fewest deaths from hardship in funded runs).
- `data/levers.yaml`: `minimum_wage`, `unemployment_benefit`, `basic_income` are "a share of the region's 2026 average wage, adjusted for prices". Ranges and defaults unchanged.

### Saves
Saves without a 2026 price level take it from the first week of their CPI history.

## Done when
- **2026 starts as before** within 2%.
- **The real minimum wage holds (test):** with prices doubled by a demand shock, the minimum wage doubles too.
- **Transfers keep their value (test):** with prices up 50% and the average wage down 50%, a benefit of 0.4 still buys what it bought in 2026.
- **Phased, funded policy works (test):** `automation_tax` 0.5 and `unemployment_benefit` 0.6 from 2026, with `basic_income` phased in as automation revenue arrives (0.15 in 2035 → 0.30 in 2042), keeps prices below 3 and life expectancy above 70 (numbers under the current budget rules in [government](government.md)).

## Decided in review
- **Index to all consumer prices,** as most real pensions and benefits are, not to the cost of basic needs (which would protect the poorest better when food or housing jump).
- An **unfunded** basic income from 2026 (0.3 from day one, when factories run at 95% and there's little automation revenue) inflates once indexed. That is expected economics, not a bug: transfers have to be phased in as revenue exists to pay for them.

## Outcome
Built as specified. Transfers and the minimum wage keep their real value, and the phased, funded policy roughly halves deaths from hardship against the default game.
