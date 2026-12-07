# Game wiki

**Status:** done (approved 2026-12-06 with the recommended answers: Material theme, DESIGN.md as a pointer, indicator descriptions reviewed in the wiki)
**Date:** 2026-12-06

## Why
The game is getting complex, and the design doc is one long file that has already drifted from the code once. We want a wiki that explains every part of the game. It should be readable in a browser on the local network, and it should stay in sync with the code because the parts that can be generated are generated, and the rest is checked by tests.

## What changes

### 1. The design doc becomes the wiki
`DESIGN.md` is split into topic pages under `docs/`, written in markdown. Its content moves; nothing is kept twice. `DESIGN.md` is reduced to a short pointer to the wiki and to `docs/`, so links to it keep working.

Page structure:

| Section | Pages |
|---|---|
| **Home** | what the game is, how to read the wiki |
| **Playing** | getting started; the dashboard (map, tabs, menu); levers and what they do |
| **How the world works** | time, money and units; regions; goods and markets; buildings and production; pops (humans, agents, robots); needs and wellbeing; labor, wages and the minimum wage; technology; owners' decisions and investment; government; the weekly tick, step by step |
| **Indicators and events** | what each chart and number means |
| **For agents and developers** | architecture; API; running, testing and deploying; how to write a spec |
| **Design history** | decision log; known issues; open questions; baseline results |
| **Specs** | one page per spec (from `specs/`), newest first: the changelog of the game |
| **Reference (generated)** | levers; parameters; technology curves; goods; buildings and recipes; regions and starting values; needs; indicators; events; API endpoints |

### 2. Generated reference pages
A script, `tools/gen_docs.py`, writes the reference pages from the same sources the game uses: `data/*.yaml`, the config loader, the list of recorded indicators (from a short headless run), and the FastAPI routes. The script runs before every wiki build, and its output is not committed. Changing a number in `data/` changes the wiki at the next deploy without anyone editing a page.

### 3. Indicator descriptions
Indicators currently have names but no descriptions anywhere. A new `data/metrics.yaml` gives each one a description and a unit, for example `unemployment_rate: "Share of the human workforce without a job" (share)`. It feeds the wiki's indicator page, and later the dashboard tooltips and the agent's MCP tools.

### 4. Build and serving
- **MkDocs with the Material theme:** search, dark mode, readable on a phone. Added to `requirements.txt` and installed into the Deck's environment.
- `./deploy.sh` builds the wiki on the Deck (`gen_docs.py`, then `mkdocs build --strict`) before restarting the game. If the build fails, for example because of a broken link, the deploy stops.
- The game server serves the built site at **`/wiki`**, so it is reachable at `http://steamdeck.local:8080/wiki` from any device on the Wi-Fi. The built site (`site/`) is not committed.
- The dashboard menu gets a "Wiki" link.

### 5. Keeping it in sync (tests)
New tests in `tests/test_docs.py`:
- Every lever in `data/levers.yaml` is mentioned on the hand-written levers page, not only in the generated reference.
- Every recorded indicator has an entry in `data/metrics.yaml`, and every entry still exists.
- Every API route appears on the API page.
- Every file in `specs/` (except the template) is listed in the wiki navigation.
- The wiki builds with `mkdocs build --strict`: no broken links or missing pages.

### 6. Process
From this spec on, a change in behaviour updates the matching wiki page in the same commit, and the spec itself becomes a wiki page. Bug fixes update the decision log only if they change how the model behaves.

## Out of scope
- Publishing on GitHub Pages. This would be easy to add later, since the same markdown works there.
- Links from individual dashboard panels and levers to their wiki pages. Only the menu link is included; panel links could be a follow-up.
- MCP access for the agent. The agent will get the same pages through MCP in milestone 5.

## Done when
- `http://steamdeck.local:8080/wiki` opens from another device on the Wi-Fi, with search working.
- Every section of `DESIGN.md` draft 3 is present in the wiki (checked by reading through), and `DESIGN.md` points to it.
- Changing a lever's range in `data/levers.yaml` and redeploying changes the generated levers page with no other edit.
- The new tests pass, and removing a lever's mention from its page makes a test fail.
- `./deploy.sh` stops when the wiki has a broken link.
- All existing tests still pass.

## Open questions for review
1. **Theme:** Material for MkDocs (recommended; one extra Python package) or plain MkDocs (fewer dependencies, plainer look)?
2. **DESIGN.md:** reduce it to a pointer (recommended, so nothing exists twice), or keep it as a full one-file export generated from the wiki?
3. **Indicator descriptions:** I'll write a first version of all about 50. Do you want to review them, or just catch problems in the wiki?

## Estimate
About one session: splitting and editing the pages takes the most time; the generator, the tests and serving are smaller.

## Outcome
Built as specified.

- **Pages:** `DESIGN.md` draft 3 is split into 26 hand-written pages under `docs/`; `DESIGN.md` is now a pointer with a table of where each old section went. Navigation is in `mkdocs.yml`.
- **Generated:** `tools/gen_docs.py` writes 11 reference pages and the spec pages. Changing `minimum_wage`'s default in `data/levers.yaml` changed the levers reference with no other edit.
- **Indicators:** the game records 108 indicators, not about 50 (per-good, per-building and per-pop series). `data/metrics.yaml` describes them with 49 entries, using families such as `price.*`. An exact name wins over a family; every indicator must match exactly one entry.
- **Tests:** `tests/test_docs.py` (7 tests). Removing the `minimum_wage` section from the levers page fails a test; so does a broken link or a link to a missing `#section`.
- **Found while building:** `mkdocs build --strict -q` lets broken links through, because in quiet mode MkDocs doesn't count warnings. The deploy and the test build without `-q`. Broken anchors are made errors too (`validation.anchors: warn` in `mkdocs.yml`).
- **Lever descriptions** in `data/levers.yaml` were out of date (they still said "unemployed person" and "non-owner person"); fixed.
- **Note for later:** Material for MkDocs announces end of life on 5 May 2027; its successor, Zensical, reads the same `mkdocs.yml`. Nothing to do now.
