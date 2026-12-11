# Changing the game (specs)

The game is built **spec first**, so the code, the tests and this wiki stay in sync.

**One living spec per feature, named for what it does** (`specs/research.md`, `specs/government.md`), not numbered. Specs describe how the feature works **now**, in present tense — not as a changelog of diffs or past baseline numbers; git holds the history and [the baseline page](../design/baseline.md) holds current numbers. If a change doesn't fit any spec's scope, it is either a new feature (a new spec) or a sign that it belongs somewhere else.

1. **Write or edit the spec.** A new feature gets a new `specs/<name>.md`, copied from `specs/_template.md` (`Status: draft`). A change to an existing feature edits that feature's spec to describe the target behaviour, using `## Open questions` for any review items.
2. **Review.** The spec (or the change to it) is discussed and approved (`Status: approved`) before anything is built.
3. **Build it in one commit** carrying the updated spec (`Status: live`, with `## How it works` matching what was actually built and resolved review items removed), the code, the tests and the wiki update.
4. **Add a new spec to the wiki** navigation in `mkdocs.yml` under *Specs* (the strict wiki build fails otherwise).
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
