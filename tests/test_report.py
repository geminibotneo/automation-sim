"""Run report (spec run-report)."""
import json

import pytest

from sim import Config, World, report
from sim.run import run


@pytest.fixture(scope="module")
def cfg():
    return Config()


@pytest.fixture(scope="module")
def full(cfg):
    return run(2050, cfg=cfg)


def test_report_before_and_after_the_first_week(cfg):
    w = World(cfg)
    first = report.build(w)
    for _ in range(2):
        rep = report.build(w)
        json.dumps(rep)                                  # JSON-ready
        md = report.to_markdown(rep)
        for section in ("## About this file", "## Known issues", "## Policy", "## Automatic checks",
                        "## Events", "## Indicator descriptions", "## History", "## How the model works"):
            assert section in md, section
        w.step()
    assert first["about"]["weeks_played"] == 0             # before the first week
    assert rep["about"]["weeks_played"] == 1


def test_every_indicator_is_in_both_files(full):
    rep = report.build(full)
    md = report.to_markdown(rep)
    rows = len(rep["history"]["dates"])
    for name in full.history:
        s = rep["history"]["series"][name]
        assert set(s) == set(full.cfg.regions) | {"world"}, name
        assert all(len(v) == rows for v in s.values()), name
        assert f"#### {name}" in md, name


def test_yearly_report_is_small_enough_for_a_chatbot(full):
    rep = report.build(full)
    dates = rep["history"]["dates"]
    years = [int(d[:4]) for d in dates]
    assert years[:-1] == list(range(2026, years[-2] + 1))     # one row per year ...
    assert rep["history"]["weeks"][-1] == len(full.history["gdp"]) - 1   # ... plus the last week
    size = len(report.to_markdown(rep).encode())
    assert size < 330_000, size     # 300 KB until spec researchers added a third worker pop


def test_resolutions(full):
    n = len(full.history["gdp"])
    assert len(report.sample_ticks(full, "week")) == n
    q = report.sample_ticks(full, "quarter")
    assert 4 * 24 < len(q) < 4 * 26 + 3
    with pytest.raises(ValueError):
        report.sample_ticks(full, "decade")


def test_checks_pass_on_the_baseline_and_catch_lost_money(cfg, full):
    status = {c["check"]: c["status"] for c in report.checks(full)}
    assert all(s in ("pass", "info") for s in status.values()), status
    w = World(cfg)
    w.step()
    w.M_pop[0, 1] -= 1.0                                  # money disappears
    w.step()
    status = {c["check"]: c["status"] for c in report.checks(w)}
    assert status["money is conserved"] == "flag"
