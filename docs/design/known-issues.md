# Known issues

- **"Employed" but unpaid.** When output is cut, people are laid off at 4% a week. Until then they count as employed but are paid only for the work actually done, and get no unemployment benefit, so unemployment looks milder than the loss of income. Rare since spec 0004 (its open question 1).
- **R&D comes before production.** Owners' R&D budgets get knowledge work first; because the budget is in credits, R&D buys more hours as wages fall. Watch `labor_fill.knowledge` (spec 0004, open question 2).
- **Energy price spikes.** Power plants are slow to build, so energy prices nearly double when demand jumps: around 2033 (a billion agents) and around 2046 (robots).
- **Workers in rich regions struggle by 2050.** With most manual work done by robots and wages at the minimum, wellbeing in North America and East Asia falls to about 0.5 by 2050, despite public services. This may be the model's honest answer to "who gets the output", but it depends on the wage-price issue above.
- **Basic income is limited by capacity.** Chip fabs and mines can only grow by building new capacity, which takes time, so a demand surge soon runs into chips and raw materials.
- **Agents shrink after their peak** around 2032, from about a billion to about 150 million: each agent keeps getting more capable and does the work of several people, while the amount of knowledge work wanted barely grows. Demand for knowledge work that grows as it gets cheaper would change this.
- **Most people in rich regions go without by the 2040s.** With mass unemployment, benefits of 40% of a collapsed average wage and wages at the minimum, about 90% of North Americans and East Asians can't afford all their basic needs in 2045, and a third (North America) or a fifth (East Asia) get less than half. Even 80% of *employed* North Americans go without. This is the default game with nobody reacting; reactions (benefits, policy) come later ([open question 4](open-questions.md)).
- **Famine in the richest regions.** With nobody reacting, going without kills: about 415 million deaths from hardship from 2026 to 2050, most in East Asia (143 million) and Africa (132 million). North America's life expectancy falls to 37 in early 2046 and East Asia's to 44 in 2047. Africa's grows fastest and its jobs don't keep up, so its share going without rises from 20% to 27% within three years. Reactions (benefits, policy) come later ([open question 4](open-questions.md)).
- **More public spending doesn't buy longer lives yet.** Doubling `public_spending` runs deficits that triple prices within three years, so more people go without and life expectancy falls (65 against 72 in 2029), while health care hardly grows (its supply is limited). The health care effect itself works (tested directly). Linked to *debt has no cost* and *wages don't follow prices*.
- **Birth rates stay at 2026 levels.** Real birth rates fall as countries get richer; Africa's population grows 56% by 2050.
- **No pensions:** retired people live off their household, so aging makes households poorer.
- **Regional results are sensitive.** Small rule changes move the regions' 2050 results a lot (spec 0008 moved North America's unemployment from 66% to 43%, Europe's from 2% to 7%), while the world totals barely move. Read regional outcomes as one possible path.
- **Napkin data** throughout `data/`.

## Fixed
- *Deficits had no interest cost or borrowing limit, and unspent government surpluses drained cash out of circulation*: fixed by [spec 0014](../specs/0014-government-budget-debt-and-surpluses.md) (bonds, borrowing limits, reserve lending, and regional central-bank liquidity accommodation).
- *Wages didn't follow prices, transfers shrank with wages, `public_spending` ate ~90% of new tax revenue, and `automation_tax` ignored machine decisions*: fixed by [spec 0012](../specs/0012-policies-in-real-terms.md).
- *Saving a game to a file failed* ("not JSON serializable") since spec 0005: the regional technology levels weren't converted for saving. The dashboard's in-memory saves worked. Fixed with spec 0010; a test now saves to a real file.
- *The population was fixed*, the same in 2050 as in 2026: fixed by spec 0010.
- *Going without was spread evenly:* a pop was one household, so in 2045 every North American got 56% of their basic needs. Fixed by spec 0009: households with and without a job, incomes spread within each, and the share going without as an indicator.
- *One-week crashes in poor regions* (Africa down to about half its output for a week, every 2 to 5 weeks): every agent was placed afresh several times a week, and the region where agents earned least lost all of them. Fixed by spec 0008: agents stay where they work.
- *Research shrank while owners got rich* (from 6% to 2% of investment after spec 0005): fixed by spec 0006, research is at least 6% of investment.
- *Poor regions swung between normal life and collapse* in the 2040s (wellbeing 0.9 → 0.15 and back): a shortage of agents cut their output, and wages and machine building measured the need for work on the cut-back output, so the shortage hid itself. Fixed by spec 0004.
- *Basic income crowded out public services*: public spending was a share of revenue after transfers, so a basic income of 0.3 cut public purchases to almost nothing and doubled unemployment. Fixed by spec 0003: public spending is a share of all revenue.
- *Factories stopped making the `machines` good* when consumer demand rose: fixed by spec 0002.
- *Short shortages of machines and robot bodies late in the game*: fixed by spec 0002.
- *Deflation softened the crisis* for people on benefits: gone since spec 0003, because demand no longer collapses.
