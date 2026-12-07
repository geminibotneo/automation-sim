import numpy as np
import pytest
from fastapi.testclient import TestClient

from sim import Config, LeverChange, World, fiscal
from sim.saves import from_dict, to_dict


@pytest.fixture
def trial():
    cfg = Config()
    cfg.params["fiscal"]["enabled"] = True
    return World(cfg)


def test_primary_spending_respects_financing_limits(trial):
    w = trial
    w.apply_changes([LeverChange("basic_income", 1.5)])
    w.cfg.params["fiscal"]["debt_limit_gdp"] = 0.02
    for _ in range(24):
        opening_cash = w.M_gov.copy()
        opening_debt = fiscal.debt(w)
        opening_loans = w.reserve_loans.copy()
        opening_arrears = w.interest_arrears.copy()
        annual_gdp = w.annual_gdp()
        available = fiscal.credit_available(w, annual_gdp, w.M_cap)
        w.step()

        def value(metric):
            return w.history[f"gov_{metric}"][-1][:-1]

        np.testing.assert_array_less(value("borrowing"), available + 1e-8)
        np.testing.assert_allclose(fiscal.debt(w) - opening_debt,
                                   value("borrowing") - value("principal_repaid"), atol=1e-9)
        np.testing.assert_allclose(w.reserve_loans - opening_loans,
                                   value("reserve_lent") - value("reserve_principal_repaid"), atol=1e-9)
        np.testing.assert_allclose(w.interest_arrears - opening_arrears,
                                   value("interest_due") - value("interest_paid"), atol=1e-9)
        np.testing.assert_allclose(w.M_gov - opening_cash,
                                   value("balance") + value("interest_due") - value("interest_paid")
                                   + value("borrowing") - value("principal_repaid")
                                   + value("reserve_principal_repaid") - value("reserve_lent"), atol=1e-9)
        np.testing.assert_allclose(value("revenue"),
                                   sum(value(k) for k in fiscal.TAXES) + value("reserve_interest"))
        assert (w.M_gov >= 0).all()
        assert (value("actual.basic_income") <= value("requested.basic_income") + 1e-9).all()
        assert w.latest("gov_funding_reduction") > 0
    assert (w.series("gov_borrowing")[1:] > 0).any()
    assert abs(w.latest("money_check")) < w.money0 * 1e-9
    assert (w.levers.resolved()["basic_income"] == 1.5).all()


def test_arrears_and_reserve_repayment_shortfall(trial):
    w = trial
    annual_gdp = w.annual_gdp() * 0.01
    w.bonds[:] = annual_gdp
    w.reserve_loans[:] = 100
    w.M_cap[:] = 5000
    credit = fiscal.credit_available(w, annual_gdp, w.M_cap)
    np.testing.assert_array_equal(credit, 0)  # Existing bonds exceed the new GDP-based ceiling.
    w.M_cap[:] = 0
    w.M_gov[:] = 0
    total_cash = w.total_money()
    zeros = np.zeros(w.cfg.R)
    interest = np.ones(w.cfg.R)
    flows = fiscal.settle(w, annual_gdp, credit, interest, zeros, zeros)
    np.testing.assert_array_equal(w.interest_arrears, 1)
    np.testing.assert_array_equal(w.reserve_loans, 100)
    np.testing.assert_array_equal(flows["reserve_principal_repaid"], 0)
    assert w.total_money() == pytest.approx(total_cash)

    w.M_cap[:] = 1
    flows = fiscal.settle(w, annual_gdp, credit, interest, zeros, zeros)
    np.testing.assert_allclose(flows["interest_paid"],
                               flows["reserve_principal_repaid"] + flows["reserve_interest"])
    np.testing.assert_array_equal(flows["principal_repaid"], 0)
    outstanding_interest = w.interest_arrears.copy() + interest

    w.M_gov[:] = 3
    flows = fiscal.settle(w, annual_gdp, credit, interest, zeros, zeros)
    np.testing.assert_array_equal(w.interest_arrears, 0)
    np.testing.assert_allclose(flows["interest_paid"], outstanding_interest)
    assert (flows["reserve_principal_repaid"] > 0).all()


def test_old_fiscal_saves_migrate_and_trial_resumes(trial):
    saved = to_dict(trial)
    for name in ("fiscal_active", "legacy_debt", "bonds", "interest_arrears", "reserve_loans", "cb_money"):
        del saved["state"][name]
    saved["state"]["M_gov"]["__nd__"][:2] = [-10, 5]
    for name in fiscal.METRICS:
        del saved["history"][name]
    trial_total = trial.total_money()
    old_cash = np.array(saved["state"]["M_gov"]["__nd__"])
    expected = trial_total - trial.M_gov.sum() + trial.legacy_debt.sum() + old_cash.sum()
    migrated = from_dict(saved, trial.cfg)
    assert migrated.total_money() == pytest.approx(expected)
    assert migrated.legacy_debt[0] == 10 and migrated.M_gov[1] == 5
    assert not migrated.history.get("gov_worker_tax")
    # Keep the existing cash baseline when testing a synthetic save.
    migrated.money0 = expected
    for _ in range(12):
        migrated.step()
    loaded = from_dict(to_dict(migrated), Config())
    assert loaded.fiscal_active
    loaded.step()
    migrated.step()
    for name in migrated.history:
        np.testing.assert_array_equal(loaded.history[name][-1], migrated.history[name][-1])


def test_budget_api_world_and_regional(trial, monkeypatch):
    from server import app
    from types import SimpleNamespace

    monkeypatch.setattr(app, "game", SimpleNamespace(world=trial, cfg=trial.cfg))
    policies = trial.levers.resolved()
    trial.step([LeverChange("automation_tax", 0.5, key="robots")])
    for key in ("public_spending", "rd_funding", "unemployment_benefit", "basic_income"):
        np.testing.assert_array_equal(trial.levers.resolved()[key], policies[key])
    client = TestClient(app.app)
    world = client.get("/api/state/budget").json()
    assert world["financing_active"] and world["itemized_flows_available"]
    assert client.get("/api/state/budget?region=invalid").status_code == 404
    regions = [client.get("/api/state/budget", params={"region": region}).json()["metrics"]
               for region in trial.cfg.regions]
    for name, value in world["metrics"].items():
        if name != "debt_to_gdp":
            assert value == pytest.approx(sum(row[name] for row in regions))
    m = world["metrics"]
    assert m["debt_to_gdp"] == pytest.approx(m["gov_debt"] / m["gov_annual_gdp"])


def test_central_bank_liquidity_responds_to_cpi_and_conserves_money(trial):
    w = trial
    annual_gdp = np.full(w.cfg.R, 5200.0)
    zeros = np.zeros(w.cfg.R)
    # Deflation: CPI below cpi0 -> positive issuance into M_cap, exact money conservation.
    w.pg *= 0.5
    w.preg *= 0.5
    cap_before = w.M_cap.copy()
    flows = fiscal.settle(w, annual_gdp, zeros, zeros, zeros, zeros)
    assert (flows["cb_issuance"] > 0).all()
    np.testing.assert_allclose(w.cb_money, flows["cb_issuance"])
    np.testing.assert_allclose(w.M_cap - cap_before, flows["cb_issuance"] + flows["reserve_lent"]
                               - flows["reserve_principal_repaid"] - flows["reserve_interest"])
    assert abs(w.total_money() - w.money0) < w.money0 * 1e-9

    # Inflation: CPI above cpi0 -> withdrawal bounded by owner liquidity buffer.
    w.pg *= 4.0
    w.preg *= 4.0
    buf = np.maximum(w.inc_s[:, 0], 0) * w.cfg.params["fiscal"]["owner_buffer_weeks"]
    w.M_cap[:] = buf + 1.0
    total_before = w.total_money()
    flows = fiscal.settle(w, annual_gdp, zeros, zeros, zeros, zeros)
    assert (flows["cb_issuance"] < 0).all()
    assert (w.M_cap >= buf - 1e-9).all()
    assert w.total_money() == pytest.approx(total_before)
