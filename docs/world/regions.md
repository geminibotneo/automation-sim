# Regions

The world has 7 regions: North America, Europe, East Asia, South Asia, Latin America, Africa, and Middle East & North Africa. They are defined in `data/regions.yaml` with their population and a symmetric **distance matrix** used for [import surcharges](goods.md#import-surcharge). Starting values per region are on the [regions reference page](../reference/regions.md).

What differs between regions at the start:

- **Population** and its split into owners, knowledge workers and manual workers.
- **Participation:** workers per person; the rest are dependents.
- **Productivity** (`output_per_worker` of each [worker pop](pops.md#worker-pops-are-a-list)): credits of work one worker supplies per week at 2026 wages. This is the 2026 weekly wage. Manual workers' output also sets the region's **living standard**: needs scale with it / 850 (North America = 1; `living_standard_pop` in `data/pops.yaml`).
- **Unemployment in 2026**, which is also the "normal" rate for [wage setting](labor.md#wages).
- Agents and robots already running, and the region's share of world production of each global good.

Regions share world markets for global goods and one worldwide pool of agents, but each has its own wages, regional goods, government and levers.

!!! note "Not modelled yet"
    Countries, migration between regions, and owners building in another region.
