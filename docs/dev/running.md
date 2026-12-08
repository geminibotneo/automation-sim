# Running, testing, deploying

## Run locally
```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn server.app:app --host 0.0.0.0 --port 8080   # then open http://localhost:8080
```

## Build the wiki
```sh
.venv/bin/python tools/gen_docs.py     # writes docs/reference/ and docs/specs/
.venv/bin/mkdocs build                 # writes site/, served by the game at /wiki
.venv/bin/mkdocs serve                 # or: live preview on http://localhost:8000
```

## Tests
```sh
.venv/bin/python -m pytest
```

- `tests/test_sim.py`: a full run, exact money conservation, no NaN or negative values, a calm start, automation takes off (agents do over 90% of knowledge work by 2050), determinism, save/load gives identical results, lever validation, regional overrides, basic income keeps the machines supply, public services and jobs up, public services reach people, the start is recorded before the first week, real output is measured at 2026 prices, mass unemployment pushes wages down, the minimum wage is a floor.
- `tests/test_server.py`: the server reports its code version (`/api/version`) and restarts itself with the same command (`/api/restart`).
- `tests/test_docs.py`: every lever is explained on the [Levers](../playing/levers.md) page, every indicator has a description in `data/metrics.yaml` (and every description still matches an indicator), every API route is on the [API](api.md) page, every spec is in the wiki navigation, and the wiki builds with `mkdocs build --strict` (no broken links).

## Batch runs
```sh
.venv/bin/python -m sim.run --out out/NAME [--policy FILE]
```
writes `indicators.csv`, `events.json`, `summary.txt` and `overview.png` for a headless 2026–2050 run.

Add `--report` to also write the [run report](../specs/run-report.md) as `report.md` and `report.json`, and `--resolution quarter` (or `month`, `week`) for more detail than the default yearly tables.

## Deploy to the Steam Deck
The game runs in `~/automation-sim` on the Deck, a git checkout with its own Python virtual environment, as the systemd user service `automation-sim.service` (`deploy/automation-sim.service`; restarts on failure; user lingering is enabled). Port 3000 on the Deck belongs to the agent's own dashboard.

To deploy: **commit**, then run `./deploy.sh`. It

1. pushes the commit to the Deck's checkout,
2. builds the wiki there (`gen_docs.py`, then `mkdocs build --strict`), stopping if the build fails,
3. restarts the service.

The version shown under the logo in the dashboard (and at `/api/version`) is the commit the server is running; `+modified` means the checkout had uncommitted changes when it started. To load code that is already on the Deck without deploying (e.g. after a `git pull` there), use **Restart server** in the menu.

Only committed code reaches the Deck. If `requirements.txt` changed, install the new packages into the Deck's environment first.
