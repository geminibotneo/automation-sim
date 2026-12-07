# Open questions

Mostly gameplay questions, decided in the gameplay discussion.

1. Who pays for R&D: only owners plus the government lever (current), or more?
2. Can owners in one region build in another region? (Currently no.)
3. ~~How is R&D split across technology tracks?~~ **Answered by spec [0005](../specs/0005-research-follows-costs.md):** owners spend on research according to the costs it could cut, and split it the same way; technology is regional with spillover.
4. ~~Should benefits be tied to the 2026 wage or a fixed basket rather than the current average wage?~~ **Answered by spec [0012](../specs/0012-policies-in-real-terms.md):** benefits, basic income and the minimum wage are tied to the region's 2026 average wage adjusted for consumer prices.
5. Agent pops with their own decisions and factions: not modelled yet. The pop record format (`/api/state/pops`) is shared by humans and machines to make this easier.
6. ~~How should public spending be set?~~ **Answered by specs [0003](../specs/0003-public-services.md) and [0012](../specs/0012-policies-in-real-terms.md):** real units per person (1 = each region's 2026 real services and health care per person), delivered to everyone equally.
7. **Should debt cost something** (interest, a limit), now that governments can run deficits (spec 0003)?
8. **Who should receive public services:** everyone equally per person (current), or more to people with less income?
9. **Population (built, specs [0009](../specs/0009-who-goes-short.md) and [0010](../specs/0010-people.md)).** A review of a full game showed North Americans buying half their food by 2045: with 96% unemployment and benefits tied to a collapsed average wage, people can't afford their basic needs and cut food as much as housing and energy. Planned in two specs, after [spec 0008](../specs/0008-agents-stay-put.md):
    - **Who goes short.** Pops are averages, but not everyone in a pop does equally badly. Split each pop's budget into the employed and the jobless, with a spread of incomes within each, so the game knows what *share* of people can't meet their basic needs ([spec 0009](../specs/0009-who-goes-short.md)). All basic needs keep the same priority: with food first, people in a famine would give up housing and energy instead, which costs them nothing in the model.
    - **People.** Births and deaths per region from rough current data (children per woman, life expectancy), with three age groups (children, working age, retired) instead of an average age; the working-age share replaces the fixed `participation`. Health care raises life expectancy. **Food shortage raises deaths by how severe it is:** a mild shortage takes a few years off life expectancy, a severe one is a famine. **Only a severe famine cuts births;** hardship in general doesn't (with less help from the state, families and children may matter more, but that change is slower than the game's 25 years).
    - **Migration:** left out for now, later.
