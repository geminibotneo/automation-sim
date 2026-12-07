import numpy as np
import pytest

from sim import Config, World
from sim.saves import from_dict, to_dict
from server import views


def test_throughput_scales_with_automation_and_only_eligible_lines():
    cfg = Config()
    w = World(cfg, warmup=False)
    A = w._coefs()

    # Zero prior automation -> 1.0 everywhere.
    w.auto_share_prev[:] = 0.0
    np.testing.assert_allclose(w._productivity(A, frozen=False), 1.0)

    # Full automation -> eligible lines reach throughput_max (1.5), others stay 1.0.
    w.auto_share_prev[:] = 1.0
    prod = w._productivity(A, frozen=False)
    eligible = {"energy", "raw_materials", "chips", "compute", "machines", "construction_points"}
    for l, (bname, out) in enumerate(cfg.lines):
        if out in eligible:
            np.testing.assert_allclose(prod[:, l], 1.5)
        else:
            np.testing.assert_allclose(prod[:, l], 1.0)

    # Frozen (warmup) always stays 1.0 regardless of auto_share_prev.
    np.testing.assert_allclose(w._productivity(A, frozen=True), 1.0)

    # Half automation -> midpoint between 1.0 and 1.5 (= 1.25) for eligible lines.
    w.auto_share_prev[:] = 0.5
    prod_half = w._productivity(A, frozen=False)
    for l, (_, out) in enumerate(cfg.lines):
        expected = 1.25 if out in eligible else 1.0
        np.testing.assert_allclose(prod_half[:, l], expected)


def test_throughput_respects_material_and_labor_limits():
    cfg = Config()
    w = World(cfg)
    w.auto_share_prev[:] = 1.0
    # Starve manual workers & robots so construction_yard (heavily manual) cannot hit 2.5x unconstrained.
    w.robots[:] = 0.0
    w.emp[:, 2] = 0.0
    w.step()
    l_cp = next(l for l, (_, out) in enumerate(cfg.lines) if out == "construction_points")
    assert (w.last["Q"][:, l_cp] < w.last["Q0"][:, l_cp]).all()
    assert abs(w.latest("money_check")) < w.money0 * 1e-9


def test_throughput_save_load_and_industry_view():
    cfg = Config()
    w = World(cfg)
    w.auto_share_prev[:] = 0.8
    for _ in range(4):
        w.step()

    # Exact save/load continuation.
    saved = to_dict(w)
    loaded = from_dict(saved, cfg)
    np.testing.assert_array_equal(loaded.auto_share_prev, w.auto_share_prev)
    np.testing.assert_array_equal(loaded.prod_last, w.prod_last)
    w.step()
    loaded.step()
    for name in w.history:
        np.testing.assert_array_equal(loaded.history[name][-1], w.history[name][-1])

    # Old save without Spec automation-throughput fields loads cleanly.
    del saved["state"]["auto_share_prev"], saved["state"]["prod_last"]
    legacy = from_dict(saved, cfg)
    np.testing.assert_array_equal(legacy.auto_share_prev, 0.0)
    np.testing.assert_array_equal(legacy.prod_last, 1.0)
    legacy.step()

    # Industry view reports throughput alongside capacity and keeps utilization <= 1.05.
    detail = views.region_detail(w, "north_america")
    by_bldg = {ind["building"]: ind for ind in detail["industries"]}
    assert by_bldg["construction_yard"]["throughput"] >= 1.0
    assert by_bldg["farm"]["throughput"] == pytest.approx(1.0)
    assert by_bldg["construction_yard"]["utilization"] <= 1.05
    factory_outs = {o["good"]: o for o in by_bldg["factory"]["outputs"]}
    assert factory_outs["clothing"]["throughput"] == pytest.approx(1.0)
    assert factory_outs["machines"]["throughput"] >= 1.0
