# Automation Sim

An economic simulation of 2026–2050 in which human work is taken over by AI agents and robots. You (and an AI agent) steer government policy and watch what happens. It runs on a Steam Deck and is played in a browser on the local network.

- **Design and rules:** [DESIGN.md](DESIGN.md). The code and `data/` are the source of truth; DESIGN.md explains them.
- **Changes:** every change in behaviour starts as a spec in [specs/](specs/) (see `0000-template.md`).

## Run
```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn server.app:app --host 0.0.0.0 --port 8080   # then open http://localhost:8080
.venv/bin/python -m pytest                                    # tests
.venv/bin/python -m sim.run --out out/baseline                # headless 2026–2050 run with CSV and plots
```

## Deploy to the Steam Deck
Commit, then `./deploy.sh`: it pushes to the Deck's checkout (`~/automation-sim`) and restarts `automation-sim.service` (see `deploy/`).
