# Needs and wellbeing

Needs are defined in `data/needs.yaml`; the numbers are on the [needs reference page](../reference/needs.md).

Each person has weekly needs for the reference living standard (North America), scaled per region by `prod_manual / 850`. Owners need 3× the basket.

1. **Basic:** food, housing, health_care, energy.
2. **Everyday:** clothing, household_goods, electronics, services, compute.
3. **Luxury:** whatever money is left after tier 2, spent by fixed weights (mostly services and housing).

**Public services** (health care and services bought by the [government](government.md#public-services-reach-people)) count first: each person's share is taken off their needs before they shop.

Pops then buy **tier by tier** until their budget runs out: first the rest of the basic tier, then the everyday tier, then luxury.

## Wellbeing

```
wellbeing = 0.6 × basic met + 0.3 × everyday met + 0.1 × luxury
```

"Met" counts what people actually got, so shortages lower it even when people could pay. Wellbeing is smoothed over time (`households.wellbeing_smoothing`), so it reacts over weeks rather than at once. The weights are in `data/needs.yaml`.

## Discontent
**Discontent** is derived from low wellbeing and from a recent *fall* in wellbeing (people compare with how they lived a while ago). It is an indicator only; it doesn't change behaviour yet. Factions and pop politics are not modelled.
