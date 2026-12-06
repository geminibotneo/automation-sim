# Known issues

- **Wages don't follow prices.** Wages react only to the labor market, not to the price level. When extra demand raises prices, for example with a basic income, workers' real income falls for good. With basic income 0.3, prices rise 71% in two years and manual workers end up worse off, whether it is borrowed or paid by taxing owners. Proposed fix: a wage-price link (a later spec).
- **"Employed" but unpaid.** When output is cut, people are laid off at 4% a week. Until then they count as employed but are paid only for the work actually done, and get no unemployment benefit, so unemployment looks milder than the loss of income. Rare since spec 0004 (its open question 1).
- **R&D comes before production.** Owners' R&D budgets get knowledge work first; because the budget is in credits, R&D buys more hours as wages fall. Watch `labor_fill.knowledge` (spec 0004, open question 2).
- **Energy price spikes.** Power plants are slow to build, so energy prices nearly double when demand jumps: around 2033 (a billion agents) and around 2046 (robots).
- **Workers in rich regions struggle by 2050.** With most manual work done by robots and wages at the minimum, wellbeing in North America and East Asia falls to about 0.5 by 2050, despite public services. This may be the model's honest answer to "who gets the output", but it depends on the wage-price issue above.
- **Basic income is limited by capacity.** Chip fabs and mines can only grow by building new capacity, which takes time, so a demand surge soon runs into chips and raw materials.
- **Debt has no cost.** Governments can run deficits for decades: no interest, no limit (spec 0003, open question 2).
- **Agents shrink after their peak** around 2032, from about a billion to about 150 million: each agent keeps getting more capable and does the work of several people, while the amount of knowledge work wanted barely grows. Demand for knowledge work that grows as it gets cheaper would change this.
- **Most people in rich regions go without by the 2040s.** With mass unemployment, benefits of 40% of a collapsed average wage and wages at the minimum, about 90% of North Americans and East Asians can't afford all their basic needs in 2045, and a third (North America) or a fifth (East Asia) get less than half. Even 80% of *employed* North Americans go without. This is the default game with nobody reacting; reactions (benefits, policy) come later ([open question 4](open-questions.md)).
- **Regional results are sensitive.** Small rule changes move the regions' 2050 results a lot (spec 0008 moved North America's unemployment from 66% to 43%, Europe's from 2% to 7%), while the world totals barely move. Read regional outcomes as one possible path.
- **Napkin data** throughout `data/`.

## Fixed
- *Going without was spread evenly:* a pop was one household, so in 2045 every North American got 56% of their basic needs. Fixed by spec 0009: households with and without a job, incomes spread within each, and the share going without as an indicator.
- *One-week crashes in poor regions* (Africa down to about half its output for a week, every 2 to 5 weeks): every agent was placed afresh several times a week, and the region where agents earned least lost all of them. Fixed by spec 0008: agents stay where they work.
- *Research shrank while owners got rich* (from 6% to 2% of investment after spec 0005): fixed by spec 0006, research is at least 6% of investment.
- *Poor regions swung between normal life and collapse* in the 2040s (wellbeing 0.9 → 0.15 and back): a shortage of agents cut their output, and wages and machine building measured the need for work on the cut-back output, so the shortage hid itself. Fixed by spec 0004.
- *Basic income crowded out public services*: public spending was a share of revenue after transfers, so a basic income of 0.3 cut public purchases to almost nothing and doubled unemployment. Fixed by spec 0003: public spending is a share of all revenue.
- *Factories stopped making the `machines` good* when consumer demand rose: fixed by spec 0002.
- *Short shortages of machines and robot bodies late in the game*: fixed by spec 0002.
- *Deflation softened the crisis* for people on benefits: gone since spec 0003, because demand no longer collapses.
