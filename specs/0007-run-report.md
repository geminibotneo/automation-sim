# 0007: Run report

**Status:** draft
**Date:** 2026-12-06

## Why
To review a game, someone has to piece it together from the dashboard, the charts and the API. The plan is to give a whole game to a chatbot (or a person) and ask: does anything look wrong, inconsistent or implausible? For that we need **one file that holds everything about what happened**, which can be downloaded at the end of a game or at any point during it.

A chatbot reads text best, and has a limit on how much it can take in, so the main format is a **Markdown report** with yearly tables, plus a **JSON** version with the same content for programs (and the full weekly history on request).

## What changes

### The report
Built from the current game at any time (also before the first week). Sections, in this order:

1. **About this file.** What the game is, the date reached, weeks played, seed, data version (`data_hash`), code version (the git commit, if known), and a note on units (people and machines in millions; money in billions of credits a week; 2026 prices = 1).
2. **For the reviewer.** A short neutral brief: this is a simulation of the economy 2026–2050 with AI agents and robots; please look for errors, inconsistencies (numbers that don't add up, values that contradict each other) and implausible results, and say which numbers support each finding. It lists the known issues (below) so a reviewer can tell what is already known.
3. **The policy.** Every lever's value, with per-region overrides, and the **action log**: every lever change with its date.
4. **Automatic checks.** Computed by the game, each with a result and the numbers:
    - money conserved (largest drift);
    - no impossible values (NaN, negative people, prices or capacity);
    - largest week-to-week jumps of the main indicators;
    - hidden labor shortages (`labor_fill` below 0.5 for more than 26 weeks in a row, [spec 0004](0004-shortages-send-signals.md));
    - wellbeing swings (largest one-year change per region after the first years);
    - research within its limits ([spec 0006](0006-research-grows-with-profits.md)).

    These are the checks the tests run on the baseline, applied to whatever game is being played.
5. **Events:** every event with its date and region.
6. **The world, year by year.** One table: a row per year (start of the year, plus the last week reached), a column per indicator, for every indicator that isn't a family. Grouped as in [Indicators](../indicators.md): machines; people and jobs; output and income; living standards; government; prices; technology.
7. **The regions, year by year.** One table per region with about 20 main indicators (unemployment, wellbeing, wages and wage indices, GDP and real GDP, real consumption, agents and robots deployed, work shares and labor fill, CPI, government balance and debt, public services, owners' share of income, technology levels, research share).
8. **Markets, year by year.** World price, supply/demand ratio and producer fill per good; capacity per building type.
9. **Indicator descriptions:** each indicator's description and unit, from `data/metrics.yaml`.
10. **How the model works:** the model rules text (the same as `GET /api/rules`).

The known issues come from the wiki's [known issues page](../design/known-issues.md), so they stay up to date.

**Size:** the yearly Markdown report of a full game should stay under about 300 KB, which current chatbots can take in one go. A `resolution` option gives quarterly tables instead (bigger).

### JSON
The same sections as data: metadata, levers, action log, checks, events, indicator descriptions and the series. By default the series are yearly like the Markdown; with `resolution=week` they are the **full weekly history** of every indicator for the world and every region (several MB, for programs, not chatbots).

### API
- `GET /api/report` → the Markdown report (download as `automation-sim-<date>.md`).
- `GET /api/report.json` → the JSON (`automation-sim-<date>.json`).
- Both take `resolution`: `year` (default), `quarter`, and for JSON also `week`.

### Dashboard
Menu: **Download report** (Markdown) and **Download data** (JSON), at any time; the game keeps running.

### Batch runs
`python -m sim.run --report` also writes `report.md` and `report.json` into the output folder ([Running](../dev/running.md)).

### Wiki
[The dashboard](../playing/dashboard.md) (menu), [API](../dev/api.md) (the two routes), [Running](../dev/running.md) (batch option), and a short page **Reviewing a game**: how to download the report and a suggested prompt for a chatbot.

## Done when
- The report builds before the first week, after one week and after a full game (tests).
- Every indicator the game records appears in the JSON, and every non-family indicator in the Markdown world table (test).
- The automatic checks pass on the baseline and fail on a game where money was deliberately removed (test).
- The yearly Markdown report of a full baseline game is under 300 KB (test).
- The menu items download the files; the API page lists the routes (the existing docs test); the wiki builds.

## Open questions for review
1. **Include the rules text and the known issues in the file?** They make it bigger (the rules text is about 20 KB) but let a reviewer judge results against the design and skip known problems. Proposed: yes, both.
2. **Yearly by default?** Fine for a 25-year game; a reviewer looking for short swings would want quarterly. Proposed: yearly by default, quarterly as an option.
3. **Region tables: about 20 indicators each.** Proposed; all indicators per region are in the JSON.
4. **A suggested chatbot prompt** in the file itself (section 2) as well as on the wiki. Proposed: yes, kept neutral, so it doesn't steer the reviewer towards particular answers.

## Outcome
Filled in after implementation.
