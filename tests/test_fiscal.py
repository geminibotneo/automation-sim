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
from sim.saves import from_dict, to_dict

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


@given("the default 2026 to 2050 baseline simulation")
def default_baseline_world(ctx, baseline):
    ctx["world"] = baseline


@given(parsers.parse(
    "annual GDP falls to {pct:g}% of its starting level with bonds equal to GDP and owners owing {loans:g} in reserve loans to the treasury"
))
def gdp_collapse_with_debt(ctx, pct, loans):
    w = ctx["world"]
    annual_gdp = w.annual_gdp() * (pct / 100.0)
    w.bonds[:] = annual_gdp
    w.reserve_loans[:] = loans
    ctx["annual_gdp"] = annual_gdp


@given(parsers.parse(
    "a legacy save from before government financing with {neg_cash:g} and {pos_cash:g} in regional government cash"
))
def legacy_fiscal_save(ctx, make_world, neg_cash, pos_cash):
    w = make_world()
    assert w.fiscal_active
    saved = to_dict(w)
    for name in ("fiscal_active", "legacy_debt", "bonds", "interest_arrears", "reserve_loans", "cb_money"):
        del saved["state"][name]
    saved["state"]["M_gov"]["__nd__"][:2] = [neg_cash, pos_cash]
    for name in fiscal.METRICS:
        del saved["history"][name]
    old_cash = np.array(saved["state"]["M_gov"]["__nd__"])
    ctx["world"] = w
    ctx["legacy_save"] = saved
    ctx["expected_total_money"] = w.total_money() - w.M_gov.sum() + w.legacy_debt.sum() + old_cash.sum()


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


@when("the legacy save is loaded")
def load_legacy_save(ctx):
    w = ctx["world"]
    migrated = from_dict(ctx["legacy_save"], w.cfg)
    ctx["migrated"] = migrated


@when(parsers.parse("the migrated world runs for {weeks:d} weeks and is saved and reloaded"))
def run_migrated_and_roundtrip(ctx, weeks):
    migrated = ctx["migrated"]
    # Keep the existing cash baseline when testing a synthetic save.
    migrated.money0 = ctx["expected_total_money"]
    for _ in range(weeks):
        migrated.step()
    ctx["reloaded"] = from_dict(to_dict(migrated), migrated.cfg)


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
    assert (ctx["world"].series("gov_borrowing")[1:] > 0).any()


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


@then("the central bank issues positive liquidity into owner cash")
def check_cb_positive_issuance(ctx):
    assert (ctx["flows"]["cb_issuance"] > 0).all()


@then("central bank money matches net issuance")
def check_cb_money_matches(ctx):
    np.testing.assert_allclose(ctx["world"].cb_money, ctx["flows"]["cb_issuance"])


@then("owner cash reflects issuance and reserve loan flows")
def check_owner_cash_flows(ctx):
    flows = ctx["flows"]
    np.testing.assert_allclose(
        ctx["world"].M_cap - ctx["cap_before"],
        flows["cb_issuance"] + flows["reserve_lent"]
        - flows["reserve_principal_repaid"] - flows["reserve_interest"],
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
    assert w.series("gov_cb_issuance")[1:].sum() > 0
    assert w.latest("gov_cb_money") > 0


@then("cumulative central bank liquidity issuance is negative")
def check_cumulative_cb_negative(ctx):
    w = ctx["world"]
    assert w.series("gov_cb_issuance")[1:].sum() < 0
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


@then(parsers.parse("final world CPI stays between {low:g} and {high:g}"))
def check_final_cpi_band(ctx, low, high):
    cpi = ctx["world"].latest("cpi")
    assert low <= cpi <= high, cpi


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
        if name != "debt_to_gdp":
            assert value == pytest.approx(sum(row[name] for row in regions))


@then("world debt-to-GDP equals world government debt divided by world annual GDP")
def check_budget_api_debt_to_gdp(ctx):
    m = ctx["world_budget"]["metrics"]
    assert m["debt_to_gdp"] == pytest.approx(m["gov_debt"] / m["gov_annual_gdp"])


@then(parsers.parse(
    "negative government cash becomes {debt:g} in legacy debt and positive cash stays {cash:g} in the treasury"
))
def check_legacy_cash_migration(ctx, debt, cash):
    migrated = ctx["migrated"]
    assert migrated.legacy_debt[0] == debt and migrated.M_gov[1] == cash


@then("total money is preserved across migration")
def check_migration_money_preserved(ctx):
    assert ctx["migrated"].total_money() == pytest.approx(ctx["expected_total_money"])


@then("itemized government tax history starts empty")
def check_migration_tax_history_empty(ctx):
    for tax in fiscal.TAXES:
        assert not ctx["migrated"].history.get(f"gov_{tax}")


@then("government financing remains active")
def check_reloaded_fiscal_active(ctx):
    assert ctx["reloaded"].fiscal_active


@then("stepping both worlds produces identical history")
def check_identical_step_history(ctx):
    migrated = ctx["migrated"]
    reloaded = ctx["reloaded"]
    reloaded.step()
    migrated.step()
    assert set(reloaded.history) == set(migrated.history)
    for name in migrated.history:
        np.testing.assert_array_equal(reloaded.history[name], migrated.history[name])
