import numpy as np
import pytest

from sim import Config, LeverChange, LeverError, World
from sim.run import run
from sim.saves import from_dict, to_dict


@pytest.fixture(scope="session")
def cfg():
    return Config()


@pytest.fixture(scope="session")
def baseline(cfg):
    """A full 'do nothing' game, 2026-2050."""
    return run(2050, cfg=cfg)


def test_full_run_finishes(baseline):
    assert baseline.finished
    assert len(baseline.history["gdp"]) == baseline.cfg.end_tick + 1


def test_money_is_conserved(baseline):
    # money is only moved between pops, owners and governments, never created or lost
    drift = baseline.series("money_check")
    scale = baseline.money0
    assert np.abs(drift).max() < 1e-9 * scale


def test_no_nan_or_negative(baseline):
    for name, rows in baseline.history.items():
        arr = np.array(rows)
        assert np.isfinite(arr).all(), name
    w = baseline
    assert (w.N >= 0).all() and (w.emp >= 0).all() and (w.emp <= w.N * (1 + 1e-9)).all()
    assert (w.agents > 0).all() and (w.robots >= 0).all()
    assert (w.pg > 0).all() and (w.preg > 0).all()
    assert (w.cap >= 0).all()
    assert np.allclose(w.N.sum(1), w.cfg.population, rtol=1e-9)  # human population is fixed


def test_start_is_calm(baseline):
    """The settle-in period leaves 2026 close to the calibrated starting point."""
    w = baseline
    un0 = w.history["unemployment_rate"][0][-1]
    assert 0.05 < un0 < 0.11
    cpi0 = w.history["cpi"][0][-1]
    assert abs(cpi0 - 1) < 0.05


def test_automation_takes_off(baseline):
    s = baseline.series("automated_share")
    assert s[0] < 0.05
    work = baseline.series("agent_work_share")
    assert work[0] < 0.05 and work[-1] > 0.9      # agents end up doing almost all knowledge work
    a = baseline.series("agents")
    assert a.max() > 50 * a[0]


def test_deterministic(cfg):
    a, b = World(cfg), World(cfg)
    for _ in range(52):
        a.step()
        b.step()
    for k in a.history:
        assert np.array_equal(np.array(a.history[k]), np.array(b.history[k])), k


def test_save_load_roundtrip(cfg):
    a = World(cfg)
    for _ in range(30):
        a.step()
    b = from_dict(to_dict(a), cfg)
    for _ in range(30):
        a.step([])
        b.step([])
    for k in a.history:
        assert np.array_equal(np.array(a.history[k]), np.array(b.history[k])), k


def test_lever_validation(cfg):
    w = World(cfg, warmup=False)
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("no_such_lever", 0.1)])
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("income_tax", 0.1)])  # missing key
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("basic_income", 99)])  # out of range
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("basic_income", 0.1, region="atlantis")])


def test_regional_override(cfg):
    w = World(cfg, warmup=False)
    w.apply_changes([
        LeverChange("automation_tax", 0.2, key="robots"),
        LeverChange("automation_tax", 0.5, key="robots", region="europe"),
    ])
    pol = w.levers.resolved()
    i = cfg.ri["europe"]
    assert pol["automation_tax.robots"][i] == 0.5
    assert pol["automation_tax.robots"][cfg.ri["africa"]] == 0.2
    w.apply_changes([LeverChange("automation_tax", None, key="robots", region="europe")])
    assert w.levers.resolved()["automation_tax.robots"][i] == 0.2


def test_basic_income_helps_workers(cfg):
    base = World(cfg)
    ubi = World(cfg)
    ubi.apply_changes([LeverChange("basic_income", 0.3)])
    machines_fill = []
    for _ in range(104):
        base.step()
        ubi.step()
        machines_fill.append(ubi.latest("producer_fill.machines"))
    # Spec 0002: factories keep making the machines other producers need...
    assert min(machines_fill) >= 0.95
    # ...so manual workers are still better off after two years, not only after one.
    assert ubi.latest("wellbeing.manual_workers") > base.latest("wellbeing.manual_workers") + 0.02


def test_start_is_recorded_before_the_first_week(cfg):
    w = World(cfg)
    assert w.tick == 0 and len(w.history["gdp"]) == 1          # provisional week 0
    start_gdp = w.latest("gdp")
    assert abs(w.latest("real_gdp") / start_gdp - 1) < 0.05    # 2026 prices are ~1
    assert w.events == []                                      # no events from the provisional week
    w.step()
    assert len(w.history["gdp"]) == 1                          # replaced, not added
    assert abs(w.latest("gdp") / start_gdp - 1) < 0.02
    w.step()
    assert len(w.history["gdp"]) == 2


def test_real_output_grows_while_prices_fall(baseline):
    gdp, real, cpi = (baseline.series(m) for m in ("gdp", "real_gdp", "cpi"))
    assert cpi[-1] < 0.6 and gdp[-1] < gdp[0]
    assert real[-1] > real[0]


def test_mass_unemployment_pushes_wages_down(baseline):
    """Wage competition: once agents take most knowledge work, the jobless push knowledge wages down."""
    w = baseline
    emp = w.series("employment_rate.knowledge_workers", "north_america")
    wage = w.series("knowledge_wage_index", "north_america")
    low = np.argmax(emp < 0.3)
    assert emp[low] < 0.3, "expected mass knowledge-work unemployment in North America"
    assert wage[-1] < 0.5 * wage[0]


def test_minimum_wage_is_a_floor(cfg):
    w = World(cfg)
    i = cfg.ri["europe"]
    w.apply_changes([LeverChange("minimum_wage", 0.9, region="europe")])
    for _ in range(10):
        w.step()
    floor = 0.9 * w.avg_wage0[i]
    assert w.preg[i, cfg.KWG] * cfg.prod_k[i] >= floor * (1 - 1e-9)
    assert w.preg[i, cfg.MWG] * cfg.prod_m[i] >= floor * (1 - 1e-9)
