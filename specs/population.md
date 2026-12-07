# Population: people are born, age and die, and you see the deaths

**Status:** done (approved 2026-12-07)
**Date:** 2026-12-07

## Why
A fixed population leaves out three things the game needs:

- **Populations change.** By 2050 Africa grows by about 70% and East Asia and Europe shrink; which regions have workers and consumers changes the game.
- **Populations age.** Robots arriving into a shrinking workforce are a different story from robots arriving into a growing one.
- **Going without should cost lives.** The game knows how many people can't afford their basic needs and how many get less than half ([going without](going-without.md)). Decided in review (2026-12-06, [open question 9](../design/open-questions.md)): health care raises life expectancy; going without lowers it by how severe it is, from a few years off to a famine; only a severe famine cuts births; no migration for now.

And the deaths have to be **visible**. When people die, fewer are left to be jobless, so unemployment falls: in the default game North America's unemployment drops from 56% in 2043 to 4% in 2049, mostly because people died. A map showing only unemployment makes the worst outcomes look calm.

## What changes

### Model
1. **Three age groups per pop:** children (0–19), working age (20–64) and retired (65+), for every pop (owners included).
2. **Births:** per working-age person, at a rate set so each region's 2026 births match today's. Children are born into their parents' pop and household (with or without a job).
3. **Aging:** each year a twentieth of the children reach working age and a forty-fifth of working-age people retire. New adults join their pop without a job and are hired like other jobless people; retirees leave their job, which becomes an opening. Retired people stay in their household as dependents. There are no pensions yet.
4. **The workforce follows the age groups:** workers = working-age people × the labor-force share, set so 2026's workforce is as today (`participation`).
5. **Deaths:** each age group has a death rate, set from each region's life expectancy and 2026 death rate. Today's hunger is already in those rates, so only hardship beyond today's adds deaths.
6. **Health care raises life expectancy:** death rates fall with the health care people receive (bought and public) against 2026; doubling it cuts death rates by about a fifth (about two years of life).
7. **Going without raises deaths by how severe it is:** people who can't afford all their basic needs die at 1.5× the usual rates (about 4–5 years off life expectancy); in a **famine** (less than half of basic needs) 8% of them die a year on top. These deaths fall on the households that go without, so jobless households lose more people.
8. **Only a severe famine cuts births:** people getting less than half of their basic needs have half as many children.
9. **No migration** yet. Birth rates stay at today's levels.

### Data and parameters
- `data/regions.yaml`, per region (rough 2024 figures): `age_shares`, `birth_rate`, `death_rate` (per 1,000 a year), `life_expectancy`.
- `data/params.yaml`, `people`: `hardship_mortality: 1.5`, `famine_deaths_per_year: 0.08`, `famine_birth_cut: 0.5`, `health_care_effect: 0.3`.

### Indicators
- `population`, `children`, `working_age`, `retired` (millions), `dependency_ratio`.
- `births`, `deaths` (millions a year), `deaths_from_hardship` (deaths above what 2026's conditions would give).
- `life_expectancy`: today's figure plus the change since 2026 (worked out from three age groups alone it started 5–6 years too high in rich regions).
- `hardship_deaths_total`: deaths from hardship since 2026 (millions), the running sum; `hardship_deaths_share`: the same over the region's 2026 population.

### Dashboard and API
- **Overview:** population (with its change over a year), life expectancy, deaths from hardship in the past year, and a tile **Died from hardship since 2026** with the share of the 2026 population. The summary line adds deaths from hardship since 2026 once there are any.
- **Warnings:** **famine** while more than 1% of a region's people get less than half of their basic needs; a **standing** warning once deaths from hardship pass 0.5% of the 2026 population, which stays after a famine ends and says that unemployment and the going-without shares count only the living.
- **World map:** views **Deaths** (share of the 2026 population who died from hardship) and **Life exp.**; the tooltip adds population against 2026, deaths from hardship since 2026 and life expectancy.
- **Charts:** population by age group, births and deaths, life expectancy, deaths from hardship since 2026.
- A pop's page shows its age groups.
- **Events** (coloured as bad news): population falls 5% or 10% from its peak; famine; `hardship_deaths` passes 0.1%, 1%, 5%, 10% and 20% of the 2026 population, worldwide and per region.
- All indicators are in `/api/metrics` and the run report; the overview API includes `population_vs_peak`.

### Saves
Saves without age groups split people by the 2026 shares; births and deaths start from the week they are loaded. Saves without the running total start it from the deaths from hardship in their history.

## Done when
- **2026 starts as before:** GDP, prices, wages, unemployment and the workforce within 2%; births and deaths match the data within 5%.
- **Without hardship, populations follow the data (test):** with hardship and health care effects off, Africa grows by 60–85% by 2050, Europe and East Asia shrink, and life expectancy stays within a year of the data.
- **Going without costs lives (test):** more people going without means more deaths from hardship; a famine cuts births.
- **Health care (test):** more health care per person lowers death rates.
- **People and money (test):** people change only by births, deaths and retraining; age groups add up to the pops; money is conserved.
- **The total adds up (test):** `hardship_deaths_total` is the week-by-week sum, and the share is that over the 2026 population.
- **Old saves (tests):** saves without age groups or the running total load and play on.

## Outcome
- In the default game life expectancy falls to the 40s in North America and East Asia in the late 2040s famine years; Africa loses more people than an outside projection suggested, because its working-age population grows faster than its jobs. Current numbers are on the [baseline](../design/baseline.md) page.
- **Raising `public_spending` doesn't simply raise life expectancy in a full game:** health care supply is limited, and the money it costs moves prices. The test checks the health care rule directly.
