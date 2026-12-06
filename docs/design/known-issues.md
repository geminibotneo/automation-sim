# Known issues

- **Wages don't follow prices.** Wages react only to the labor market, not to the price level. When extra demand raises prices, for example with a basic income, workers' real income falls for good. With basic income 0.3, prices rise 71% in two years and manual workers end up worse off, whether it is borrowed or paid by taxing owners. Proposed fix: spec 0004 (a wage-price link).
- **The late game swings.** In the baseline from about 2044, wellbeing jumps between 0.4 and 0.7 and unemployment between 23% and 40% from year to year. Not investigated yet.
- **Workers can't afford basic needs by 2050.** With wages at the minimum and prices no longer falling as fast, manual workers in North America meet only about two thirds of their basic needs in 2050, despite public services. Housing is short in some regions. This may be the model's honest answer to "who gets the output", but it depends on the two issues above.
- **Basic income is limited by capacity.** Chip fabs and mines can only grow by building new capacity, which takes time, so a demand surge soon runs into chips and raw materials.
- **Debt has no cost.** Governments can run deficits for decades: no interest, no limit (spec 0003, open question 2).
- **Agents shrink after their peak** around 2031. Demand for knowledge work that grows as it gets cheaper would change this.
- **Napkin data** throughout `data/`.

## Fixed
- *Basic income crowded out public services*: public spending was a share of revenue after transfers, so a basic income of 0.3 cut public purchases to almost nothing and doubled unemployment. Fixed by spec 0003: public spending is a share of all revenue.
- *Factories stopped making the `machines` good* when consumer demand rose: fixed by spec 0002.
- *Short shortages of machines and robot bodies late in the game*: fixed by spec 0002.
- *Deflation softened the crisis* for people on benefits: gone since spec 0003, because demand no longer collapses.
