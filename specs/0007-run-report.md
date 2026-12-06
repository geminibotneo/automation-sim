# 0007: Run report

**Status:** draft, revised after review
**Date:** 2026-12-06

## Why
To review a game, someone has to piece it together from the dashboard, the charts and the API. The plan is to give a whole game to a chatbot (or a person) and ask: does anything look wrong, inconsistent or implausible? For that we need **one file that holds everything about what happened**, which can be downloaded at the end of a game or at any point during it.

The file comes in two formats with **the same content**: a **Markdown report** (text, for chatbots and people) and **JSON** (for programs). Both hold the **full week-by-week history** of every indicator, for the world and every region (decided in review, 2026-12-06). The reviewer's prompt is added by whoever passes the file on; the file itself holds only the game.

## What changes

### The report
Built from the current game at any time (also before the first week). Sections, in this order:

1. **About this file.** What the game is, the date reached, weeks played, seed, data version (`data_hash`), code version (the git commit, if known), and a note on units (people and machines in millions; money in billions of credits a week; 2026 prices = 1).
2. **Known issues:** the list from the wiki, so a reviewer can tell what is already known.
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
6. **Indicator descriptions:** each indicator's description, unit and how its world value is formed, from `data/metrics.yaml`.
7. **History, week by week:** every indicator the game records (families such as `price.*` included), grouped as in [Indicators](../indicators.md). One table per indicator: a row per week (with its date), a column per region and one for the world.
8. **How the model works:** the model rules text (the same as `GET /api/rules`).

The known issues come from the wiki's [known issues page](../design/known-issues.md), so they stay up to date.

**Size:** a full game has about 1,300 weeks and about 150 indicators, each with 8 values (7 regions and the world), so the full report is roughly **10–15 MB** in either format. A `resolution` option (`week` by default, `month`, `quarter`, `year`) gives a smaller file when a chatbot can't take the full one.

### JSON
The same sections as data: metadata, known issues, levers, action log, checks, events, indicator descriptions, the series (`{indicator: {region: [values], "world": [values]}}` with a list of week dates) and the rules text.

### API
- `GET /api/report` → the Markdown report (download as `automation-sim-<date>.md`).
- `GET /api/report.json` → the JSON (`automation-sim-<date>.json`).
- Both take `resolution`: `week` (default), `month`, `quarter` or `year`. Coarser resolutions take the value at the start of each period, plus the last week reached.

### Dashboard
Menu: **Download report** (Markdown) and **Download data** (JSON), at any time; the game keeps running.

### Batch runs
`python -m sim.run --report` also writes `report.md` and `report.json` into the output folder ([Running](../dev/running.md)).

### Wiki
[The dashboard](../playing/dashboard.md) (menu), [API](../dev/api.md) (the two routes), [Running](../dev/running.md) (batch option).

## Done when
- The report builds before the first week, after one week and after a full game (tests).
- Every indicator the game records appears in both files with every week (test).
- The automatic checks pass on the baseline and fail on a game where money was deliberately removed (test).
- `resolution=year` gives one row per year plus the last week (test).
- The menu items download the files; the API page lists the routes (the existing docs test); the wiki builds.

## Decided in review
- Both formats hold the full weekly history; no size limit.
- No reviewer brief or chatbot prompt in the file.
- The rules text and the known issues are included.

## Outcome
Filled in after implementation.
