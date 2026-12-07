# Goods and markets

Goods are defined in `data/goods.yaml`; see the [goods reference](../reference/goods.md) for the full list.

| Goods | Market | Used for |
|---|---|---|
| food, energy, raw_materials, chips, compute, clothing, electronics, household_goods, machines, robot_bodies | **global**: one world price | consumption, production inputs, agent and robot running costs, investment |
| services, health_care, housing, construction_points | **regional**: a price per region | consumption, public spending, investment (construction) |
| knowledge_work, manual_work | a **wage** per region | labor inputs (see [Labor](labor.md)) |

Agents sell knowledge work in any region from one worldwide pool, so knowledge work behaves almost like a global market even though each region has its own wage.

## Who buys what, and who gets served first
Demand for a good is the sum of households' baskets, production inputs, public spending, investment, R&D compute, and agent and robot running costs.

**Producers get their inputs first**, together with the **running needs of agents and robots** (compute, energy, machines). Households, the government and investment share whatever is left. A surge in household demand therefore leaves shoppers short instead of shutting factories down or switching machines off ([decisions 14 and 19](../design/decisions.md)). Unsold output is lost: there are no inventories.

The `producer_fill.<good>` indicators show how much of producers' needs was met; below 1, that good is a bottleneck.

## Prices
Each week every price moves towards balancing its market:

```
p ← p · (1 + 0.04 · clip((D − S) / S, −0.3, +0.3))
```

per world market (global goods) or per region (regional goods). The speed and the clip are in `data/params.yaml` (`prices.eta`, `prices.clip`).

## Import surcharge
Buyers of a global good pay

```
p · (1 + 0.03 · import share · average distance)
```

where the import share is how much of the region's demand it doesn't produce itself, and the distance comes from `data/regions.yaml`. The surcharge is income for the importing region's owners (logistics), so no money disappears ([decision 7](../design/decisions.md)).

## Trade
Ten goods are traded on one world market (`scope: global` in `data/goods.yaml`): food, energy, raw materials, chips, compute, clothing, electronics, household goods, machines and robot bodies. Services, health care, housing and construction stay in their region.

A region's **trade** in a good is what it sells to the world market minus what it receives from it ([spec industry-and-trade-view](../specs/industry-and-trade-view.md)): more sold, it **exports** the difference; less, it **imports** it. Values are at world prices; imports also pay the surcharge above. The world market is one pool, so only **net** trade is known: a region either exports or imports each good, never both. Indicators: `exports`, `imports`, `trade_balance` and `net_exports.<good>`. In 2026 every region's trade balances within about 1.5%.

## Consumer prices and inflation
`cpi` is the price of the basic and everyday basket against 2026 (1.0 = 2026 prices). `inflation` compares it with 52 weeks earlier. Machines make goods cheaper to produce, but prices also depend on demand: in the baseline they fall to about 0.6–0.8 of 2026 in the 2040s and swing from year to year.

## Real output
Because one unit of every good is worth 1 credit at 2026 prices, counting the final goods actually delivered gives **GDP at 2026 prices**: `real_gdp`, and `real_consumption` for households' part. When prices fall, `gdp` falls with them even if as much is made; `real_gdp` doesn't. See the [baseline](../design/baseline.md#the-story).
