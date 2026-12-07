# 0013: Deaths you can see

**Status:** done (asked for directly on 2026-12-07, so built without a separate review)
**Date:** 2026-12-07

## Why
Since [spec 0010](0010-people.md), going without costs lives, but the dashboard hardly shows it. Deaths appear only as a rate (millions a year) in one overview tile and inside the famine warning, which disappears when the famine ends. The world map can't show deaths or life expectancy at all, and it opens on unemployment.

This hides the worst outcomes, and makes some look good. When people die, fewer are left to be jobless, so unemployment falls. In the default game North America's unemployment drops from 56% in 2043 to 4% in 2049, mostly because people died. A saved game at 2051 shows the world population down from 7.2 bn to 2.0 bn and life expectancy at 9 years, while the map shows a calm 13–19% unemployment in every region.

## What changes

### Indicators
- `hardship_deaths_total`: deaths from hardship since the start of 2026, in millions: the running sum of `deaths_from_hardship` week by week.
- `hardship_deaths_share`: the same as a share of the region's 2026 population, so regions of different sizes compare.

Both are in `/api/metrics`, the run report and the overview API.

### Dashboard
- **World map:** two new views, **Deaths** (share of the 2026 population who died from hardship) and **Life exp.** (life expectancy). The region tooltip adds the population against 2026 and the deaths from hardship since 2026.
- **Overview** (world and region): a tile **Died from hardship since 2026**, with the share of the 2026 population.
- **A standing warning** once deaths from hardship pass 0.5% of the 2026 population. It stays after a famine ends, and says that unemployment and the going-without shares count only the people still alive.
- **The summary line** at the top of the overview adds deaths from hardship since 2026 once there are any.
- **Charts:** *Deaths from hardship since 2026 (millions)*.

### Events
`hardship_deaths`: deaths from hardship pass 0.1%, 1%, 5%, 10% and 20% of the 2026 population, worldwide and per region.

### Saves
Old saves load. The running total starts from the deaths from hardship in the save's history.

### Wiki
[The dashboard](../playing/dashboard.md), [People](../world/people.md) (the new indicators), `data/metrics.yaml`.

## Done when
- **The total adds up (test):** `hardship_deaths_total` equals the sum of the weekly deaths from hardship, and the share is that total over the 2026 population.
- **Old saves (test):** a save without the new indicators loads, and its total starts from its history.
- **The event fires** in the default game.
- **The dashboard** shows both map views, the tile, the warning, the chart and the tooltip lines.
- All tests pass; the wiki builds.

## Outcome
Built as specified. 56 tests pass (3 new); the wiki builds in strict mode. Checked in a browser on a game played to December 2046: both map views, the tooltip lines, the tile, the standing warning, the chart and the events all show, and the console is clean.

**Default game, 2026–2050:** 416 million deaths from hardship, 5.8% of the 2026 population (spec 0010's figure was about 415 million). 22 `hardship_deaths` events fire.

| | died from hardship | share of 2026 population | unemployment 2050 | population vs. peak |
|---|---|---|---|---|
| North America | 43 M | 11.2% | 1% | 90% |
| Europe | 15 M | 2.5% | 18% | 90% |
| East Asia | 143 M | 8.4% | 42% | 83% |
| South Asia | 53 M | 2.6% | 17% | 100% |
| Latin America | 12 M | 1.9% | 33% | 100% |
| Africa | 132 M | 10.6% | 21% | 100% |
| Middle East | 17 M | 3.1% | 33% | 100% |

North America makes the case for this spec: the lowest unemployment in the world in 2050, and the highest share of its people dead from hardship.

Differences from the plan:
- **The map tooltip also shows life expectancy,** and the overview API now includes `population_vs_peak`, which the warning uses.
- **Famine and population-fall events are now coloured** as bad news in the Events tab. Since spec 0010 they had the default colour.
