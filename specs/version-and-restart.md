# Version and restart: see which code runs, restart the server from the menu

**Status:** done
**Date:** 2026-12-08

## Why
The game runs as a long-lived service on the Deck, so it isn't obvious which version of the code a browser is talking to, for example whether a deploy or a `git pull` has reached the running server. Restarting the server to load new code meant opening a shell (`systemctl --user restart automation-sim.service`).

## What changes
- **Model:** nothing.
- **Data / parameters:** nothing.
- **API:**
    - `GET /api/version`: the code version this server runs: `commit` (short git hash), `date` (commit date), `modified` (tracked files had uncommitted changes), `label` (`commit`, plus `+modified` when modified; `unknown` outside git) and `started_at` (when this server process started). It is read **once, at startup**: changes to the checkout don't change what is running until the server restarts.
    - `POST /api/restart`: restarts the server process in place (it runs the same `uvicorn` command again, so under systemd the service keeps running). It loads the code now on disk and starts a **new game from 2026**; the game in memory is lost unless saved. It answers first, sends `restarting` on the WebSocket to every dashboard, then restarts half a second later. If the server wasn't started by uvicorn (e.g. in tests) it answers 409.
    - The run report's code version uses the same git lookup (`sim/version.py`).
- **Dashboard:**
    - The version label and commit date appear under the logo in the top bar; hovering shows when the server started.
    - The menu has a **Server** box: the version, when the server started, and **Restart server** (with a confirmation). Every connected dashboard shows "Restarting the server…", waits until the server is back (a new start time) and reloads the page, so the dashboard's own files are the new version too.

## Done when
- `tests/test_server.py`: the version is the git commit (and says when the checkout is modified); `/api/version` returns it with a start time; `/api/restart` pauses the clock, announces `restarting` and re-runs the uvicorn command with the same arguments; it refuses (409) when uvicorn didn't start the server.
- A server started with uvicorn and restarted through `/api/restart` comes back on the same port, as the same process, with a new start time.

## Outcome
Built as specified. Restarting takes about two seconds on the Deck. The restart uses `os.execv`, so the process ID stays the same and systemd doesn't see the service stop.
