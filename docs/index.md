# Automation Sim

A grand-strategy-style **economic simulation** of the years 2026–2050, in which human work is gradually taken over by AI agents and robots. The player is an abstract "spirit of progress" who sets government tax and transfer policy and watches the economy react. There is no win condition: the game reports indicators.

**Two players use the same game through one API:**

- **A human**, through the browser dashboard at `http://steamdeck.local:8080`, served by the Steam Deck over the local network.
- **An autonomous AI agent** running on the Deck, through an MCP server (planned, see [milestones](design/milestones.md)).

## How to read this wiki

| If you want to… | Read |
|---|---|
| play | [Getting started](playing/getting-started.md), [The dashboard](playing/dashboard.md), [Levers](playing/levers.md) |
| understand why the economy does what it does | **How the world works**, starting with [Time, money and units](world/units.md) and [The weekly tick](world/tick.md) |
| know what a chart means | [Indicators and events](indicators.md) |
| look up an exact number | **Reference**: generated from the game's data files, so it is always current |
| connect a program or agent | [API](dev/api.md) |
| change the game | [Changing the game (specs)](dev/specs-process.md) and the [decision log](design/decisions.md) |

## Where the truth lives

- **The code and the data files in `data/` are the source of truth.** The *How the world works* pages explain them and the reasons behind them.
- The **Reference** pages are generated from `data/` and the code each time the game is deployed. They can't go out of date.
- The hand-written pages are kept in sync by the change process: every change in behaviour starts as a [spec](specs/index.md), and the same commit updates the code, the tests and this wiki. Tests check that every lever, indicator and API route is documented.

## In the current version

- 7 world regions, aggregated pops, market economy, weekly ticks.
- Agents and robots are **pops** that sell labor and belong to the owners (capitalists) of a region.
- Technology driven by R&D, so automation growth emerges from the economics.
- Tax, transfer and wage levers, globally or per region.
- Indicators recorded every week, events, save/load, repeatable runs.

**Not yet in the game:** countries, firms, logistics as a sector, exchange rates and monetary policy, human population growth, win conditions, limited information, measures to keep the agent and the human on equal footing, migration between regions, factions and pop politics.
