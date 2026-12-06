# 0008: Agents stay where they work

**Status:** done (approved 2026-12-06 with 3% a week)
**Date:** 2026-12-06

## Why
A review of a full game ([run report](0007-run-report.md)) found **one-week crashes**: Africa loses about half its output for a single week, every 2 to 5 weeks, in 2033–34 and again in 2049–50. South Asia and Latin America have milder versions. In the default game Africa falls below 80% of its planned office work in 62 weeks, and to 36% at worst.

The cause:

1. Each week the game works out who does the work in a few passes ([Buildings](../world/buildings.md#how-much-gets-produced)). In each pass, **every agent in the world is placed again from scratch**, wherever it earns most.
2. When there are slightly too few agents to go round, the region where they earn least gets **none**. That is Africa, with its low wages, and it changes from week to week as margins shift.
3. Africa's office workers have mostly retrained into manual work by then, so nobody can cover. Every production line needs office work, so all of them are cut.
4. A later pass gives Africa its agents back, but the game keeps the tightest labor limit found in any pass (added to stop output flip-flopping), so the cut stays for that week.

Real agents don't work that way: a business that deploys agents keeps them on the job, and moving them elsewhere takes time.

The same review found that the world value of `agent_output_per_week` is averaged over **human** office workers. By 2050 those are mostly in poor regions, so the world value (941) falls below the values of the rich regions where most agents work (North America 3,041).

## What changes

### Model
1. **Agents stay put.** Each owner's agents keep last week's placement: at most **3% a week** of the agents an owner has in a region move elsewhere. The rest stay, as long as they are still profitable there and the work is still there; agents beyond the work are freed. New agents, freed agents and the 3% are placed as today, wherever they earn most.

    So about half of the agents in a region can be moved within six months, and a region's agents can't disappear in a week.

2. The placement kept from last week is the same in every pass of the week, so it no longer flips between passes.

Unchanged: robots (they already work only at home), the deployment ramp, and the rule that keeps the tightest labor limit.

### Data and parameters
`data/tech.yaml`: new `agent_move_per_week: 0.03`.

### Indicators
`agent_output_per_week`: the world value is averaged over **agents working in each region**.

### Saves
Old saves have no placement from last week: the first week after loading places agents as today, and they stay put from then on.

### Wiki
[Labor](../world/labor.md) (agents stay put), the indicator description, the decision log, the baseline, [known issues](../design/known-issues.md): add the review's other finding, that people who can't afford their basic needs cut food as much as housing and energy (to be addressed with the population changes in the [open questions](../design/open-questions.md)).

## Tried before writing this spec
Full default games to 2050, by the share of last week's placement that may move each week:

| Moves per week | Weeks Africa is below 80% of its office work | Worst week, any region (office / manual work done) | Largest wellbeing swing after 2040 | Unemployment 2050 (world) |
|---|---|---|---|---|
| 100% (now) | 62 | 36% / 24% (Africa) | 0.238 | 24% |
| 10% | 2 | 79% / 74% | 0.230 | 23% |
| 5% | 0 | 83% / 79% | 0.218 | 24% |
| **3% (proposed)** | **0** | **91% / 87%** | **0.212** | **23%** |

- The leader's technology timing is unchanged (agents 96% in 2034.6, robots 95% in 2037.4), and money is conserved.
- **Regional results move:** North America ends at 43% unemployment instead of 66%, and Europe at 7% instead of 2%. The regional outcomes are sensitive to small changes, as seen in [spec 0006](0006-research-grows-with-profits.md#outcome).

## Done when
- **No more one-week crashes:** in the default game, every region gets at least 85% of its planned office and manual work done in every week (new test).
- The checks of specs 0004–0006 still hold: no hidden labor shortages, wellbeing swings under 0.25 a year after 2040, the leader's agents at 96% between 2031 and 2036, research at least 6% of investment.
- The world `agent_output_per_week` lies between the lowest and highest region values (new test).
- Money is conserved; saves made before this spec load; all tests pass; the wiki builds; the baseline table is updated.

## Open questions for review
1. **How fast agents move:** 3% a week (proposed), or 5% (still no crashes, a bit faster to follow the money)?

## Outcome
Built as specified. 37 tests pass (3 new); money is conserved to about 1e−11; saves made before this spec load and place agents afresh once.

| | result |
|---|---|
| Every region gets at least 85% of its planned work done, every week | ✅ worst week: 91% of office work, 87% of manual work (was 36% and 24%, Africa) |
| No hidden labor shortages | ✅ no region ever does less than half its planned work |
| Wellbeing swings after 2040 under 0.25 a year | ✅ 0.212 (was 0.238) |
| The leader's agents at 96% between 2031 and 2036 | ✅ East Asia, August 2034 |
| Research at least 6% of investment | ✅ |
| World `agent_output_per_week` between the regions' values | ✅ |

**Baseline** ([table](../design/baseline.md)), 2050 against spec 0006: world unemployment 26% at the start of 2050 (was 23%), real GDP 3,331 (was 3,407), real household consumption the same, wellbeing 0.82 (was 0.79), owners' share of income 81% (was 83%). Regions at the end of 2050: North America 43% unemployment (was 67%), Europe 7% (was 2%), Africa 14% (was 24%), Latin America 23% (was 14%). The regional results remain sensitive to small rule changes; this is now a [known issue](../design/known-issues.md).

The run report's labor shortage check now says so when no region ever falls below half its planned work, instead of naming a region with 0 weeks.
