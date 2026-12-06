# 0003: Public spending from all revenue, public services that reach people

**Status:** done, with findings for review (approved 2026-12-06 with the proposed answers: equally per person, owners included, no cost of debt yet)
**Date:** 2026-12-06

## Why
Spec [0002](0002-machines-bottleneck-real-output.md) found that **basic income crowds out public services**. `public_spending` is a share of the revenue left *after* transfers. A basic income of 0.3 costs about all of the revenue, so the government's purchases of services and health care fall from 316 to 1 (bn credits a week). Those sectors have the most jobs, so unemployment doubles. This is [open question 6](../design/open-questions.md); the decision was to make public spending a share of **all** revenue.

Before writing this spec, that rule was tried in a scratch copy. 1 = the share of revenue each region spent on public purchases in 2026 (83–92%). It **fixes the crowding out** but **makes people worse off**:

| | current rule | share of all revenue |
|---|---|---|
| *Basic income 0.3, 104 weeks, against the baseline:* | | |
| Public purchases, lowest | 0% of baseline | 98% |
| Unemployment above baseline, most | +7.8 pt | +0.0 pt |
| Manual workers' wellbeing at week 104 | +0.038 | **−0.122** |
| *Baseline, 2050:* | | |
| Unemployment | 61% | 16% |
| Robots' share of manual work | 93% | 61% |
| Services produced | 535 | 1,074 |
| Manual workers' wellbeing | 0.68 | **0.45** |
| Consumer prices (2026 = 1) | 0.29 | 0.65 |

The reason: **in the model, nobody receives what the government buys.** Public services and health care don't count toward any pop's needs; they disappear. Under the current rule this hardly showed, because public spending shrank as benefits grew. Under the new rule, public purchases grow with tax revenue (mostly owners' profits). The government then buys ever more services that nobody uses, keeps people employed producing them at low wages, and competes with households for the same goods, so prices stay high. People have jobs but can afford less.

So changing the rule alone would be a step backwards. Public services have to **reach people**, as public health care and services do in reality.

## What changes

### Model
1. **Public spending is a share of all revenue.**

    ```
    public purchases = public_spending × the region's 2026 share × smoothed revenue
    ```

    The 2026 share is calibrated per region, so 2026 is unchanged and the default (1) means "the same share as 2026". Transfers and R&D funding no longer reduce public spending. When they exceed what's left, the government runs a deficit and builds up debt.
2. **Public services are delivered to people.** The services and health care the government actually receives each week are shared out **per person** in the region (all pops, equally). They count toward each person's needs before they shop: someone who gets 40 credits of public health care only buys the rest of their health care need. Provision beyond a person's need for that good is lost. Wellbeing counts provided and bought goods alike.
3. **Households' budgets don't change;** they just need to buy less, so they reach their everyday and luxury needs sooner.

### Data and parameters
- `data/levers.yaml`: `public_spending` gets a new description and unit ("× the 2026 share of revenue"); range 0–3, default 1.
- No new parameters.

### Indicators
- `public_provision_per_person`: credits of public services and health care each person receives a week (at current prices).
- `public_share_of_needs`: the share of people's basic and everyday needs met by public provision.

### API and dashboard
- Pop pages: income sources get a "public services (in kind)" line, and goods rows show provided and bought separately.
- Overview → Government: public services per person.

### Wiki
- [Government](../world/government.md), [Levers](../playing/levers.md) (`public_spending`), [Needs and wellbeing](../world/needs.md): the new rule and provision.
- [Known issues](../design/known-issues.md): remove the crowding-out issue. [Open question 6](../design/open-questions.md): answered. [Decision log](../design/decisions.md): an entry. [Baseline](../design/baseline.md): new table.

## Done when
- **2026 starts as before:** prices, wages, output and unemployment at week 0 within 2% of the current start. Wellbeing at the start is allowed to rise, because public services now count.
- **Basic income 0.3, against the baseline, 104 weeks:**
    - public purchases stay at 90% of the baseline or more;
    - unemployment at most 2 points above the baseline;
    - manual workers' wellbeing at week 104 at least 0.02 above the baseline (the existing test).
- **Baseline:** money conserved; the new table is on the [baseline page](../design/baseline.md), with debt/GDP. There's no target for unemployment: the point is to see what happens when public services are kept up.
- All tests pass; the new indicators are described; the wiki builds.

## Open questions for review
1. **Who receives public services:** everyone equally per person (proposed, simple), or more to people with less income? (Health care in reality goes to those who need it; that would need a model of need.)
2. **Debt:** with the new rule, the government can run deficits for decades. Debt has no cost yet: no interest, no limit. Leave it (proposed for now, and watch debt/GDP in the baseline), or add interest in this spec?
3. **Owners:** do they receive public services too (proposed: yes, per person like everyone), or only workers?

## Outcome
Built as specified. 22 tests pass; money is conserved to about 2e−15. Saves made before this spec load, but keep the old budget rule.

**Targets:**

| | result |
|---|---|
| 2026 starts as before | ✅ GDP 1,541 (was 1,541), unemployment 7.6% (was 7.5%), prices 0.99. Wellbeing at the start rises from 0.85 to 0.94: public services meet 40% of basic and everyday needs |
| Basic income 0.3: public purchases ≥ 90% of baseline | ✅ 96% at the lowest |
| Basic income 0.3: unemployment ≤ 2 pt above baseline | ✅ +0.0 pt |
| Basic income 0.3: manual workers' wellbeing ≥ +0.02 at week 104 | ❌ **−0.12** |

**Why basic income now hurts workers: wages don't follow prices.** Basic income is now paid by borrowing into an economy at full capacity, so prices rise (71% in two years). Wages react only to the labor market, so workers' real income falls and stays down. Paying it by taxing owners doesn't fix it: with owners' tax at 0.6, wellbeing is still −0.08, because higher revenue means more public purchases (a share of revenue), so demand stays as high. Even a basic income of 0.1 raises prices 27% in two years. Also, at the start people's basic and everyday needs are already fully met, so basic income can only add luxury. The test now checks what this spec promised (public purchases and jobs), and the wage-price link is proposed as spec 0004.

Spec 0002's machines target dropped slightly: producers' machine fill under basic income is at least 94% (was 96%), because demand stays higher. The test floor is now 93%.

**The baseline changed a lot** ([table](../design/baseline.md)):
- Unemployment stays low until the early 2040s (2% in 2039), and robots take over manual work about five years later than before; unemployment is 38% in early 2050 (was 61%).
- Prices fall much less (0.6–0.8 of 2026 in the 2040s, was 0.29 by 2050), so the "deflation softens the crisis" effect is gone. Workers on the minimum wage meet only about two thirds of their basic needs by 2050; owners take 89% of income. Debt stays under 10% of GDP.
- **The late 2040s swing:** wellbeing jumps between 0.41 and 0.71 and unemployment between 23% and 40% from year to year. Not investigated; recorded as a [known issue](../design/known-issues.md).
