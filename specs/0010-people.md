# 0010: People are born, age and die

**Status:** draft
**Date:** 2026-12-07

## Why
The population is fixed: every region has the same number of people in 2050 as in 2026, with the same share of working age. That leaves out three things the game needs:

- **Populations change.** By 2050 Africa grows by about 70% and East Asia and Europe shrink; which regions have workers and consumers changes the game.
- **Populations age.** Europe and East Asia get more retired people per worker. Robots arriving into a shrinking workforce are a different story from robots arriving into a growing one.
- **Going without should cost lives.** Since [spec 0009](0009-who-goes-short.md) the game knows how many people can't afford their basic needs and how many get less than half. Decided in review (2026-12-06, [open question 9](../design/open-questions.md)): health care raises life expectancy; going without lowers it by how severe it is, from a few years off to a famine; only a severe famine cuts births; no migration for now.

## What changes

### Model
1. **Three age groups per pop:** children (0–19), working age (20–64) and retired (65+). Every pop (owners, office workers, manual workers) has its own.
2. **Births:** per working-age person, at a rate set so each region's 2026 births match today's birth rate. Children are born into their parents' pop and household (with or without a job).
3. **Aging:** each year a twentieth of the children reach working age and a forty-fifth of working-age people retire.
    - **New adults look for work.** They join their pop without a job and are hired like other jobless people.
    - **Retirees leave their job.** The job becomes an opening.
    - Retired people stay in their household as dependents, like children. There are no pensions yet (see open question 4).
4. **The workforce follows the age groups.** Workers = working-age people × the share of them in the labor force, set so 2026's workforce is as today (the current `participation`). An aging region has fewer workers per person, so its households have more mouths per wage.
5. **Deaths:** each age group has a death rate. The rates are set from each region's life expectancy and its 2026 death rate. Today's hunger is already in those rates, so only hardship beyond today's adds deaths.
6. **Health care raises life expectancy.** Death rates fall with the health care people receive (bought and public), against 2026: doubling health care per person cuts death rates by about a fifth (about two years of life). Less health care raises them.
7. **Going without raises deaths by how severe it is:**
    - **can't afford all basic needs** (`going_without`): death rates × 1.5, about 4–5 years off life expectancy;
    - **less than half of basic needs** (`going_without_severe`): a **famine**, 8% of those people die a year on top.

    Deaths from hardship fall on the households that go without: jobless households lose more people than employed ones.
8. **Only a severe famine cuts births:** people getting less than half of their basic needs have half as many children. Hardship in general doesn't change births: with less help from the state, families and children may matter more, but that change is slower than the game's 25 years.
9. **No migration** (decided in review; later).

### Data and parameters
- `data/regions.yaml`, per region (rough 2024 figures): `age_shares` (0–19 / 20–64 / 65+), `birth_rate` and `death_rate` (per 1,000 people a year), `life_expectancy`.

    | Region | 0–19 / 20–64 / 65+ | Births per 1,000 | Deaths per 1,000 | Life expectancy |
    |---|---|---|---|---|
    | North America | 24 / 58 / 18% | 11 | 9 | 79 |
    | Europe | 20 / 59 / 21% | 9 | 11 | 81 |
    | East Asia | 21 / 63 / 16% | 7.5 | 8.5 | 78 |
    | South Asia | 34 / 60 / 6% | 17 | 7 | 70 |
    | Latin America | 30 / 61 / 9% | 14 | 6.5 | 75 |
    | Africa | 50 / 47 / 3% | 34 | 8 | 63 |
    | Middle East | 38 / 56 / 6% | 22 | 5 | 74 |

- `data/params.yaml`, new `people` section: `hardship_mortality: 1.5` (death rates × this for people going without), `famine_deaths_per_year: 0.08`, `famine_birth_cut: 0.5`, `health_care_effect: 0.3` (how strongly death rates follow health care per person).

### Indicators
- `population`, `children`, `working_age`, `retired` (millions) and `dependency_ratio` (children and retired per working-age person).
- `births`, `deaths` (millions a year) and `deaths_from_hardship` (deaths above what 2026's conditions would give).
- `life_expectancy`: from this week's death rates.

### API and dashboard
- The overview gets population (with its change over a year), life expectancy, and deaths from hardship in the past year. A **famine** warning appears when more than 1% of a region's people get less than half of their basic needs.
- Charts: population by age group, births and deaths, life expectancy.
- A pop's page shows its age groups.
- New events: a region's population falls by 5% or 10% from its peak; famine (the warning's threshold).
- All new indicators appear in `/api/metrics` and the run report.

### Saves
Old saves load: their people are split into age groups by the 2026 shares, and births and deaths start from the week they are loaded.

### Wiki
[Pops](../world/pops.md) (age groups; the population is no longer fixed), [Needs](../world/needs.md) (going without costs lives), a new page *People: births, aging and deaths*, [Calibration](../world/calibration.md), indicators, [the dashboard](../playing/dashboard.md), the decision log, the baseline (population, life expectancy, deaths from hardship), [known issues](../design/known-issues.md).

## Tried before writing this spec
A projection outside the model: births, aging and deaths as above, applied to the going-without shares of the current default game (spec 0009). It has no economic feedback, so the real numbers will differ: fewer people also means fewer jobless and less demand.

| Population (millions) | 2026 | 2050, no hardship deaths | 2050, proposed | Deaths from hardship 2026–2050 | 2050, milder (× 1.3, 4% a year) |
|---|---|---|---|---|---|
| North America | 380 | 381 | 301 | 79 | 335 |
| Europe | 600 | 549 | 531 | 22 | 539 |
| East Asia | 1,700 | 1,542 | 1,305 | 243 | 1,409 |
| South Asia | 2,050 | 2,328 | 2,278 | 50 | 2,300 |
| Latin America | 660 | 719 | 710 | 10 | 714 |
| Africa | 1,250 | 2,161 | 2,106 | 39 | 2,129 |
| Middle East | 560 | 767 | 759 | 9 | 762 |
| **World** | **7,200** | **8,446** | **7,990** | **451** | **8,189** (247 deaths) |

- **Without hardship deaths** the regions roughly follow UN projections: Africa +73%, South Asia +14%, East Asia −9%, Europe −8%. North America stays flat, since there's no migration. The working-age share falls everywhere (Europe from 59% to 56%).
- **With the proposed rates, North America loses a fifth of its people and East Asia 15%** by 2050, almost all in the 2040s famine years. This is the default game with nobody reacting.
- The 2026 death rates come out plausible: children 0.1–4 per 1,000 a year, working age 0.3–8, retired 51–77.

## Done when
- **2026 starts as before:** GDP, prices, wages, unemployment and the workforce within 2% of the current start; births and deaths match the data within 5%.
- **Without hardship, populations follow the data (test):** with hardship and health care effects switched off, Africa grows by 60–85% by 2050, Europe and East Asia shrink, and life expectancy stays within a year of the data.
- **Going without costs lives (test):** a region where more people go without has more deaths from hardship; a famine (people with less than half of their basic needs) cuts births.
- **Health care (test):** raising `public_spending` raises life expectancy.
- **People and money:** people are only born, age, die or retrain (counted exactly); money is conserved (the savings of people who die stay with their household).
- The checks of specs 0004–0009 still hold; saves load; all tests pass; the wiki builds; the baseline table is updated.

## Open questions for review
1. **How deadly:** the proposed rates (× 1.5 for going without, 8% a year in a famine) or the milder ones (× 1.3, 4%)? Proposed: the stronger ones, since "less than half of basic needs" for years is a famine. They kill about 450 million people by 2050 in the default game, against about 250 million.
2. **Birth rates stay at today's levels.** Real birth rates keep falling as countries get richer. Proposed: keep them fixed for now; a fall with income can come later.
3. **Owners have children too:** the owner class grows with its births. Proposed: yes, like everyone else.
4. **Pensions:** retired people live off their household. Proposed: leave pensions for later, with the other government reactions; until then, aging makes households poorer.
