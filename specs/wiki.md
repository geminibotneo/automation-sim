# Game wiki

**Status:** live
**Date:** 2026-12-08

## Why
The game's documentation lives as a structured wiki served directly from the game server so humans and agents can browse or search it without drifting from the code. Numbers and tables are generated from `data/` and code on every build, and tests enforce that hand-written pages stay in sync.

## How it works

### Structure and generation
- **Hand-written pages** live in `docs/` (Playing, How the world works, Indicators and events, For agents and developers, Design history). `DESIGN.md` is a short pointer to `docs/`.
- **Generated pages** (`docs/reference/` and `docs/specs/`, both git-ignored) are built by `tools/gen_docs.py` from `data/*.yaml`, `sim.Config`, a one-week headless run (for the list of recorded indicators), FastAPI routes, `tests/features/*.feature` (executable Gherkin test scenarios, rendered to `docs/reference/scenarios.md`), and `specs/*.md` (excluding `_template.md`).
- **Indicator metadata** lives in `data/metrics.yaml` (exact names and wildcard families such as `price.*`, with `group`, `description`, `unit`, and `world` aggregation).
- **Navigation** is configured in `mkdocs.yml` (Material for MkDocs theme, strict mode, anchor validation enabled).

### Build and serving
- `./deploy.sh` runs `tools/gen_docs.py` followed by `mkdocs build --strict` (without `-q`, so broken links and missing anchors fail the build and abort deploy).
- `server/app.py` serves the built `site/` directory at `/wiki`; the dashboard menu links to it.

## Invariants
Checked by `tests/test_docs.py`:
- Every lever in `data/levers.yaml` has a section in `docs/playing/levers.md`.
- Every recorded indicator matches exactly one entry in `data/metrics.yaml`, and no stale entries remain.
- Every public API route in `server/app.py` is documented in `docs/dev/api.md`.
- Every spec in `specs/` (except `_template.md`) is listed in `mkdocs.yml` under *Specs*, and every non-generated nav page exists.
- `mkdocs build --strict` exits 0 with no broken links or anchors.

## Open questions
- Material for MkDocs reaches EOL in May 2027 (successor: Zensical, compatible with `mkdocs.yml`).
- Panel-level links from dashboard UI elements to matching wiki sections are not yet wired up.
