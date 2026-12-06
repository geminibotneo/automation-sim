"""The wiki stays in sync with the game (spec 0001).

Every lever, indicator, API route and spec must be documented; the wiki must
build without broken links.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_docs  # noqa: E402
from sim import Config  # noqa: E402

DOCS = ROOT / "docs"


@pytest.fixture(scope="module")
def cfg():
    return Config()


@pytest.fixture(scope="module")
def metric_names(cfg):
    return gen_docs.recorded_metrics(cfg)


def test_every_lever_is_explained(cfg):
    page = (DOCS / "playing" / "levers.md").read_text()
    missing = [k for k in cfg.lever_defs if f"### `{k}`" not in page]
    assert not missing, f"levers without a section on docs/playing/levers.md: {missing}"


def test_every_indicator_is_described(metric_names):
    docs = gen_docs.load_metric_docs()
    undocumented = [m for m in metric_names if not gen_docs.match_metric(m, docs)]
    ambiguous = [m for m in metric_names if len(gen_docs.match_metric(m, docs)) > 1]
    assert not undocumented, f"indicators missing from data/metrics.yaml: {undocumented}"
    assert not ambiguous, f"indicators matching several entries in data/metrics.yaml: {ambiguous}"


def test_every_description_matches_an_indicator(metric_names):
    docs = gen_docs.load_metric_docs()
    used = {k for m in metric_names for k in gen_docs.match_metric(m, docs)}
    stale = sorted(set(docs) - used)
    assert not stale, f"entries in data/metrics.yaml for indicators that no longer exist: {stale}"
    for k, d in docs.items():
        for field in ("group", "description", "unit", "world"):
            assert d.get(field), f"data/metrics.yaml: {k} has no {field}"


def test_every_api_route_is_documented():
    page = (DOCS / "dev" / "api.md").read_text()
    missing = [path for _, path, _ in gen_docs.api_routes() if path not in page]
    assert not missing, f"API routes missing from docs/dev/api.md: {missing}"


def test_every_spec_is_in_the_wiki():
    nav = (ROOT / "mkdocs.yml").read_text()
    missing = [p.name for p in gen_docs.spec_files() if f"specs/{p.name}" not in nav]
    assert not missing, f"specs missing from the Specs section of mkdocs.yml: {missing}"


def test_nav_pages_exist():
    nav = (ROOT / "mkdocs.yml").read_text()
    pages = re.findall(r"([\w/-]+\.md)", nav.split("nav:", 1)[1])
    generated = ("reference/", "specs/")
    missing = [p for p in pages if not p.startswith(generated) and not (DOCS / p).exists()]
    assert not missing, f"pages in mkdocs.yml that don't exist: {missing}"


@pytest.mark.skipif(shutil.which("mkdocs", path=str(Path(sys.executable).parent)) is None,
                    reason="mkdocs is not installed in this environment")
def test_wiki_builds_strict(tmp_path):
    gen_docs.main()
    mkdocs = shutil.which("mkdocs", path=str(Path(sys.executable).parent))
    # not -q: in quiet mode mkdocs doesn't count warnings, so --strict would pass broken links
    r = subprocess.run([mkdocs, "build", "--strict", "-d", str(tmp_path / "site")],
                       cwd=ROOT, capture_output=True, text=True, env={**os.environ, "NO_MKDOCS_2_WARNING": "1"})
    assert r.returncode == 0, r.stdout + r.stderr
