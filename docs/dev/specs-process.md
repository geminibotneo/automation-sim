# Changing the game (specs)

The game is built **spec first**, so the code, the tests and this wiki stay in sync.

1. **Write a spec.** Every change in behaviour starts as a short spec in `specs/NNNN-title.md`, copied from `specs/0000-template.md`: why, what changes (model, data and parameters, API, dashboard), how we know it's done (tests or expected baseline behaviour), and its status (draft → approved → done).
2. **Review.** The spec is discussed and approved before anything is built.
3. **Build it in one commit** carrying the spec (status *done*, with its *Outcome* filled in), the code, the tests and the wiki update.
4. **Add the spec to the wiki** navigation in `mkdocs.yml` under *Specs* (a test checks this).
5. **Deploy** with `./deploy.sh`.

## Which pages to update
- A change to how the model works: the matching *How the world works* page, and a new entry in the [decision log](../design/decisions.md) explaining why.
- A new or changed lever: `data/levers.yaml` and the [Levers](../playing/levers.md) page (a test checks every lever is there).
- A new indicator: a description in `data/metrics.yaml` (a test checks this) and, if it matters, the [Indicators](../indicators.md) page.
- A new API route: the [API](api.md) page (a test checks this).
- New numbers in `data/`: nothing; the reference pages are generated.

**Bug fixes** don't need a spec; they get a change note in the commit message, and a decision log entry only if they change how the model behaves.

**Source of truth:** the code and `data/`. The wiki describes them and the reasons behind them.
