"""Step definitions for tests/features/owner_spending.feature (pytest-bdd, spec owner-spending)."""
import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim import Config, World

scenarios("features/owner_spending.feature")


@pytest.fixture
def ctx():
    return {}


@given("the 2026 to 2050 baseline simulation")
def baseline_sim(baseline, ctx):
    ctx["world"] = baseline


@given("a new world starting in 2026")
def new_world(make_world, ctx):
    ctx["world"] = make_world()


@given("the game configuration")
def game_config(cfg, ctx):
    ctx["cfg"] = cfg


@given(parsers.parse('a world with the scenario "{name}"'))
def scenario_world(name, ctx):
    ctx["world"] = World(Config(scenario=name))


@when(parsers.parse("the world runs for {weeks:d} weeks"))
def run_weeks(ctx, weeks):
    w = ctx["world"]
    ctx["give"] = []
    for _ in range(weeks):
        w.step()
        ctx["give"].append((np.asarray(w.history["philanthropy"][-1]), np.asarray(w.history["owner_surplus"][-1])))


@then("owners' spending is finite and never negative in any region")
def spend_within_income(ctx):
    w = ctx["world"]
    for i, r in enumerate(w.cfg.regions):
        spend = w.series("owner_spending", r)
        assert np.isfinite(spend).all() and (spend >= 0).all(), r


@then("in North America owners' income grows more than twice as fast as their spending by 2050")
def satiation(ctx):
    w = ctx["world"]
    spend = w.series("owner_spending", "north_america")
    share = w.series("owner_income_share", "north_america")
    gdp = w.series("gdp", "north_america")
    # owners' net income ~ their share of all net income; compare growth of income and spending
    inc = share * gdp
    g_inc = inc[-52:].mean() / inc[:52].mean()
    g_spend = spend[-52:].mean() / spend[:52].mean()
    assert g_inc > 2 * g_spend, (g_inc, g_spend)


@then(parsers.parse("every week philanthropy is {pct:d}% of owners' surplus in every region"))
def giving_share(ctx, pct):
    for give, surplus in ctx["give"]:
        assert np.allclose(give, pct / 100 * surplus, rtol=1e-9, atol=1e-12)
    assert any(s[:-1].sum() > 0 for _, s in ctx["give"])


@then("money is conserved")
def money(ctx):
    w = ctx["world"]
    assert np.abs(w.series("money_check")).max() < 1e-9 * w.money0


@then(parsers.parse('the scenario "{name}" sets eta {eta:g} and giving {give:g}'))
def scenario_sets(name, eta, give):
    hh = Config(scenario=name).params["households"]
    assert hh["owner_luxury_eta"] == eta and hh["owner_giving_share"] == give


@then(parsers.parse('the scenario "{name}" sets eta {eta:g} and keeps giving at {give:g}'))
def scenario_sets_eta(name, eta, give):
    scenario_sets(name, eta, give)


@then(parsers.parse('the scenario "{name}" keeps eta at {eta:g} and sets giving {give:g}'))
def scenario_sets_give(name, eta, give):
    scenario_sets(name, eta, give)


@then("an unknown scenario is refused")
def unknown_scenario():
    with pytest.raises(AssertionError):
        Config(scenario="no_such_scenario")
