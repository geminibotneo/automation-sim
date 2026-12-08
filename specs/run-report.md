# Run report

**Status:** done (approved 2026-12-06, yearly by default)
**Date:** 2026-12-06

## Why
To review a game, someone has to piece it together from the dashboard, the charts and the API. The plan is to give a whole game to a chatbot (or a person) and ask: does anything look wrong, inconsistent or implausible? For that we need **one file that holds everything about what happened**, which can be downloaded at the end of a game or at any point during it.

The file comes in two formats with **the same content**: a **Markdown report** (text, for chatbots and people) and **JSON** (for programs). Both hold **every indicator for the world and every region, year by year** by default (decided in review, 2026-12-06): the full weekly history is about 15 MB, too large for a chatbot, while the yearly report is about 300 KB. The reviewer's prompt is added by whoever passes the file on; the file itself holds only the game.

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
    - hidden labor shortages (`labor_fill` below 0.5 for more than 26 weeks in a row, planned labor demand, [decision 24](../design/decisions.md));
    - wellbeing swings (largest one-year change per region after the first years);
    - research within its limits ([research](research.md)).

    These are the checks the tests run on the baseline, applied to whatever game is being played.
5. **Events:** every event with its date and region.
6. **Indicator descriptions:** each indicator's description, unit and how its world value is formed, from `data/metrics.yaml`.
7. **History, year by year:** every indicator the game records (families such as `price.*` included), grouped as in [Indicators](../indicators.md). One table per indicator: a row per year (the first week of each year, plus the last week reached), a column per region and one for the world.
8. **How the model works:** the model rules text (the same as `GET /api/rules`).

The known issues come from the wiki's [known issues page](../design/known-issues.md), so they stay up to date.

**Size:** a full game has about 150 indicators, each with 8 values (7 regions and the world). Yearly, the Markdown report is about **300 KB**. A `resolution` option (`year` by default, `quarter`, `month`, `week`) gives more detail; the full weekly history is about 15 MB.

### JSON
The same sections as data: metadata, known issues, levers, action log, checks, events, indicator descriptions, the series (`{indicator: {region: [values], "world": [values]}}` with a list of week dates) and the rules text.

### API
- `GET /api/report` → the Markdown report (download as `automation-sim-<date>.md`).
- `GET /api/report.json` → the JSON (`automation-sim-<date>.json`).
- Both take `resolution`: `year` (default), `quarter`, `month` or `week`. Each row is the first week of the period, plus the last week reached.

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
- The yearly Markdown report of a full baseline game is under 330 KB (300 KB until [spec researchers](researchers.md) added a third worker pop), with one row per year plus the last week (test).
- The menu items download the files; the API page lists the routes (the existing docs test); the wiki builds.

## Decided in review
- Both formats hold every indicator for every region; yearly by default (about 300 KB), weekly on request (about 15 MB, too large for a chatbot).
- No reviewer brief or chatbot prompt in the file.
- The rules text and the known issues are included.

## Outcome
Built as specified, in `sim/report.py`, used by the API, the dashboard menu and `sim.run --report`. 34 tests pass (5 new).

- **Size of a full baseline game:** Markdown 291 KB, JSON 580 KB (yearly). Yearly tables label rows by year (the last row by its date) to stay under 300 KB.
- **The automatic checks on the baseline:** all pass; the closest is the wellbeing swing (0.238 in North America, 2042–2043, against the 0.25 limit).
- The dashboard menu has a **Run report** box: Download report (Markdown), Download data (JSON) and a quarterly report.
- The code version (git commit) is filled in where the game runs from a git checkout, and "unknown" otherwise.
