"""Step definitions for tests/features/gig_labor_market.feature (pytest-bdd, spec gig-labor-market)."""
import copy

import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim import LeverChange
from sim.saves import from_dict, to_dict
from sim.world import K, switch_share

scenarios("features/gig_labor_market.feature")


@pytest.fixture
def ctx():
    return {}


def _best_margin(w):
    """Each region's robot margin at its best-paid physical work in the week just played (R,)."""
    lab = w.last["lab"]
    return lab["rob_best"] / lab["cost_r"] - 1


@given("the switching sensitivity from the parameters")
def sensitivity(cfg, ctx):
    ctx["s"] = cfg.params["switching"]["sensitivity"]


@given("a new world starting in 2026")
def new_world(make_world, ctx):
    ctx["world"] = make_world()


@when("every region's robot fleet doubles and the simulation runs for 1 week")
def double_fleet(ctx):
    w = ctx["world"]
    ctx["on0"] = w.rob_on.copy()
    w.robots = w.robots * 2
    ctx["idle0"] = w.robots * w.compute_fill - ctx["on0"]
    w.step()
    ctx["margin"] = _best_margin(w)


@when("a 60% automation tax on robots is set and the simulation runs for 1 week")
def robot_tax(ctx):
    w = ctx["world"]
    ctx["on0"] = w.rob_on.copy()
    w.step([LeverChange("automation_tax", 0.6, key="robots")])
    ctx["margin"] = _best_margin(w)


@when("a region's commercial storage is full and the simulation runs for 1 week")
def storage_full(cfg, ctx):
    w = ctx["world"]
    r = cfg.ri["north_america"]
    trade = cfg.stock_trade
    cap = w._storage()["comm"][r]
    held = w.stock_comm[r, trade]
    w.stock_comm[r, trade] = held * (cap - w.stock_comm[r, ~trade].sum()) / held.sum()
    ctx["r"], ctx["robots0"] = r, w.robots.copy()
    w.step()


@when(parsers.re(r"the simulation runs for (?P<weeks>\d+) weeks?"))
def run_weeks(ctx, weeks):
    for _ in range(int(weeks)):
        ctx["world"].step()


@then("the share that moves is the gain times the sensitivity, capped at everyone, and nothing without a gain")
def one_rule(ctx):
    s = ctx["s"]
    gain = np.array([-2.0, -0.1, 0.0, 0.05, 0.5, 1 / s, 3.0, np.inf])
    np.testing.assert_allclose(switch_share(gain, s), np.minimum(s * np.maximum(gain, 0), 1))
    assert switch_share(gain, s)[0] == 0 and switch_share(gain, s)[-1] == 1


@then("robots in service grow by at most min(sensitivity x best margin, 1) of the idle robots")
def entering_bounded(cfg, ctx):
    w = ctx["world"]
    s = cfg.params["switching"]["sensitivity"]
    grew = w.rob_on - ctx["on0"]
    bound = switch_share(ctx["margin"], s) * ctx["idle0"]
    assert (grew <= bound * (1 + 1e-9) + 1e-12).all(), (grew, bound)


@then("in a region where robots earn less than twice their running cost only part of the idle robots enter")
def partly(cfg, ctx):
    w = ctx["world"]
    part = (ctx["margin"] > 0) & (ctx["margin"] < 1) & (ctx["idle0"] > 1e-6)
    assert part.any(), ctx["margin"]
    grew = (w.rob_on - ctx["on0"])[part]
    assert (grew > 0).all() and (grew < ctx["idle0"][part]).all()


@then("robots in service fall, but not to zero, where the tax leaves them earning more than nothing")
def leaving_gradual(ctx):
    w = ctx["world"]
    m = ctx["margin"]
    hit = (ctx["on0"] > 1e-6) & (m < 0) & (m > -1)
    assert hit.any(), m
    assert (w.rob_on[hit] < ctx["on0"][hit]).all() and (w.rob_on[hit] > 0).all()


@then("every worker pop's roster works all its hours in the first week")
def no_idle_start(ctx):
    w = ctx["world"]
    w.step()
    assert (w.last["worked"] > 0.99).all(), w.last["worked"]


@then("the people off the rosters are each pop's share between jobs")
def frictional(cfg, ctx):
    w = ctx["world"]
    assert (w.fric_share > 0).all() and (w.fric_share < 0.3).all()
    assert (w.last["rejoins"] < 1e-3 * w.N[:, cfg.WI]).all()


@then("that region buys no more robots than the robots wearing out")
def purchases_fit(cfg, ctx):
    w = ctx["world"]
    r = ctx["r"]
    L = w.last
    grb = cfg.gi["robot_bodies"]
    new = L["rb_val"][r] / L["pb"][r, grb] * L["F"][r, grb] / (w.body_cost[r] * K)
    assert new <= cfg.tech["robots"]["retire_rate"] * ctx["robots0"][r] * (1 + 1e-9) + 1e-12


@then("a robot's weekly rent is its body units times the warehouse cost of space times depreciation plus the warehouses' normal return")
def rent(cfg, ctx):
    w = ctx["world"]
    wb = cfg.warehouse_b
    pb = w._buyer_prices()
    space = cfg.unit_build_cost[wb] / cfg.storage_per_building[wb] * pb[:, cfg.gi["construction_points"]]
    expected = w.body_cost * space * (cfg.depreciation[wb] + w.roi0[:, wb] / 52)
    rent = w._robot_rent(pb)
    np.testing.assert_allclose(rent, expected)
    assert (rent > 0).all()


@then("saving and reloading produces identical next-week history")
def roundtrip(cfg, ctx):
    w = ctx["world"]
    loaded = from_dict(to_dict(w), cfg)
    for k in ("rob_on", "fric_share", "premium0", "emp"):
        np.testing.assert_array_equal(getattr(loaded, k), getattr(w, k))
    a, b = copy.deepcopy(w, {id(w.cfg): w.cfg}), loaded
    a.step()
    b.step()
    for name in a.history:
        np.testing.assert_array_equal(b.history[name][-1], a.history[name][-1], err_msg=name)


@then("a save from before the gig labor market loads, starts its robots in service from those at work, and steps with money conserved")
def legacy(cfg, ctx):
    w = ctx["world"]
    saved = to_dict(w)
    for k in ("rob_on", "rob_unhoused", "fric_share", "premium0"):
        del saved["state"][k]
    saved["state"]["work_s"] = saved["state"]["emp"]       # old saves carry the staffing average: ignored
    old = from_dict(saved, cfg)
    np.testing.assert_allclose(old.rob_on, np.minimum(w.history["robots_deployed"][-1][:cfg.R], w.robots))
    assert not hasattr(old, "work_s")
    old.step()
    assert abs(old.latest("money_check")) < old.money0 * 1e-9
