# Time, money and units

- **Time:** 1 tick = 1 week. The game runs from 1 January 2026 to 31 December 2050 (about 1,300 weeks), after a 156-week [settle-in period](calibration.md).
- **Money:** one global currency, **credits**. There are no exchange rates and no central bank.
- **Goods:** 1 unit of a good costs 1 credit at 2026 prices, so recipe coefficients are cost shares (a recipe that needs 0.30 manual work per unit spends 30% of the price on manual labor).
- **Quantities and money** are in **billions per week** in the code.
- **Pops:** millions of people, or millions of agent / robot units.
- **Per-person values** (incomes, needs) are in credits per person per week.

## Money is conserved
Money only moves between pops, owners and governments. Nothing creates or destroys it: government deficits are paid from the government's cash, which can go negative (debt). The total is checked every week; the `money_check` indicator is the drift, about 1e−12 of the total. A test fails if it grows.

## Deterministic
The model has no randomness that isn't fixed by the seed: the same data and the same lever changes give exactly the same run. Saves reproduce a game exactly.
