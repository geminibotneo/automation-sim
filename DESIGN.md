# Automation Sim — MVP Technical Design

*Working title. Draft 3, 2026-12-06. This draft describes the game **as built**: where it and the code disagree, the code (with the data files in `data/`) is right and this document needs fixing. Section 14 records the decisions made while building, and why. Gameplay is designed in a separate conversation; this document covers the technical side.*

**Change process from here on:** every change in behaviour gets a short specification first (see section 15), and the same commit updates the code, the tests and this document.

---

## 1. What we are building

A grand-strategy-style **economic simulation** of the years 2026–2050, in which human labor is progressively replaced by AI agents and robots. The player is an abstract "spirit of progress" who controls government tax and transfer policy and watches the economy react. There is no win condition: the game reports indicators.

**Two players use the same game through one API:**
- **The human**, through a browser dashboard on their computer, served by the Steam Deck over the local network.
- **An autonomous Gemini agent** running on the Deck, through an MCP server (not built yet, milestone 5).

### MVP scope
- 7 world regions, aggregated pops, market economy, weekly ticks.
- Agents and robots modeled as **pops** that sell labor, owned by the owners (capitalists) of a region.
- Technology driven by R&D, so automation growth emerges from the economics.
- Tax, transfer and wage levers, globally or per region.
- Indicators recorded every tick, events, save/load, repeatable runs.

### Not in the MVP
Countries, firms, logistics as a sector, exchange rates and monetary policy, human population growth, win conditions, limited information, measures to keep the agent and human on equal footing, migration between regions, factions and pop politics.

---

## 2. Architecture

```
 Your computer (browser)                  Steam Deck
 ┌─────────────────────────┐            ┌─────────────────────────────────────────────┐
 │ http://steamdeck.local:8080 ──LAN────▶ game server (one Python process)            │
 │ dashboard: map, panels, │◀─WebSocket─│   ├─ simulation core (NumPy, no I/O)       │
 │ charts, levers, menu    │            │   ├─ clock (pause / speed / advance N)      │
 └─────────────────────────┘            │   ├─ HTTP + WebSocket API  → 0.0.0.0:8080   │
                                        │   └─ MCP server (planned)  → 127.0.0.1:8081 │
                                        │                                ▲            │
                                        │  gemini-agent.service ─────────┘            │
                                        └─────────────────────────────────────────────┘
```

- **Simulation core** (`sim/`): Python 3.13 + NumPy. No networking or clock. `World.step(changes)` advances one week. Runs headless for tests and batch runs; a full 2026–2050 game takes about 10 s on the Deck.
- **Game server** (`server/`): FastAPI + uvicorn. Owns the single running world and the clock. Serves the dashboard, the REST API and a WebSocket with live updates on `0.0.0.0:8080`.
- **Dashboard** (`web/`): a static page (HTML, CSS, plain JavaScript, no build step) that uses only the public API.
- **Deployment:** `~/automation-sim` on the Deck with a Python virtual environment, run by the systemd user service `automation-sim.service` (`deploy/automation-sim.service`, restarts on failure, user lingering enabled). Port 3000 on the Deck belongs to the agent's own dashboard. **Deploying:** commit, then `./deploy.sh` pushes to the Deck's git checkout of `~/automation-sim` and restarts the service; only committed code reaches the Deck.
- **The game holds one running world.** Everyone connected sees and acts on the same game.

---

## 3. Model

### 3.1 Units
- **Time:** 1 tick = 1 week. 2026-01-01 to 2050-12-31 (about 1,300 ticks), after a 156-week settle-in period (section 3.9).
- **Money:** one global currency, "credits". No exchange rates.
- **Goods:** 1 unit of a good costs 1 credit at 2026 prices, so recipe coefficients are cost shares. Quantities and money are in **billions per week** in the code.
- **Pops:** millions of people, or millions of agent / robot units.
- **Per-person values** (incomes, needs) are in credits per person per week.

### 3.2 Regions
North America, Europe, East Asia, South Asia, Latin America, Africa, Middle East & North Africa (`data/regions.yaml`, with population and a symmetric distance matrix).

### 3.3 Goods (`data/goods.yaml`)

| Good | Market | Used for |
|---|---|---|
| food, energy, raw_materials, chips, compute, clothing, electronics, household_goods, machines, robot_bodies | **global** | consumption, production inputs, agent and robot upkeep, investment |
| services, health_care, housing, construction_points | **regional** | consumption, public spending, investment (construction) |
| knowledge_work, manual_work | regional wage per region | labor inputs |

Agents sell knowledge work in any region (one worldwide pool, section 4.4), so knowledge work behaves globally even though each region has its own wage.

### 3.4 Buildings (`data/buildings.yaml`)

| Building | Outputs |
|---|---|
| farm | food |
| mine | raw_materials |
| power_plant | energy |
| chip_fab | chips |
| data_centre | compute |
| **factory** | clothing / electronics / household_goods / machines / robot_bodies (chooses its mix) |
| medical_centre | health_care |
| service_hub | services |
| construction_yard | construction_points |
| house | housing (rent) |

- Each building type has a **capacity** per region (units of output per week), a recipe per output (inputs per unit of output), a **build cost** in construction points per unit of capacity, and a weekly **depreciation** rate.
- All buildings belong to the region's owners.

### 3.5 Pops (`data/pops.yaml`)

| Pop | Sells | Income | Notes |
|---|---|---|---|
| **capitalists** ("owners") | — | production profits, agents' and robots' earnings, logistics income | about 1% of people; fixed |
| **knowledge_workers** | knowledge work | wages if employed, unemployment benefit if not, basic income | has an **employment rate** |
| **manual_workers** | manual work | same as knowledge workers | has an **employment rate** |
| **agents** | knowledge work × q_agent | earnings go to their owners | one unit = one running agent instance |
| **robots** | manual work × q_robot | earnings go to their owners | built from robot_bodies |

- **There is no separate "unemployed" pop.** Each worker pop has `N` (people) and `emp` (people in households whose worker has a job). Employment rate = `emp / N`. Jobless people stay in their pop; their income is benefits instead of wages, so a pop's needs and wellbeing reflect the mix of both.
- `participation` (per region) = workers per person; the rest are dependents.
- **Human population is fixed** per region. People only move between the two worker pops through retraining (section 4.8).
- Agents are counted where their owners live, even when they work elsewhere.

### 3.6 Needs (`data/needs.yaml`)
Weekly needs per person for the reference living standard (North America), scaled per region by `prod_manual / 850`. Owners need 3× the basket.
1. **Basic:** food, housing, health_care, energy
2. **Everyday:** clothing, household_goods, electronics, services, compute
3. **Luxury:** whatever money is left after tier 2, spent by fixed weights (mostly services and housing).

Pops buy tier by tier until the budget runs out. **Wellbeing** = 0.6 × basic met + 0.3 × everyday met + 0.1 × luxury, where "met" also accounts for shortages; it is smoothed over time. **Discontent** is derived from low wellbeing and from a fall in wellbeing; it is an indicator only.

### 3.7 Technology (`data/tech.yaml`)
Three global tracks, each a level T starting at 1:

```
ΔT = rate · (RD / RD_2026)^α · T^β · (1 − T / T_max)       per week
```

R&D spending (owners' investment share plus the government lever) buys knowledge work and compute; each track gets a fixed share of it.

| Track | Drives | Main curves |
|---|---|---|
| agent (T_max 30) | agents | output per agent `q = 0.05 · T^1.51`; compute per agent `50 · T^−0.7`; capability `φ = 1 / (1 + exp(−3.82 · (ln T − ln 2.94)))` |
| robot (T_max 30) | robots | output per robot `q = 0.3 · T^0.53`; compute `40 · T^−0.5`; body cost `100,000 · T^−0.6`; capability `φ = 1 / (1 + exp(−2.70 · (ln T − ln 3.88)))` |
| production (T_max 2.5) | all recipes | non-labor inputs × `T^−0.3` |

- **Capability φ** is the share of knowledge (or manual) work machines can do. Both reach 1.0: there is no permanent "humans only" share.
- In the baseline, **one agent does one knowledge worker's work around 2034**, rising to 8.5 by the early 2040s. Agent capability passes 96% around 2033. **One robot does one manual worker's work around 2037**, rising to 1.8. Robot capability passes 95% around 2037.
- Agents can work on R&D, which feeds back into agent tech.

### 3.8 Levers (`data/levers.yaml`)
Each lever has a **global value** and optional **per-region overrides**.

| Lever | Range | Default | Effect |
|---|---|---|---|
| `income_tax[capitalists / knowledge_workers / manual_workers]` | 0–0.9 | 0.30 / 0.22 / 0.15 | tax on that pop's income (owners: on profit) |
| `automation_tax[agents / robots]` | 0–0.9 | 0 / 0 | tax on what agents / robots earn, before it reaches their owners |
| `unemployment_benefit` | 0–1.5 | 0.4 | weekly benefit per jobless worker, × the region's current average wage |
| `minimum_wage` | 0–1 | 0.3 | lowest weekly wage, × the region's **2026** average wage |
| `basic_income` | 0–1.5 | 0 | weekly payment to every worker-pop person, × average wage × participation |
| `rd_funding` | 0–0.5 | 0.02 | government research budget, × tax revenue |
| `public_spending` | 0–3 | 1.0 | government purchases of services (60%) and health care (40%), × the revenue left after transfers and R&D. 1 = balanced budget; above 1 = deficit |
| `retraining_subsidy` | 0–1 | 0 | speeds up retraining |

Levers take effect at the next tick. The UI, the API and the rules text are all generated from this one file.

### 3.9 Calibration and settle-in
The 2026 start is solved, not hand-set:
- Owner income is pinned at 0.6 × the wage bill.
- Each region's production of global goods is scaled until its trade roughly balances.
- Labor needs per unit of output are scaled per region so that starting jobs match the starting workforce.
- Building capacities are set so that every line runs at 95% utilization.

Then the world runs **156 weeks with technology and automation frozen** (robots only replace retirements), so prices and wages settle before 2026. Decisions in section 4.3 are measured against the "normal" margins and returns at this point.

---

## 4. The tick, in order

### 4.1 Apply actions
Queued lever changes take effect and are written to the action log.

### 4.2 Technology
Last week's R&D advances each track (section 3.7). Agent and robot numbers (q, compute, φ, body cost) are recomputed.

### 4.3 Owners' decisions (per region)
Every decision uses last week's prices and moves only partway per week. Each production line and investment option has a **normal margin / return** from the calibrated start, and decisions react to the difference from normal.
1. **Utilization:** `target = 0.95 + 3 · (margin − normal margin)`; utilization moves 10% of the way each week.
2. **Factory output mix:** `target mix ∝ normal mix · exp((margin − normal) / 0.05)`; moves 3% of the way each week.
3. **Agents:** owners add agents (up to 2% a week) while agents earn more than they cost and there is knowledge work they could do. Growth slows as the agent count nears that amount; idle agents are slowly shut down.
4. **Budgets:**
   - Workers spend `(1 − savings rate) × smoothed income + 2% of savings`. Savings rates: knowledge 8%, manual 4%.
   - Owners consume 30% and invest 65% of their smoothed net income, plus 2% of their cash per week split the same way.
5. **Investment:** 6% goes to R&D. The rest goes to building types and robots **in proportion to their existing capital**, tilted by `exp((smoothed ROI − normal ROI) / 0.03)`, capped at e^±4. Building money buys construction points; robot money buys robot bodies.
6. **Government plan:** R&D funding and public spending from the smoothed revenue (section 3.8).

### 4.4 Labor
- **Agents are one global pool**, deployed region by region where they earn most. An agent earns `q · prod_k[region] · wage[region]` and costs its compute and energy.
- **Robots** work in their owners' region and cost compute, energy and machines.
- **Deployment ramp:** machines are fully deployed once they earn 20% more than their running cost, partly between 0 and 20%, not at all below. Machines don't all switch on or off at once.
- In each region machines can take at most `φ` of the work demanded.
- **Employed humans fill the rest**, up to the capacity of the people currently employed. Hiring and layoffs happen in section 4.8.
- If labor is short, output falls to what the available labor allows (section 4.5).

### 4.5 Goods and production
- Planned output per line = capacity × utilization × mix.
- Demand = households' baskets + production inputs + public spending + investment + R&D compute + agent and robot upkeep.
- **Producers get their inputs first**; households, government, investment and upkeep share what is left. A demand surge therefore leaves shoppers short, instead of shutting factories down.
- **Output limits:** three passes. Each line is limited by its scarcest input. Goods limits come from the latest pass. The labor limit keeps the tightest value seen, because labor supply is fixed within a week; otherwise output flips between the plan and near zero.
- Unsold output is lost (no inventories).

### 4.6 Income and government
- **Workers:** wages of the employed, minus income tax; **unemployment benefit** = lever × the region's current average wage, per jobless worker; basic income.
- **Owners:** sales − input costs − wages + agents' and robots' earnings − automation tax − machine running costs + logistics income, minus income tax on profit. Agents' earnings are shared out by where agents are owned.
- **Government** (per region): revenue = income taxes + automation tax. Spending = transfers + R&D funding + public spending. The balance changes the government's cash; negative cash is debt.
- **Money check:** money only moves between pops, owners and governments; total money stays constant to rounding (checked every tick, about 1e−12 relative).

### 4.7 Prices and wages
- **Goods:** `p ← p · (1 + 0.04 · clip((D − S) / S, ±0.3))`, per world market or per region.
- **Wages:** `w ← w · (1 + 0.02 · clip((D − supply) / supply, ±0.3))`, where supply = employed humans + machine labor + **jobless workers above the region's 2026 unemployment rate** (wage competition).
- **Minimum wage:** wages never fall below `minimum_wage × the region's 2026 average wage`. Below that, jobless people stay jobless instead of undercutting machines.
- **Import surcharge:** buyers of a global good pay `p · (1 + 0.03 · import share · average distance)`. The surcharge is income for the importing region's owners (logistics), so no money disappears.

### 4.8 Employment and pops adapt
- **Layoffs:** 4% a week of employed people beyond the jobs that were actually worked.
- **Hiring:** 8% a week of open jobs, filled from the pop's own jobless. Open jobs are counted at the output goods allow (ignoring the labor shortage itself), so a labor shortage leads to hiring instead of a permanent cut.
- **Retraining:** jobless people switch pop when the other kind of work has open jobs that the pop can't fill (0.3% a week to knowledge work, 2% to manual work, faster with the retraining lever). Their savings move with them.
- **Wellbeing** is updated (section 3.6).

### 4.9 Build, retire, record
- Construction points become capacity; capacity depreciates. Robot bodies become robots; 0.2% of robots retire each week.
- Indicators are recorded and events checked (section 6).

---

## 5. API and dashboard

### 5.1 REST and WebSocket (`server/app.py`)

```
GET  /api/state/overview?region=      headline numbers + summary text
GET  /api/state/map                   per-region summary for the map
GET  /api/state/regions               region ids and names
GET  /api/state/regions/{region}      pops, automation, labor, industries, prices, government, levers
GET  /api/state/pops?region=          every pop (humans, agents, robots) in one record format
GET  /api/state/markets               prices, supply, demand
GET  /api/metrics                     list of indicator names
GET  /api/history?metric=&region=&from=&to=&points=
GET  /api/history/multi?metrics=a,b&region=&points=
GET  /api/events?since=&limit=
GET  /api/briefing?since=             what changed since a given week (for agents)
GET  /api/rules                       model rules, generated from the data files (plain text)
GET  /api/levers      POST /api/levers  {changes:[{lever, value, key?, region?}]}  (value null removes an override)
GET  /api/time        POST /api/time    {action: pause|resume|speed|advance, value}
GET  /api/saves       POST /api/save {name}   POST /api/load {name}   POST /api/new {seed}
WS   /ws                              time, tick, levers, loaded, new_game, finished messages
GET  /docs                            generated API documentation
```

Errors are HTTP 400/404 with a `detail` message. Most responses include a short `summary` text.

### 5.2 Dashboard (`web/`)
- **Top bar:** date, play/pause (space), 5 speeds, +1 week, +1 year, world headline numbers, menu.
- **World map:** stylised regions coloured by a chosen indicator; per region a label, a ring of employed / jobless humans / agents / robots, and icons of its top industries. Hover for details, click to select.
- **Side panel tabs** (world or selected region):
  - Overview: headline numbers, jobs split between machines and humans, wages, government.
  - Pops: treemap of all pops (humans and machines) with a minimum tile size, a clickable list, and a page per pop (income sources, needs met, goods bought, charts).
  - Industry: a card per building type.
  - Charts: people and machines, employment, wages, GDP, income shares, wellbeing, machines' share of work, prices per good, inflation.
  - Markets, Policy (levers with regional overrides), Events.
- **Menu:** new game with seed (restart), save, load, links to the API docs, rules and briefing.

### 5.3 MCP for the agent (planned, milestone 5)
Same concepts as REST: `get_briefing`, `get_overview`, `get_region`, `get_pops`, `get_markets`, `get_history`, `get_levers` / `set_levers`, time control, save / load, `get_rules`. Every response is compact JSON with a short `summary`. Open decisions: shared or separate game for the agent, whether it may advance time, how `gemini-agent.service` connects.

---

## 6. Indicators and events

**Indicators** (per tick, per region and world; `GET /api/metrics` lists them all):
- agents, robots, deployed agents and robots, `automated_share` (machines per human worker), `agent_work_share`, `robot_work_share`
- knowledge_workers, manual_workers, unemployed, `employment_rate.<pop>`, unemployment_rate, human_workforce
- gdp, gdp_per_capita, wages and wage indices, labor / capital / automation income, wage_share, owner_income_share, gini
- `income_per_person.<pop>`, `wellbeing.<pop>`, wellbeing, discontent
- government revenue, spending, transfers, balance, debt, debt_to_gdp
- cpi, inflation (vs. a year ago), price / supply / demand per good, factory output per good
- tech levels, capabilities, agent cost and output, capacity per building, money_check

**Events** (`data/events.yaml`, fire once per threshold and region): machines pass 1% … 500% of the human workforce; unemployment passes 10/20/30/50%; wellbeing falls below 0.6/0.45/0.3; debt passes 100/200/400% of GDP; knowledge or manual wages fall to 50/25/10% of 2026.

---

## 7. Data and starting values
All content lives in YAML under `data/`: `regions`, `goods`, `buildings`, `pops`, `needs`, `tech`, `levers`, `events`, `params` (adjustment speeds and behaviour). Starting values are **napkin estimates** with rough sources noted (ILO, World Bank, IFR). A proper data pass with sources is still to do.

---

## 8. Determinism, saves and tests
- **Repeatable:** the model is deterministic; same data + same actions = same run.
- **Saves:** gzip JSON in `saves/` with the full state. The weekly detail used by the pop pages isn't saved and reappears after one simulated week. Saves from before the pop change (draft 3) don't load.
- **Tests** (`tests/test_sim.py`, `.venv/bin/python -m pytest`, 12 tests): full run, exact money conservation, no NaN or negative values, calm start, automation takes off (agents do over 90% of knowledge work by 2050), determinism, save/load identical, lever validation, regional overrides, basic income helps in the short run, mass unemployment pushes wages down, minimum wage is a floor.
- **Batch runner:** `.venv/bin/python -m sim.run --out out/NAME [--policy FILE]` writes `indicators.csv`, `events.json`, `summary.txt` and `overview.png`.

---

## 9. Project layout

```
automation-sim/
  sim/        config.py (data loading, rules text)  world.py (state + tick)  levers.py  saves.py  run.py (batch)
  server/     app.py (FastAPI routes)  game.py (clock, saves, live updates)  views.py (JSON views)
  web/        index.html  style.css  app.js
  data/       YAML content and parameters
  tests/      test_sim.py
  deploy/     automation-sim.service
  specs/      change specifications (0000-template.md)
  saves/      (not in git)
  DESIGN.md  README.md  requirements.txt  deploy.sh
```

---

## 10. Milestones

1. ✅ **Skeleton:** service on the Deck, reachable from the Mac.
2. ✅ **Core loop, headless:** all phases, money check, baseline run with CSV and plots.
3. ✅ **Tuning pass:** stable start, automation S-curve, levers with visible effects (ongoing).
4. ✅ **Server and dashboard:** clock, REST/WebSocket, map, region and pop views, charts, levers, events, menu.
5. ⬜ **MCP and the agent:** MCP server, connect `gemini-agent.service`, first game played by the agent.
6. ◐ **Polish:** save/load in the UI ✅, rules text ✅, policy scenario tests ⬜, wiki ⬜.

---

## 11. Baseline "do nothing" run (napkin numbers, not a forecast)

| | 2027 | 2031 | 2035 | 2039 | 2043 | 2047 | 2050 |
|---|---|---|---|---|---|---|---|
| World unemployment | 8% | 14% | 10% | 14% | 43% | 56% | 65% |
| Agents (millions, world) | 83 | 988 | 383 | 131 | 96 | 88 | 76 |
| Robots (millions, world) | 4 | 4 | 50 | 231 | 795 | 1,304 | 1,284 |
| World GDP (bn credits / week) | 1,524 | 1,365 | 1,322 | 1,258 | 1,007 | 779 | 668 |
| Consumer prices (2026 = 1) | 0.97 | 0.93 | 0.72 | 0.58 | 0.55 | 0.37 | 0.26 |

North America:
- Knowledge workers lose almost all jobs by 2035; their wage falls to the minimum wage (about 20% of 2026).
- Manual employment falls from 87% (2035) to 1% (2050) as robots take over; the manual wage settles at the minimum (about 44% of 2026).
- By 2050 unemployment is about 99% in North America, Europe and East Asia, 96–98% in Latin America and the Middle East, but 19% in South Asia and 36% in Africa, where low 2026 wages make humans still cheaper than robots.
- **Agents peak around 2031 and then shrink** even though they do almost all knowledge work: each one does more work as technology improves, and demand for knowledge work doesn't grow.
- **Demand crisis:** GDP more than halves; most income goes to owners and benefits. Deflation lets benefits buy more over time, so human wellbeing partly recovers after about 2043.

---

## 12. Known issues
- **Basic income overheats the economy:** an unfunded 30% basic income raises demand beyond capacity; factories switch away from machines, output falls and wages fall after about 18 months. Excess demand should push wages up. (The test only checks the first year.)
- **Short shortages** of machines and robot bodies late in the game.
- **Agents shrink after 2031** (see section 11). Demand for knowledge work that grows as it gets cheaper would change this.
- **Deflation softens the crisis** for people on benefits. Emergent; may or may not be wanted.
- **Napkin data** throughout.

---

## 13. Open questions (mostly gameplay)
1. Who pays for R&D: only owners plus the government lever (current), or more?
2. Can owners in one region build in another region? (Currently no.)
3. How is R&D split across tech tracks: fixed shares (current) or a lever?
4. Should benefits be tied to the 2026 wage or a fixed basket rather than the current average wage?
5. Agent pops with their own decisions and factions (from the gameplay discussion): not modelled yet; the pop record format (`/api/state/pops`) is shared by humans and machines to make this easier.

---

## 14. Decision log (why the model is the way it is)

**Build 1**
1. **New sector `service_hub` → services.** Most human jobs are there; without it the start couldn't employ the calibrated workforce.
2. **Calibration solves the start** (section 3.9). Without pinning owner income there is a whole family of solutions, one of them with zero profit.
3. **Settle-in period** of 156 weeks: prices and wages settle before 2026 (drift under about 1%).
4. **Decisions relative to normal margins and returns.** "Cut output when not everything sells" and "softmax over raw returns" both caused self-reinforcing slumps.
5. **Investment proportional to existing capital, tilted by returns.** A softmax moved huge sums between sectors at once.
6. **Smoothing** of agent growth and robot returns: without it they flipped every week.
7. **Owners spend 2% of their cash a week**, and **import surcharges become logistics income**, and **public spending defaults to a balanced budget**: each fixed a leak that drained demand.

**Build 2 (2026-12-06)**
8. **The unemployed are part of the worker pops** (an employment rate), not a pop of their own. Needs met and wellbeing now reflect each worker group as a whole.
9. **Wage competition:** jobless workers above the 2026 rate count as labor supply. Without it, laid-off people left the market and wages hardly fell, so the remaining workers looked as prosperous as ever.
10. **No caps on machines:** agent and robot capability reach 100%; one agent equals one knowledge worker around 2034, one robot one manual worker around 2037, and both keep improving.
11. **Deployment ramp** (0–20% margin over running cost): when wages sank just below robots' running cost, all robots in a region switched off at once while humans were rehired slowly, and production stalled.
12. **Production limits:** goods use the latest pass, labor keeps the tightest pass. Restarting every pass from the plan made output flip between the plan and near zero; cutting cumulatively made small shortages spiral.
13. **Open jobs counted at goods-limited output:** counting them at the cut-back output meant labor shortages never led to hiring; counting them at the plan left people "employed" without wages.
14. **Producers get inputs first:** spreading shortages over everyone shut factories when households demanded more.
15. **Minimum wage lever (default 0.3):** without a floor, humans were rehired at a few percent of the 2026 wage, cheaper than robots, so automation showed up as a wage collapse instead of unemployment.
16. **Inflation indicator** and per-good price charts.

---

## 15. Documentation and change process (from draft 3 on)
- **Source of truth:** the code and `data/`. This document describes them and the reasons behind them.
- **Specs:** every change in behaviour starts as a short spec in `specs/NNNN-title.md`: why, what changes (model, numbers, API, UI), how we know it's done (tests or expected baseline behaviour), status. Bug fixes get a change note in the commit instead.
- **One commit** carries the spec, the code, the tests and the documentation update.
- **Wiki (planned):** this document split into topic pages under `docs/`, plus reference pages generated from `data/` and the code (levers, parameters, goods, buildings, indicators, API), built with MkDocs and served by the game at `/wiki`. A test will check that every lever and indicator is documented.
