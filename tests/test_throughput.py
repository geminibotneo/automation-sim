"""Step definitions for tests/features/throughput.feature (pytest-bdd, spec automation-throughput)."""
import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from server import views
from sim import World
from sim.saves import from_dict, to_dict

scenarios("features/throughput.feature")

ELIGIBLE_OUTPUTS = {"energy", "raw_materials", "chips", "compute", "machines", "construction_points"}


@pytest.fixture
def ctx():
    return {}


@given("a newly initialized 2026 world before warmup")
def world_before_warmup(cfg, ctx):
    w = World(cfg, warmup=False)
    ctx["world"] = w
    ctx["coefs"] = w._coefs()


@given("a new world starting in 2026")
def new_world(make_world, ctx):
    ctx["world"] = make_world()


@given("the 2026 to 2050 baseline simulation")
def baseline_sim(baseline, ctx):
    ctx["baseline"] = baseline


@when("throughput is evaluated at 0%, 50%, and 100% prior automation")
def evaluate_throughput_levels(ctx):
    w, A = ctx["world"], ctx["coefs"]
    results = {}
    for pct in (0, 50, 100):
        w.auto_share_prev[:] = pct / 100.0
        results[pct] = w._productivity(A, frozen=False)
    w.auto_share_prev[:] = 1.0
    results["frozen_100"] = w._productivity(A, frozen=True)
    ctx["prod"] = results


@when("prior automation is set to 1.0 and manual workers and robots are starved to 0")
def starve_manual_and_robots(cfg, ctx):
    w = ctx["world"]
    w.auto_share_prev[:] = 1.0
    w.robots[:] = 0.0
    manual_pop = cfg.WI[cfg.worker_pops.index("manual_workers")]
    w.emp[:, manual_pop] = 0.0


@when(parsers.re(r"the simulation runs for (?P<weeks>\d+) weeks?"))
def run_weeks(ctx, weeks):
    for _ in range(int(weeks)):
        ctx["world"].step()


@when(parsers.re(r"prior automation is set to (?P<share>[\d.]+) and the simulation runs for (?P<weeks>\d+) weeks?"))
def set_prior_auto_and_run(ctx, share, weeks):
    w = ctx["world"]
    w.auto_share_prev[:] = float(share)
    for _ in range(int(weeks)):
        w.step()


@when(parsers.re(r"a save without throughput fields is loaded and stepped for (?P<weeks>\d+) weeks?"))
def load_legacy_without_throughput(cfg, ctx, weeks):
    w = ctx["world"]
    w.step()
    saved = to_dict(w)
    del saved["state"]["auto_share_prev"], saved["state"]["prod_last"]
    legacy = from_dict(saved, cfg)
    ctx["legacy_auto_init"] = legacy.auto_share_prev.copy()
    ctx["legacy_prod_init"] = legacy.prod_last.copy()
    for _ in range(int(weeks)):
        legacy.step()
    ctx["legacy"] = legacy


@when(parsers.parse('the industry view is queried for "{region}"'))
def query_industry_view(ctx, region):
    ctx["detail"] = views.region_detail(ctx["baseline"], region)


@then(parsers.parse("at {pct:d}% automation every production line has throughput {expected:g}"))
def check_uniform_throughput(ctx, pct, expected):
    np.testing.assert_allclose(ctx["prod"][pct], expected)


@then(parsers.parse(
    "at {pct:d}% automation eligible upstream lines reach throughput {hi:g} while other lines stay at {lo:g}"
))
def check_eligible_throughput(cfg, ctx, pct, hi, lo):
    prod = ctx["prod"][pct]
    for l, (_, out) in enumerate(cfg.lines):
        np.testing.assert_allclose(prod[:, l], hi if out in ELIGIBLE_OUTPUTS else lo)


@then(parsers.parse(
    "while frozen during warmup every production line stays at throughput {expected:g} even at 100% prior automation"
))
def check_frozen_throughput(ctx, expected):
    np.testing.assert_allclose(ctx["prod"]["frozen_100"], expected)


@then(parsers.parse('"{good}" output stays below unconstrained capacity in every region'))
def output_below_capacity(cfg, ctx, good):
    w = ctx["world"]
    l_idx = next(l for l, (_, out) in enumerate(cfg.lines) if out == good)
    assert (w.last["Q"][:, l_idx] < w.last["Q0"][:, l_idx]).all()


@then("money is conserved on the tick")
def money_conserved_tick(ctx):
    w = ctx["world"]
    assert abs(w.latest("money_check")) < w.money0 * 1e-9


@then("saving and reloading preserves throughput state and produces identical next-week history")
def save_reload_preserves_throughput(cfg, ctx):
    w = ctx["world"]
    assert (w.prod_last > 1.0).any()
    saved = to_dict(w)
    loaded = from_dict(saved, cfg)
    np.testing.assert_array_equal(loaded.auto_share_prev, w.auto_share_prev)
    np.testing.assert_array_equal(loaded.prod_last, w.prod_last)
    w.step()
    loaded.step()
    for name in w.history:
        np.testing.assert_array_equal(loaded.history[name][-1], w.history[name][-1])


@then("prior automation defaults to 0.0, last throughput defaults to 1.0, and money is conserved")
def check_legacy_throughput_defaults(ctx):
    np.testing.assert_array_equal(ctx["legacy_auto_init"], 0.0)
    np.testing.assert_array_equal(ctx["legacy_prod_init"], 1.0)
    legacy = ctx["legacy"]
    assert abs(legacy.latest("money_check")) < legacy.money0 * 1e-9
    assert np.isfinite(legacy.latest("gdp"))


@then("eligible upstream lines report throughput above 1.0 while non-eligible lines stay at 1.0")
def check_industry_view_throughput(ctx):
    by_bldg = {ind["building"]: ind for ind in ctx["detail"]["industries"]}
    assert by_bldg["construction_yard"]["throughput"] > 1.0
    assert by_bldg["farm"]["throughput"] == pytest.approx(1.0)
    factory_outs = {o["good"]: o for o in by_bldg["factory"]["outputs"]}
    assert factory_outs["clothing"]["throughput"] == pytest.approx(1.0)
    assert factory_outs["machines"]["throughput"] > 1.0


@then("construction yard utilization stays within normal bounds")
def check_industry_view_utilization(ctx):
    by_bldg = {ind["building"]: ind for ind in ctx["detail"]["industries"]}
    assert by_bldg["construction_yard"]["utilization"] <= 1.05
