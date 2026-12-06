# Buildings and production

Buildings are defined in `data/buildings.yaml`; every recipe is on the [buildings reference page](../reference/buildings.md).

| Building | Outputs |
|---|---|
| farm | food |
| mine | raw_materials |
| power_plant | energy |
| chip_fab | chips |
| data_centre | compute |
| **factory** | clothing, electronics, household_goods, machines, robot_bodies: it chooses its mix |
| medical_centre | health_care |
| service_hub | services |
| construction_yard | construction_points |
| house | housing (rent) |

Each building type has, per region:

- a **capacity**: units of output per week;
- a **recipe** per output: inputs per unit of output, including knowledge and manual work;
- a **build cost** in construction points per unit of capacity;
- a weekly **depreciation** rate.

All buildings belong to the region's owners. The factory chooses its mix by margins, and also makes more of what other producers are short of (see [Owners' decisions](owners.md#factory-output-mix)). The service hub isn't in the original sector list; it stands for retail, hospitality, finance, education and so on, where most human jobs are ([decision 1](../design/decisions.md)).

## How much gets produced
1. **Planned output** per line = capacity × utilization × mix (the mix only matters for the factory). Owners set utilization and the mix (see [Owners' decisions](owners.md)).
2. **Limits:** each line is limited by its scarcest input. The model makes three passes:
    - **goods** limits come from the latest pass;
    - the **labor** limit keeps the tightest value seen, because labor supply is fixed within a week. Otherwise output flips between the plan and near zero ([decision 12](../design/decisions.md)).
3. Production technology lowers every non-labor input by `T_production^−0.3` (see [Technology](technology.md)).

## Building and wearing out
Owners' investment buys construction points; each point adds `1 / build_cost` of capacity. Capacity depreciates every week. Robot investment buys robot bodies instead, which become robots ([Pops](pops.md#agents-and-robots)).
