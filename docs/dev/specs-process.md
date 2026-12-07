# Changing the game (specs)

The game is built **spec first**, so the code, the tests and this wiki stay in sync.

**One spec per feature, named for what it does** (`specs/research.md`, `specs/government.md`), not numbered. Specs are **living documents**: when a feature changes, edit its spec so it describes the feature as it is now; git keeps the history. If a change doesn't fit any spec's name, it is either a new feature (a new spec) or a sign that it belongs somewhere else.

1. **Write or edit the spec.** A new feature gets a new `specs/<name>.md`, copied from `specs/_template.md`: why, what changes (model, data and parameters, API, dashboard), how we know it's done (tests or expected baseline behaviour), and its status (draft → approved → done). A change to an existing feature edits that feature's spec.
2. **Review.** The spec (or the change to it) is discussed and approved before anything is built.
3. **Build it in one commit** carrying the spec (status *done*, with its *Outcome* updated), the code, the tests and the wiki update.
4. **Add a new spec to the wiki** navigation in `mkdocs.yml` under *Specs* (a test checks this).
5. **Deploy** with `./deploy.sh`.

In code, tests and the wiki, refer to a spec by its name: `spec research`, or a link to `specs/research.md`.

## Which pages to update
- A change to how the model works: the matching *How the world works* page, and a new entry in the [decision log](../design/decisions.md) explaining why.
- A new or changed lever: `data/levers.yaml` and the [Levers](../playing/levers.md) page (a test checks every lever is there).
- A new indicator: a description in `data/metrics.yaml` (a test checks this) and, if it matters, the [Indicators](../indicators.md) page.
- A new API route: the [API](api.md) page (a test checks this).
- New numbers in `data/`: nothing; the reference pages are generated.

**Bug fixes** don't need a spec; they get a change note in the commit message, and a decision log entry if they change how the model behaves. If a fix changes what a spec says, edit that spec too.

**Source of truth:** the code and `data/`. The wiki describes them and the reasons behind them.
