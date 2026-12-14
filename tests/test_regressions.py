"""Targeted regression tests for production clearing, metrics accounting, tax-mode reporting,
and robot placement stickiness."""
import json

import numpy as np
import pytest

from sim import report


def test_production_clearing_never_exceeds_delivered_material_inputs(make_world):
    """Under a severe self-referential material shortage (machines), no active production line
    may finish a tick requiring more material inputs than were delivered, while producer_fill
    still reports the bottleneck."""
    w = make_world()
    c = w.cfg
    fac_b = c.buildings.index("factory")
    # Cut factory buildings sharply and clear commercial machines stock so machines are short.
    w.buildings[:, fac_b] = np.maximum(w.buildings[:, fac_b] // 6, 1)
    w.cap = w.buildings * c.unit_capacity[None, :]
    w.stock_comm[:, c.gi["machines"]] = 0.0
    for _ in range(3):
        w.step()
        L = w.last
        Q, Fin, A = L["Q"], L["Fin"], w._coefs()
        need = (A > 0) & (~c.is_labor)[None, None, :]
        Fg = np.where(c.is_labor[None, :], 1.0, Fin)
        lim_g = np.where(need, Fg[:, None, :], 1.0).min(-1)
        active = Q > 1e-6
        assert active.any()
        assert (lim_g[active] >= 1.0 - 1e-4).all(), lim_g[active].min()
        assert abs(w.latest("money_check")) < w.money0 * 1e-9
    # Bottleneck was signaled via planned producer_fill.
    assert w.series("producer_fill.machines").min() < 0.99


def test_machine_share_and_auto_share_prev_divide_by_completed_work(make_world):
    """When labor demand exceeds completed work (M + emp < D), machine_share.* and
    auto_share_prev must divide machine work by completed work, not demand."""
    w = make_world()
    c = w.cfg
    kw = c.works.index("knowledge_work")
    rw = c.works.index("research_work")
    # Boost agent capability and fleet, then starve human researchers while keeping R&D demand
    # high so R&D work demand exceeds completed work (M + emp < D).
    w.T["agent"][:] = 2.0
    w.agents[:] *= 5.0
    w.emp[:, c.WI[rw]] = 0.0
    w.M_cap[:] *= 5.0
    w.inc_s[:, 0] *= 5.0
    w.step()
    L = w.last
    lab = L["lab"]
    done = lab["M"] + lab["emp"]
    short = (lab["D"] > done + 1e-6) & (done > 1e-6) & (lab["M"] > 1e-6)
    assert short.any(), "expected a labor shortage with positive machine and completed work"
    expected = np.where(done > 1e-12, lab["M"] / np.maximum(done, 1e-12), 0.0)
    np.testing.assert_allclose(w.auto_share_prev, expected, rtol=1e-9, atol=1e-12)
    for j, work in enumerate(c.works):
        got = np.array([w.latest(f"machine_share.{work}", r) for r in c.regions])
        np.testing.assert_allclose(got, expected[:, j], rtol=1e-9, atol=1e-12)
        world_exp = lab["M"][:, j].sum() / max(done[:, j].sum(), 1e-12) if done[:, j].sum() > 1e-12 else 0.0
        assert w.latest(f"machine_share.{work}") == pytest.approx(world_exp, rel=1e-9, abs=1e-12)
    # Confirm completed-work share strictly exceeds demand-based share where short.
    assert (expected[short] > lab["M"][short] / lab["D"][short]).all()


def test_real_consumption_pantry_accounting_and_real_gdp(make_world):
    """real_consumption excludes pantry restocks and includes pantry draws, while real_gdp
    counts final market deliveries (matching nominal gdp at 2026 prices)."""
    c_w = make_world()
    c = c_w.cfg
    nonlab = ~c.is_labor

    # Case 1: Pantry restocking (halve pantries so households restock on the market).
    w_restock = make_world()
    w_restock.stock_hh *= 0.5
    w_restock.step()
    L = w_restock.last
    hh_bought = (L["qc"].sum(1) * L["F"])[:, nonlab].sum(1)
    hh_eat_bought = (L["qc_eat"].sum(1) * L["F"])[:, nonlab].sum(1)
    hh_drawn = w_restock.hh_drawn.sum((1, 2))
    real_other = ((L["q_pub"] + L["q_inv"] + L["q_rd"]) * L["F"])[:, nonlab].sum(1) + (L["rd_w"] * L["lab"]["f"]).sum(1)
    assert (hh_bought > hh_eat_bought + 1e-3).any(), "expected positive pantry restocking"
    got_rc = np.array([w_restock.latest("real_consumption", r) for r in c.regions])
    got_rgdp = np.array([w_restock.latest("real_gdp", r) for r in c.regions])
    np.testing.assert_allclose(got_rc, hh_eat_bought + hh_drawn, rtol=1e-9)
    np.testing.assert_allclose(got_rgdp, hh_bought + real_other, rtol=1e-9)
    assert (got_rc < hh_bought).any()

    # Case 2: Pantry draws (cut manual workers' income in North America so they draw on pantries).
    w_draw = make_world()
    na = c.ri["north_america"]
    mw = c.pop_types.index("manual_workers")
    w_draw.inc_s[na, mw] *= 0.2
    w_draw.M_pop[na, mw] = 0.0
    w_draw.step()
    L2 = w_draw.last
    hh_bought2 = (L2["qc"].sum(1) * L2["F"])[:, nonlab].sum(1)
    hh_eat_bought2 = (L2["qc_eat"].sum(1) * L2["F"])[:, nonlab].sum(1)
    hh_drawn2 = w_draw.hh_drawn.sum((1, 2))
    real_other2 = ((L2["q_pub"] + L2["q_inv"] + L2["q_rd"]) * L2["F"])[:, nonlab].sum(1) + (L2["rd_w"] * L2["lab"]["f"]).sum(1)
    assert hh_drawn2[na] > 1e-3, "expected positive pantry draw in North America"
    assert w_draw.latest("real_consumption", "north_america") == pytest.approx(hh_eat_bought2[na] + hh_drawn2[na], rel=1e-9)
    assert w_draw.latest("real_consumption", "north_america") > hh_eat_bought2[na]
    assert w_draw.latest("real_gdp", "north_america") == pytest.approx(hh_bought2[na] + real_other2[na], rel=1e-9)


def test_research_share_preserved_after_owner_funding_retries(make_world):
    """When owner funding retries scale down owner purchases, research_share compares the
    reduced R&D budget to the reduced investment budget rather than the pre-retry investment."""
    w = make_world()
    c = w.cfg
    na = c.ri["north_america"]
    # Drain NA owner cash and inflate planned owner spending so short_owner triggers a partial cut.
    w.M_cap[na] = 0.0
    w.inc_s[na, 0] *= 3.0
    w.step()
    L = w.last
    assert L["attempt"] > 0, "expected owner funding retry to fire"
    rs = w.latest("research_share", "north_america")
    ip = c.params["investment"]
    assert ip["rd_min"] - 1e-6 <= rs <= ip["rd_max"] + 1e-6
    assert rs >= w.rd_share0[na] - 1e-6
    if L["invest"][na] > 1e-12:
        assert rs == pytest.approx(L["rd_cap"][na] / L["invest"][na], rel=1e-9)


def test_tax_mode_switches_recorded_in_action_log_and_reports(make_world):
    """World.set_tax_auto switches appear in action_log and in both JSON and Markdown reports."""
    w = make_world()
    w.step()
    w.set_tax_auto(False, region="europe")
    w.step()
    w.set_tax_auto(True, region=None)
    w.step()

    tax_entries = [e for e in w.action_log if e.get("action") == "tax_mode"]
    assert len(tax_entries) == 2
    assert tax_entries[0]["mode"] == "manual" and tax_entries[0]["region"] == "europe" and tax_entries[0]["auto"] is False
    assert tax_entries[1]["mode"] == "auto" and tax_entries[1]["region"] is None and tax_entries[1]["auto"] is True

    rep = report.build(w)
    json.dumps(rep, allow_nan=False)
    assert rep["policy"]["tax_mode"]["europe"] == "auto"
    rep_tax = [e for e in rep["policy"]["action_log"] if e.get("action") == "tax_mode"]
    assert len(rep_tax) == 2 and all(e.get("date") for e in rep_tax)
    inc_lever = next(d for d in rep["policy"]["levers"] if d["lever"] == "income_tax")
    assert "tax_auto" in inc_lever and "effective" in inc_lever

    md = report.to_markdown(rep)
    assert "Income tax mode:" in md
    assert "tax_mode manual (europe)" in md
    assert "tax_mode auto (world)" in md

    # Mixed regional mode renders per-region summary in Markdown.
    w.set_tax_auto(False, region="north_america")
    md_mixed = report.to_markdown(report.build(w))
    assert "north_america: `manual`" in md_mixed
    assert "europe: `auto`" in md_mixed


def test_robot_placement_switches_gradually_between_physical_works(make_world):
    """Robots in service stay on their current physical work and switch gradually (at most
    switching.max_share per week) when another physical work pays more."""
    w = make_world()
    c = w.cfg
    Pi = np.where(~c.mental)[0]
    mw = list(Pi).index(c.works.index("manual_work"))
    sw = list(Pi).index(c.works.index("service_work"))
    na = c.ri["north_america"]

    # Give NA capable robots working on service_work, then make manual_work pay slightly more.
    w.T["robot"][na] = 4.0
    w.robots[na] = 5.0
    w.rob_dep_prev = np.zeros((c.R, len(Pi)))
    w.rob_dep_prev[na, sw] = 5.0
    w.rob_on[na] = 5.0
    # Ensure manual_work pays more than service_work in NA.
    w.preg[na, c.WG[c.works.index("manual_work")]] = 5.0
    w.preg[na, c.WG[c.works.index("service_work")]] = 1.0
    w.step()
    dep_w = w.last["lab"]["robots_dep_w"][na]
    cap = c.params["switching"]["max_share"]
    # At most max_share of the 5.0 robots on service_work could switch to manual_work in 1 week.
    assert dep_w[sw] >= 5.0 * (1.0 - cap) - 1e-6
    assert dep_w[mw] <= 5.0 * cap + 1e-6
