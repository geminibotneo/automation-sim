"""Step definitions for tests/features/policy.feature (pytest-bdd)."""
import copy

import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim import LeverChange, World

scenarios("features/policy.feature")


def _check_trajectory_invariants(w: World):
    """Universal invariants verified on every tick after every policy scenario."""
    assert np.abs(w.series("money_check")).max() < 1e-9 * w.money0
    for name, rows in w.history.items():
        assert np.isfinite(np.asarray(rows)).all(), f"non-finite {name}"
    for r in w.cfg.regions:
        assert (w.series("population", r) > 0).all(), f"{r} population hit zero"
        assert (w.series("real_gdp", r) > 0).all(), f"{r} real_gdp hit zero"


@pytest.fixture
def ctx():
    data = {}
    yield data
    seen = set()
    for key in ("world", "untaxed", "policy"):
        w = data.get(key)
        if isinstance(w, World) and id(w) not in seen:
            seen.add(id(w))
            _check_trajectory_invariants(w)


@given("a new world starting in 2026")
def new_world(make_world, ctx):
    ctx["world"] = make_world()


@when(parsers.re(r'global lever "(?P<lever>[^"]+)" is set to (?P<value>\d+(?:\.\d+)?)'))
def set_global_lever(ctx, lever, value):
    ctx["world"].apply_changes([LeverChange(lever, float(value))])


@when(parsers.re(r'global lever "(?P<lever>[^"]+)" for "(?P<key>[^"]+)" is set to (?P<value>\d+(?:\.\d+)?)'))
def set_global_keyed_lever(ctx, lever, key, value):
    ctx["world"].apply_changes([LeverChange(lever, float(value), key=key)])


@when(parsers.re(r'"(?P<region>[^"]+)" sets lever "(?P<lever>[^"]+)" to (?P<value>\d+(?:\.\d+)?)'))
def set_regional_lever(ctx, region, lever, value):
    ctx["world"].apply_changes([LeverChange(lever, float(value), region=region)])


@when(parsers.re(r'"(?P<region>[^"]+)" sets lever "(?P<lever>[^"]+)" for "(?P<key>[^"]+)" to (?P<value>\d+(?:\.\d+)?)'))
def set_regional_keyed_lever(ctx, region, lever, key, value):
    ctx["world"].apply_changes([LeverChange(lever, float(value), key=key, region=region)])


@when("we branch off a policy world")
def branch_world(ctx):
    ctx["untaxed"] = ctx["world"]
    ctx["policy"] = copy.deepcopy(ctx["world"], {id(ctx["world"].cfg): ctx["world"].cfg})


@when(parsers.parse('in the policy world "{region}" sets lever "{lever}" for "{key}" to {value:g}'))
def set_policy_world_lever(ctx, region, lever, key, value):
    ctx["taxed_region"] = region
    ctx["policy"].apply_changes([LeverChange(lever, value, key=key, region=region)])


@when(parsers.parse("the simulation runs for {years:d} years"))
def run_years(ctx, years, baseline_year_5):
    w = ctx["world"]
    # Reuse the cached year-5 baseline snapshot when branching from an unmodified 2026 start.
    if years == 5 and w.tick == 0 and not w.action_log:
        ctx["world"] = copy.deepcopy(baseline_year_5, {id(baseline_year_5.cfg): baseline_year_5.cfg})
        return
    target = w.tick + years * 52
    while w.tick < target:
        w.step()


@when(parsers.parse("both worlds run for {weeks:d} weeks"))
def run_both_weeks(ctx, weeks):
    for _ in range(weeks):
        ctx["untaxed"].step()
        ctx["policy"].step()


@when(parsers.parse("the simulation runs to {year:d}"))
def run_to_year(ctx, year):
    w = ctx["world"]
    if year >= 2050:
        while not w.finished:
            w.step()
    else:
        target = (year - 2026) * 52
        while w.tick < target:
            w.step()


@then(parsers.parse('"{region}" "{metric}" is at least {delta:g} higher than baseline'))
def region_metric_higher_than_baseline(ctx, baseline, region, metric, delta):
    w = ctx["world"]
    series = w.series(metric, region)
    idx = len(series) - 1
    got = series[idx]
    base = baseline.series(metric, region)[idx]
    assert got > base + delta, (base, got)


@then(parsers.parse('"{region}" "{metric}" is at least {delta:g} lower than baseline'))
def region_metric_lower_than_baseline(ctx, baseline, region, metric, delta):
    w = ctx["world"]
    series = w.series(metric, region)
    idx = len(series) - 1
    got = series[idx]
    base = baseline.series(metric, region)[idx]
    assert got < base - delta, (base, got)


@then(parsers.parse('peak world "{metric}" is below {limit:g}'))
def peak_world_below(ctx, metric, limit):
    assert ctx["world"].series(metric).max() < limit


@then(parsers.parse('world "{metric}" is less than {pct:g}% of baseline'))
def world_less_than_pct_of_baseline(ctx, baseline, metric, pct):
    w = ctx["world"]
    assert w.tick == baseline.tick, (w.tick, baseline.tick)
    assert w.latest(metric) < (pct / 100.0) * baseline.latest(metric)


@then(parsers.parse('"{region}" "{metric}" is less than {pct:g}% of baseline'))
def region_less_than_pct_of_baseline(ctx, baseline, region, metric, pct):
    w = ctx["world"]
    assert w.tick == baseline.tick, (w.tick, baseline.tick)
    assert w.latest(metric, region) < (pct / 100.0) * baseline.latest(metric, region)


@then(parsers.parse('world "{metric}" is more than {pct:g}% of baseline'))
def world_more_than_pct_of_baseline(ctx, baseline, metric, pct):
    w = ctx["world"]
    assert w.tick == baseline.tick, (w.tick, baseline.tick)
    assert w.latest(metric) > (pct / 100.0) * baseline.latest(metric)


@then(parsers.parse('world "{metric}" is at least {delta:g} years higher than baseline'))
def world_years_higher_than_baseline(ctx, baseline, metric, delta):
    w = ctx["world"]
    assert w.tick == baseline.tick, (w.tick, baseline.tick)
    assert w.latest(metric) > baseline.latest(metric) + delta


@then(parsers.parse('"{region}" has at least {pct:g}% fewer deployed agents than the untaxed world'))
def region_fewer_agents(cfg, ctx, region, pct):
    idx = cfg.ri[region]
    untaxed = ctx["untaxed"].last["lab"]["agents_dep"][idx]
    taxed = ctx["policy"].last["lab"]["agents_dep"][idx]
    assert taxed < untaxed * (1.0 - pct / 100.0), (untaxed, taxed)


@then(parsers.parse("other regions have at least {pct:g}% more deployed agents than in the untaxed world"))
def others_more_agents(cfg, ctx, pct):
    idx = cfg.ri[ctx["taxed_region"]]
    others = np.arange(cfg.R) != idx
    untaxed = ctx["untaxed"].last["lab"]["agents_dep"][others].sum()
    taxed = ctx["policy"].last["lab"]["agents_dep"][others].sum()
    assert taxed > untaxed * (1.0 + pct / 100.0), (untaxed, taxed)


@then(parsers.parse('only "{region}" collects agent work tax'))
def only_region_collects_agent_tax(cfg, ctx, region):
    idx = cfg.ri[region]
    tax = ctx["policy"].last["lab"]["agent_tax_work"]
    assert tax[idx] > 0
    assert (tax[np.arange(cfg.R) != idx] == 0).all()
