# Open questions

Mostly gameplay questions, decided in the gameplay discussion.

1. Who pays for R&D: only owners plus the government lever (current), or more?
2. Can owners in one region build in another region? (Currently no.)
3. ~~How is R&D split across technology tracks?~~ **Answered by spec [0005](../specs/0005-research-follows-costs.md):** owners spend on research according to the costs it could cut, and split it the same way; technology is regional with spillover.
4. Should benefits be tied to the 2026 wage or a fixed basket rather than the current average wage?
5. Agent pops with their own decisions and factions: not modelled yet. The pop record format (`/api/state/pops`) is shared by humans and machines to make this easier.
6. ~~How should public spending be set?~~ **Answered by spec [0003](../specs/0003-public-services.md):** a share of all revenue (1 = each region's 2026 share), delivered to people per person.
7. **Should debt cost something** (interest, a limit), now that governments can run deficits (spec 0003)?
8. **Who should receive public services:** everyone equally per person (current), or more to people with less income?
