"""Step definitions for tests/features/fiscal.feature (pytest-bdd)."""
import copy
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenarios, then, when

from server import app
from sim import LeverChange, fiscal
from sim.config import CAP

scenarios("features/fiscal.feature")


@pytest.fixture
def ctx():
    data = {}
    yield data
    client = data.get("client")
    if client is not None:
        client.close()


# ---------------------------------------------------------------- Given
@given("a new world with government financing enabled")
def new_fiscal_world(ctx, make_world):
    w = make_world()
    assert w.fiscal_active
    ctx["world"] = w
    ctx["initial_policies"] = {k: v.copy() for k, v in w.levers.resolved().items()}


@given(parsers.parse(
    "annual GDP falls to {pct:g}% of its starting level with bonds equal to GDP and owners owing {loans:g} in reserve loans to the treasury"
))
def gdp_collapse_with_debt(ctx, pct, loans):
    w = ctx["world"]
    annual_gdp = w.annual_gdp() * (pct / 100.0)
    w.bonds[:] = annual_gdp
    w.reserve_loans[:] = loans
    ctx["annual_gdp"] = annual_gdp


# ---------------------------------------------------------------- When
@when(parsers.parse('global lever "{lever}" is set to {value:g}'))
def set_global_lever(ctx, lever, value):
    ctx["world"].apply_changes([LeverChange(lever, value)])


@when(parsers.parse("the debt limit is lowered to {pct:g}% of annual GDP"))
def lower_debt_limit(ctx, pct):
    w = ctx["world"]
    w.cfg = copy.deepcopy(w.cfg)
    w.cfg.params["fiscal"]["debt_limit_gdp"] = pct / 100.0


@when(parsers.parse("prices are shocked to {pct:g}% of baseline"))
def shock_prices(ctx, pct):
    w = ctx["world"]
    factor = pct / 100.0
    w.pg *= factor
    w.preg *= factor


@when(parsers.parse("the simulation runs for {weeks:d} weeks"))
def run_weeks_recording_accounting(ctx, weeks):
    w = ctx["world"]
    records = []
    for _ in range(weeks):
        opening_cash = w.M_gov.copy()
        opening_debt = fiscal.debt(w)
        opening_loans = w.reserve_loans.copy()
        opening_arrears = w.interest_arrears.copy()
        available = fiscal.credit_available(w, w.annual_gdp(), w.M_cap)
        w.step()
        records.append({
            "opening_cash": opening_cash,
            "opening_debt": opening_debt,
            "opening_loans": opening_loans,
            "opening_arrears": opening_arrears,
            "available": available,
            "closing_cash": w.M_gov.copy(),
            "closing_debt": fiscal.debt(w),
            "closing_loans": w.reserve_loans.copy(),
            "closing_arrears": w.interest_arrears.copy(),
            "flows": {k: w.history[f"gov_{k}"][-1][:-1].copy() for k in (
                "borrowing", "principal_repaid", "reserve_lent", "reserve_principal_repaid",
                "interest_due", "interest_paid", "balance", "revenue", "reserve_interest",
                "actual.basic_income", "requested.basic_income", *fiscal.TAXES,
            )},
            "funding_reduction": w.latest("gov_funding_reduction"),
        })
    ctx["weeks"] = records


@when(parsers.parse("owners and the treasury both have {cash:g} cash and {interest:g} in bond interest is due to owners"))
def settle_with_no_cash(ctx, cash, interest):
    w = ctx["world"]
    w.M_cap[:] = cash
    w.M_gov[:] = cash
    ctx["net_money_before"] = w.total_money()
    zeros = np.zeros(w.cfg.R)
    due = np.full(w.cfg.R, interest)
    ctx["flows"] = fiscal.settle(w, ctx["annual_gdp"], ctx["credit"], due, zeros, zeros)


@when(parsers.parse("owners hold {cash:g} in cash and another {interest:g} in bond interest is due to owners"))
def settle_with_owner_cash(ctx, cash, interest):
    w = ctx["world"]
    w.M_cap[:] = cash
    ctx["net_money_before"] = w.total_money()
    zeros = np.zeros(w.cfg.R)
    due = np.full(w.cfg.R, interest)
    ctx["flows"] = fiscal.settle(w, ctx["annual_gdp"], ctx["credit"], due, zeros, zeros)


@when(parsers.parse("the treasury holds {cash:g} in cash and another {interest:g} in bond interest is due to owners"))
def settle_with_treasury_cash(ctx, cash, interest):
    w = ctx["world"]
    zeros = np.zeros(w.cfg.R)
    due = np.full(w.cfg.R, interest)
    ctx["outstanding_interest"] = w.interest_arrears.copy() + due
    w.M_gov[:] = cash
    ctx["net_money_before"] = w.total_money()
    ctx["flows"] = fiscal.settle(w, ctx["annual_gdp"], ctx["credit"], due, zeros, zeros)


@when(parsers.parse("prices fall to {pct:g}% of baseline and weekly fiscal settlement runs"))
def deflation_and_settle(ctx, pct):
    w = ctx["world"]
    factor = pct / 100.0
    w.pg *= factor
    w.preg *= factor
    ctx["cap_before"] = w.M_cap.copy()
    ctx["pop_before"] = w.M_pop[:, w.cfg.WI].sum(1).copy()
    annual_gdp = np.full(w.cfg.R, 5200.0)
    zeros = np.zeros(w.cfg.R)
    ctx["flows"] = fiscal.settle(w, annual_gdp, zeros, zeros, zeros, zeros)


@when(parsers.parse("prices rise to {pct:g}% of baseline with owner cash {above:g} above the liquidity buffer"))
def inflation_above_buffer(ctx, pct, above):
    w = ctx["world"]
    factor = pct / 100.0
    w.pg *= factor
    w.preg *= factor
    buf = np.maximum(w.inc_s[:, CAP], 0) * w.cfg.params["fiscal"]["owner_buffer_weeks"]
    w.M_cap[:] = buf + above
    ctx["owner_buffer"] = buf
    ctx["net_money_before"] = w.total_money()


@when("weekly fiscal settlement runs")
def run_fiscal_settlement(ctx):
    w = ctx["world"]
    annual_gdp = np.full(w.cfg.R, 5200.0)
    zeros = np.zeros(w.cfg.R)
    ctx["flows"] = fiscal.settle(w, annual_gdp, zeros, zeros, zeros, zeros)


@when(parsers.parse(
    'global lever "{lever}" for "{key}" is set to {value:g} and the simulation advances {weeks:d} week'
))
def set_keyed_lever_and_step(ctx, monkeypatch, lever, key, value, weeks):
    w = ctx["world"]
    monkeypatch.setattr(app, "game", SimpleNamespace(world=w, cfg=w.cfg))
    for i in range(weeks):
        changes = [LeverChange(lever, value, key=key)] if i == 0 else None
        w.step(changes)
    ctx["client"] = TestClient(app.app)


# ---------------------------------------------------------------- Then
@then("every week borrowing stays within available credit")
def check_borrowing_within_credit(ctx):
    for rec in ctx["weeks"]:
        np.testing.assert_array_less(rec["flows"]["borrowing"], rec["available"] + 1e-8)


@then("every week debt, reserve loans, interest arrears, and treasury cash reconcile with weekly flows")
def check_weekly_reconciliation(ctx):
    for rec in ctx["weeks"]:
        f = rec["flows"]
        np.testing.assert_allclose(rec["closing_debt"] - rec["opening_debt"],
                                   f["borrowing"] - f["principal_repaid"], atol=1e-9)
        np.testing.assert_allclose(rec["closing_loans"] - rec["opening_loans"],
                                   f["reserve_lent"] - f["reserve_principal_repaid"], atol=1e-9)
        np.testing.assert_allclose(rec["closing_arrears"] - rec["opening_arrears"],
                                   f["interest_due"] - f["interest_paid"], atol=1e-9)
        np.testing.assert_allclose(rec["closing_cash"] - rec["opening_cash"],
                                   f["balance"] + f["interest_due"] - f["interest_paid"]
                                   + f["borrowing"] - f["principal_repaid"]
                                   + f["reserve_principal_repaid"] - f["reserve_lent"], atol=1e-9)


@then("every week government revenue equals total tax receipts plus reserve interest")
def check_revenue_reconciles(ctx):
    for rec in ctx["weeks"]:
        f = rec["flows"]
        np.testing.assert_allclose(f["revenue"], sum(f[k] for k in fiscal.TAXES) + f["reserve_interest"])


@then("every week treasury cash stays nonnegative")
def check_treasury_nonnegative(ctx):
    for rec in ctx["weeks"]:
        assert (rec["closing_cash"] >= 0).all()


@then("every week actual basic income does not exceed requested basic income")
def check_actual_le_requested_ubi(ctx):
    for rec in ctx["weeks"]:
        f = rec["flows"]
        assert (f["actual.basic_income"] <= f["requested.basic_income"] + 1e-9).all()


@then("every week primary spending is scaled down due to funding limits")
def check_funding_reduction_positive(ctx):
    for rec in ctx["weeks"]:
        assert rec["funding_reduction"] > 0


@then("the government borrows during the run")
def check_borrowing_occurred(ctx):
    assert (ctx["world"].series("gov_borrowing") > 0).any()


@then("money is conserved on every tick")
def check_money_conserved_every_tick(ctx):
    w = ctx["world"]
    assert np.abs(w.series("money_check")).max() < w.money0 * 1e-9


@then(parsers.parse('the requested "{lever}" lever setting stays at {value:g}'))
def check_lever_preserved(ctx, lever, value):
    assert (ctx["world"].levers.resolved()[lever] == value).all()


@then(parsers.parse("no new credit is available even when owners hold {cash:g} in cash"))
def check_zero_credit(ctx, cash):
    w = ctx["world"]
    w.M_cap[:] = cash
    credit = fiscal.credit_available(w, ctx["annual_gdp"], w.M_cap)
    np.testing.assert_array_equal(credit, 0)
    ctx["credit"] = credit


@then(parsers.parse("unpaid bond interest accrues as {amount:g} in arrears"))
def check_arrears_accrued(ctx, amount):
    np.testing.assert_array_equal(ctx["world"].interest_arrears, amount)


@then(parsers.parse("owners' reserve loans remain at {loans:g} with {repaid:g} principal repaid"))
def check_reserve_loans_unchanged(ctx, loans, repaid):
    np.testing.assert_array_equal(ctx["world"].reserve_loans, loans)
    np.testing.assert_array_equal(ctx["flows"]["reserve_principal_repaid"], repaid)


@then("net money (circulating money minus central bank issuance) is unchanged by settlement")
def check_net_money_unchanged(ctx):
    assert ctx["world"].total_money() == pytest.approx(ctx["net_money_before"])


@then("owners' reserve loan repayments into the treasury fund the bond interest paid")
def check_reserve_repayments_cover_interest(ctx):
    flows = ctx["flows"]
    np.testing.assert_allclose(flows["interest_paid"],
                               flows["reserve_principal_repaid"] + flows["reserve_interest"])


@then("no bond principal is repaid")
def check_no_bond_principal_repaid(ctx):
    np.testing.assert_array_equal(ctx["flows"]["principal_repaid"], 0)


@then("all bond interest arrears are cleared")
def check_arrears_cleared(ctx):
    np.testing.assert_array_equal(ctx["world"].interest_arrears, 0)


@then("all outstanding bond interest is paid to owners")
def check_outstanding_interest_paid(ctx):
    np.testing.assert_allclose(ctx["flows"]["interest_paid"], ctx["outstanding_interest"])


@then("owners also repay reserve loan principal to the treasury")
def check_reserve_principal_repaid(ctx):
    assert (ctx["flows"]["reserve_principal_repaid"] > 0).all()


@then("the central bank issues positive liquidity into worker savings")
def check_cb_positive_issuance(ctx):
    assert (ctx["flows"]["cb_issuance"] > 0).all()


@then("central bank money matches net issuance")
def check_cb_money_matches(ctx):
    np.testing.assert_allclose(ctx["world"].cb_money, ctx["flows"]["cb_issuance"])


@then("worker savings reflect issuance and owner cash reflects reserve loan flows")
def check_owner_cash_flows(ctx):
    flows = ctx["flows"]
    w = ctx["world"]
    np.testing.assert_allclose(
        w.M_pop[:, w.cfg.WI].sum(1) - ctx["pop_before"],
        flows["cb_issuance"],
    )
    np.testing.assert_allclose(
        w.M_cap - ctx["cap_before"],
        flows["reserve_lent"] - flows["reserve_principal_repaid"] - flows["reserve_interest"],
    )


@then("net money (circulating money minus central bank issuance) matches the starting baseline")
def check_net_money_baseline(ctx):
    w = ctx["world"]
    assert abs(w.total_money() - w.money0) < w.money0 * 1e-9


@then("the central bank withdraws liquidity")
def check_cb_withdrawal(ctx):
    assert (ctx["flows"]["cb_issuance"] < 0).all()


@then("owner cash stays at or above the liquidity buffer")
def check_owner_cash_above_buffer(ctx):
    assert (ctx["world"].M_cap >= ctx["owner_buffer"] - 1e-9).all()


@then("cumulative central bank liquidity issuance is positive")
def check_cumulative_cb_positive(ctx):
    w = ctx["world"]
    assert w.series("gov_cb_issuance").sum() > 0
    assert w.latest("gov_cb_money") > 0


@then("cumulative central bank liquidity issuance is negative")
def check_cumulative_cb_negative(ctx):
    w = ctx["world"]
    assert w.series("gov_cb_issuance").sum() < 0
    assert w.latest("gov_cb_money") < 0


@then("world CPI moves back toward 1.0 without overshooting")
def check_cpi_recovers_upward(ctx):
    cpi = ctx["world"].series("cpi")[1:]
    assert cpi[-1] > cpi[0]
    assert cpi.max() < 1.05


@then("world CPI moves back toward 1.0 without undershooting")
def check_cpi_recovers_downward(ctx):
    cpi = ctx["world"].series("cpi")[1:]
    assert cpi[-1] < cpi[0]
    assert cpi.min() > 0.95


@then("requested spending levers are unchanged")
def check_spending_levers_unchanged(ctx):
    w = ctx["world"]
    for key in ("public_spending", "rd_funding", "unemployment_benefit", "basic_income"):
        np.testing.assert_array_equal(w.levers.resolved()[key], ctx["initial_policies"][key])


@then("the budget API reports active financing and itemized flows for the world")
def check_budget_api_world(ctx):
    world_budget = ctx["client"].get("/api/state/budget").json()
    assert world_budget["financing_active"] and world_budget["itemized_flows_available"]
    ctx["world_budget"] = world_budget


@then("the budget API returns 404 for an unknown region")
def check_budget_api_invalid_region(ctx):
    assert ctx["client"].get("/api/state/budget?region=invalid").status_code == 404


@then("world budget totals equal the sum of all regional budgets")
def check_budget_api_regional_sum(ctx):
    w = ctx["world"]
    regions = [ctx["client"].get("/api/state/budget", params={"region": region}).json()["metrics"]
               for region in w.cfg.regions]
    for name, value in ctx["world_budget"]["metrics"].items():
        if name not in ("debt_to_gdp", "gov_tax_scale"):
            assert value == pytest.approx(sum(row[name] for row in regions))


@then("world debt-to-GDP equals world government debt divided by world annual GDP")
def check_budget_api_debt_to_gdp(ctx):
    m = ctx["world_budget"]["metrics"]
    assert m["debt_to_gdp"] == pytest.approx(m["gov_debt"] / m["gov_annual_gdp"])


@when("automatic taxation is switched to manual mode")
def switch_tax_manual(ctx):
    ctx["world"].set_tax_auto(False)


@when("automatic taxation is switched back to automatic mode")
def switch_tax_auto(ctx):
    ctx["world"].set_tax_auto(True)


@then("the regional tax scale rises above 1.0 to fund the deficit")
def check_tax_scale_rises(ctx):
    assert (ctx["world"].tax_scale > 1.0).all()


@then("the regional tax scale resets to 1.0 under manual control")
def check_tax_scale_resets(ctx):
    w = ctx["world"]
    assert not w.tax_auto.any()
    np.testing.assert_array_equal(w.tax_scale, 1.0)


@then("automatic taxation is active again")
def check_tax_auto_restored(ctx):
    assert ctx["world"].tax_auto.all()



@given("monetary intervention is enabled")
def enable_monetary_intervention(ctx):
    w = ctx["world"]
    w.cfg = copy.deepcopy(w.cfg)
    w.cfg.params["fiscal"]["cb_speed"] = 0.15


@pytest.mark.parametrize("price_factor", [0.5, 2.0])
def test_monetary_intervention_disabled_by_default(make_world, price_factor):
    w = make_world()
    w.pg *= price_factor
    w.preg *= price_factor
    before = w.total_money()
    z = np.zeros(w.cfg.R)
    flows = fiscal.settle(w, w.annual_gdp(), z, z, z, z)
    np.testing.assert_array_equal(flows["cb_issuance"], 0)
    np.testing.assert_array_equal(w.cb_money, 0)
    assert w.total_money() == pytest.approx(before)


@pytest.mark.parametrize("cash,loans,bonds,arrears,interest,direction", [
    (1000, 0, 0, 0, 0, -1),
    (0, 1000, 0, 0, 0, -1),
    (0, 0, 1000, 0, 0, 1),
    (0, 0, 0, 1000, 0, 1),
    (100, 0, 0, 0, 10, -1),
    (100, 1000, 1000, 0, 0, 0),
])
def test_tax_rule_accounts_for_net_assets(make_world, cash, loans, bonds, arrears, interest, direction):
    w = make_world()
    w.M_gov[:] = cash
    w.reserve_loans[:] = loans
    w.bonds[:] = bonds
    w.legacy_debt[:] = 0
    w.interest_arrears[:] = arrears
    w.tax_scale[:] = 1
    fiscal.update_tax_scale(w, np.full(w.cfg.R, 100.), np.full(w.cfg.R, 100.),
                            np.zeros(w.cfg.R), np.full(w.cfg.R, interest))
    np.testing.assert_array_equal(np.sign(w.tax_scale - 1), direction)


def test_reserve_rich_government_does_not_raise_zero_taxes(make_world):
    w = make_world()
    w.M_gov[:] = 1e6
    w.reserve_loans[:] = 0
    w.bonds[:] = w.legacy_debt[:] = w.interest_arrears[:] = 0
    w.tax_scale[:] = 1
    fiscal.update_tax_scale(w, np.zeros(w.cfg.R), np.ones(w.cfg.R), np.zeros(w.cfg.R))
    np.testing.assert_array_equal(w.tax_scale, 1)
