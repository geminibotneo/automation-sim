# Open questions

Mostly gameplay questions, decided in the gameplay discussion.

1. Who pays for R&D: only owners plus the government lever (current), or more?
2. Can owners in one region build in another region? (Currently no.)
3. ~~How is R&D split across technology tracks?~~ **Answered by spec [research](../specs/research.md):** owners spend on research according to the costs it could cut, and split it the same way; technology is regional with spillover.
4. ~~Should benefits be tied to the 2026 wage or a fixed basket rather than the current average wage?~~ **Answered by [spec government](../specs/government.md):** benefits, basic income and the minimum wage are tied to the region's 2026 average wage adjusted for consumer prices.
5. Agent pops with their own decisions and factions: not modelled yet. The pop record format (`/api/state/pops`) is shared by humans and machines to make this easier.
6. ~~How should public spending be set?~~ **Answered by spec [government](../specs/government.md):** real units per person (1 = each region's 2026 real services and health care per person), delivered to everyone equally.
7. ~~Should debt cost something (interest, a limit)?~~ **Answered by spec [government](../specs/government.md):** interest-bearing bonds within a ceiling on debt / GDP.
8. **Who should receive public services:** everyone equally per person (current), or more to people with less income?
9. **Population (built, [spec population](../specs/population.md)).** A review of a full game showed North Americans buying half their food by 2045: with 96% unemployment and benefits tied to a collapsed average wage, people can't afford their basic needs and cut food as much as housing and energy. Planned in two parts:
    - **Who goes short.** Pops are averages, but not everyone in a pop does equally badly. Split each pop's budget into the employed and the jobless, with a spread of incomes within each, so the game knows what *share* of people can't meet their basic needs ([spec population](../specs/population.md)). All basic needs keep the same priority: with food first, people in a famine would give up housing and energy instead, which costs them nothing in the model.
    - **People.** Births and deaths per region from rough current data (children per woman, life expectancy), with three age groups (children, working age, retired) instead of an average age; the working-age share replaces the fixed `participation`. Health care raises life expectancy. **Food shortage raises deaths by how severe it is:** a mild shortage takes a few years off life expectancy, a severe one is a famine. **Only a severe famine cuts births;** hardship in general doesn't (with less help from the state, families and children may matter more, but that change is slower than the game's 25 years).
    - **Migration:** left out for now, later.
10. **Investment that follows demand.** Owners invest a fixed 69% of their income however much the economy can buy, so any tax on owners cuts investment one for one.
11. **Missing levers:** transfers between regions (Africa and South Asia have almost no automation to tax), public ownership or a wealth fund, public house building.
12. **A floor on how far life expectancy can fall** in one step, so extreme runs stay readable.
13. **Jagged machine skills.** Instead of one difficulty per kind of work ([spec worker-pops](../specs/worker-pops.md)), machines would have general skills (mental and physical) with spikes grown by research aimed at them, and each kind of work would draw on some skills.
14. **Any pop can own property.** Owners are a separate pop in code; the idea is that any pop can own capital and, with enough of it, live from dividends.
15. **A robot is an agent with a body.** Robot skill could depend on agent technology (the planning) plus a body and a fast local control layer, instead of its own track; later local models vs. cloud agents.
16. **Office work is slow to adopt** (legacy systems, politics, relationships, liability): an adoption friction separate from what agents can do.
17. **Retraining between specific pops** (e.g. researchers into office work faster than manual workers): pair overrides on top of the entry rate per pop.
18. **Research rework:** labs as capital, capital needs per field, owners investing in research by its recent returns ([spec research](../specs/research.md#open-questions)).
19. **Agent adoption vs. running agents.** Today one agent count grows at most 2% a week, and idle agents are a paid reserve ([decision 55](decisions.md)). A finer model: *adoption* (how much agent work businesses are set up for) grows slowly and fades when unused, while *running agents* spin up and down quickly within it, so idle ones could be shut down without the slow return that broke South Asia. Also: a reserve could cost less than running agents (reserved compute uses little energy), and long-running autonomous agents could count in unemployment statistics.
20. **Stockpiling and warehouses** (draft: [spec stockpiling](../specs/stockpiling.md)): stocks of goods held by owners, warehouses as a building, buying ahead; robot bodies become the first stock.
