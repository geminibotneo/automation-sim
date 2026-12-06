# 0006: Research also grows with owners' profits

**Status:** done (approved 2026-12-06 with rule A and the proposed answers)
**Date:** 2026-12-06

## Why
Since [spec 0005](0005-research-follows-costs.md), owners' research budget follows the bills research could cut: knowledge work, manual work and goods inputs. Once agents make office work cheap, the knowledge bill falls by 70%, so research falls from 6% to about 2% of owners' investment, while owners' share of income rises to 84%. A richer owner class puts *less* into research. That's a [known issue](../design/known-issues.md), and the decision (2026-12-06) is that research should also grow with owners' profits.

The **split** between agent, robot and production research keeps following the bills; only the **size** of the budget changes.

## Rules tried
Before writing this spec, three rules were run to 2050 in a scratch copy (default levers):

| Rule | Agents 96% (leader) | Robots 95% (leader) | Research, % of investment 2035 / 2050 | Unemployment 2051 | Wellbeing 2051 | Real GDP 2051 | Largest 1-year wellbeing swing after 2040 |
|---|---|---|---|---|---|---|---|
| **Now** (spec 0005): bills only | 2035.9 | 2039.4 | 2.9 / 1.9 | 26% | 0.80 | 3,430 | 0.19 |
| **A. Floor:** at least 6% of investment, more if the bills grow faster | 2034.7 | 2037.4 | 6.0 / 6.0 | 24% | 0.79 | 3,668 | 0.24 |
| **B. Half and half:** budget grows with √(bills) × √(investment) | 2035.2 | 2038.4 | 4.1 / 3.2 | 31% | 0.67 | 3,275 | 0.30 |
| C. Profits only: 6% of investment (before spec 0005) | same as A | | | | | | |

- **A and C come out the same.** In the baseline the bills never grow faster than owners' investment, so the floor always binds: research stays at 6% of investment. The bills still decide the split, and they would lift research above 6% in a game where costs grow faster than profits (for example with high wages or minimum wages).
- **B is worse on every count** and breaks spec 0004's limit on wellbeing swings (0.30 against 0.25).
- With A, technology arrives a year or two earlier than now, real output is 7% higher, and wellbeing is about the same.

## What changes

### Model
**Proposed: rule A.**

```
research budget = max( 2026 budget × Σ_track base share × (bill / 2026 bill),   6% × investment )
```

kept between 1% and 30% of investment, as before. The split over the tracks is unchanged.

So owners always put at least the 2026 share of their investment into research, and research grows with their profits. When the costs research could cut grow faster than their profits, research grows faster than that.

### Data and parameters
`investment.rd_share` (0.06) becomes the floor as well as the 2026 share. No new parameters.

### Indicators, API, dashboard
No change: `research_share` shows the result.

### Wiki
[Technology](../world/technology.md#who-pays-for-research), [Owners](../world/owners.md), the decision log, the baseline, known issues (remove "research shrinks while owners get rich").

## Done when
- **2026 starts as before** (within 2% at week 0; research 6% and 40/30/30).
- **Research never falls below 6% of investment** in the baseline (new test, replacing nothing).
- **Spec 0005 and 0004 checks still hold:** the leader's agents reach 96% between 2031 and 2036; minimum wage 0.9 in Europe pulls its research towards robots; no region's wellbeing changes by more than 0.25 within a year after 2040 (A gave 0.24, close to the limit).
- Baseline table updated; all tests pass; the wiki builds.

## Open questions for review
1. **Rule A, B or something else?** Proposed: A, for the results above. Its downside: in the default game the bills never lift research above 6%, so the market part is only the split. Different policies can change that.
2. **Research as a real investment choice.** A fuller market rule would let owners compare research with buildings and robots by expected return, as they already compare buildings with robots. That needs an estimate of what research is worth (the cost it cuts, for how long, shared with others by spillover) and is a bigger change. Proposed: not now; revisit if A feels too mechanical.
3. **The wellbeing swing of 0.24** is close to the 0.25 limit. Proposed: keep the limit and watch it; if a later change breaks it, look at the swings rather than raise the limit.

## Outcome
Built as specified (rule A). 29 tests pass (1 new); money is conserved. Saves load unchanged.

| | result |
|---|---|
| 2026 starts as before | ✅ GDP 1,540, real GDP 1,546, unemployment 7.7%, prices 0.99, research 6% split 40/30/30 |
| Research never below 6% of investment | ✅ (test); above it only in Africa (up to 8.9%) and Latin America (up to 6.3%) for a while |
| Leader's agents reach 96% between 2031 and 2036 | ✅ late 2034 (spec 0005: late 2035) |
| Minimum wage 0.9 in Europe pulls its research towards robots | ✅ |
| Wellbeing swings after 2040 under 0.25 a year | ✅ 0.24 (close to the limit, as expected) |

**Baseline** ([table](../design/baseline.md)), 2050 against spec 0005: robots can do 95% of manual work in the leading region in mid-2037 (was 2039), real GDP 3,407 (was 3,203), unemployment 23% (same), wellbeing 0.79 (was 0.80). Europe ends with 2% unemployment instead of 42%, with robots doing 34% of its manual work; North America and East Asia automate further (85% and 73%) and end at 67% and 37%. Why Europe diverges this much from one small rule change hasn't been traced yet; the regional results are sensitive.
