"""Regional treasury and its claims on the private sector."""
from __future__ import annotations

import numpy as np

from .config import CAP


SPENDING = ("public_services", "public_rd", "unemployment_benefits", "basic_income")
TAXES = ("worker_tax", "owner_tax", "agent_tax", "robot_tax")
FLOWS = ("primary_balance", "interest_due", "interest_paid", "borrowing", "principal_repaid",
         "reserve_lent", "reserve_principal_repaid", "reserve_interest", "funding_reduction",
         "cb_issuance")
STOCKS = ("treasury_cash", "legacy_debt", "interest_arrears", "borrowing_headroom",
          "reserve_loans", "annual_gdp", "cb_money", "tax_scale")
METRICS = (
    *(f"gov_{name}" for name in (*TAXES, *FLOWS, *STOCKS)),
    *(f"gov_{kind}.{name}" for name in SPENDING for kind in ("requested", "actual")),
)


def open_treasury(w):
    """Move signed cash left by the settle-in into cash and an opening creditor ledger.

    Legacy debt bears no interest. Its counterpart starts as a negative cash
    adjustment and rises to zero as principal is repaid.
    """
    w.legacy_debt = np.maximum(-w.M_gov, 0)
    w.M_gov = np.maximum(w.M_gov, 0)


def initialize(w):
    w.fiscal_active = w.cfg.params["fiscal"]["enabled"]
    w.legacy_debt = np.zeros(w.cfg.R)
    w.bonds = np.zeros(w.cfg.R)
    w.interest_arrears = np.zeros(w.cfg.R)
    w.reserve_loans = np.zeros(w.cfg.R)
    w.cb_money = np.zeros(w.cfg.R)
    w.tax_scale = np.ones(w.cfg.R)
    w.tax_auto = np.full(w.cfg.R, bool(w.cfg.params["fiscal"].get("auto_balance", False)))
    if w.fiscal_active:
        open_treasury(w)


def apply_tax_scale(w, pol):
    """Scale income_tax rates in regions under the laissez-faire balanced-budget rule."""
    if not w.fiscal_active or not w.tax_auto.any():
        return
    mx = w.cfg.lever_defs["income_tax"]["max"]
    scale = np.where(w.tax_auto, w.tax_scale, 1.0)
    for k in w.cfg.lever_defs["income_tax"]["keys"]:
        pol[f"income_tax.{k}"] = np.clip(pol[f"income_tax.{k}"] * scale, 0.0, mx)


def update_tax_scale(w, gov_rev, requested_primary, interest_due, reserve_interest=0.0):
    """Laissez-faire balanced-budget rule (spec government): cut income taxes on a surplus,
    raise them on a deficit, toward funding outlays and restoring a target net financial reserve."""
    p = w.cfg.params["fiscal"]
    if not w.fiscal_active or not p.get("auto_balance", False) or not w.tax_auto.any():
        return
    speed = p.get("auto_balance_speed", 0.10)
    max_step = p.get("auto_balance_max_step", 0.25)
    paydown = p.get("auto_balance_debt_paydown", 0.005)
    lo = p.get("auto_balance_min_scale", 0.05)
    hi = p.get("auto_balance_max_scale", 3.0)
    debt_now = w.bonds + w.legacy_debt + w.interest_arrears
    target_reserve = p.get("auto_balance_reserve_weeks", 1.0) * requested_primary
    net_assets = w.M_gov + w.reserve_loans - debt_now
    # Amortize excess assets / liabilities gradually; reserve interest is revenue,
    # while repayments merely exchange a loan asset for cash.
    target_rev = np.maximum(requested_primary + interest_due
                            + (target_reserve - net_assets) * paydown - reserve_interest, 0)
    ratio = np.where(gov_rev > 1e-9, target_rev / np.maximum(gov_rev, 1e-9), np.where(target_rev > 1e-9, 1.0 + max_step, 1.0))
    adj = np.clip(ratio - 1.0, -max_step, max_step)
    next_scale = np.clip(w.tax_scale * (1.0 + speed * adj), lo, hi)
    w.tax_scale = np.where(w.tax_auto, next_scale, w.tax_scale)


def debt(w):
    return w.bonds + w.legacy_debt + np.maximum(-w.M_gov, 0)


def debt_limit(w, annual_gdp):
    return w.cfg.params["fiscal"]["debt_limit_gdp"] * annual_gdp


def credit_available(w, annual_gdp, owner_cash):
    p = w.cfg.params["fiscal"]
    cash_buffer = np.maximum(w.inc_s[:, CAP], 0) * p["owner_buffer_weeks"]
    headroom = np.maximum(debt_limit(w, annual_gdp) - w.bonds - w.legacy_debt, 0)
    return np.minimum(headroom, np.maximum(owner_cash - cash_buffer, 0))


def weekly_rate(annual):
    return np.expm1(np.log1p(annual) / 52)


def settle(w, annual_gdp, available, interest_due, revenue, primary):
    """Settle a cleared week's budget, then apply the treasury's financing rules."""
    p = w.cfg.params["fiscal"]
    funding = w.M_gov + revenue + available
    interest_paid = np.minimum(w.interest_arrears + interest_due, funding)
    w.interest_arrears += interest_due - interest_paid
    borrowing = np.minimum(available, np.maximum(primary + interest_paid - w.M_gov - revenue, 0))
    w.bonds += borrowing
    w.M_cap += interest_paid - borrowing
    w.M_gov = np.maximum(w.M_gov + revenue + borrowing - interest_paid - primary, 0)

    reserve_interest = np.minimum(w.reserve_loans * weekly_rate(p["reserve_rate"]),
                                  np.maximum(w.M_cap, 0))
    reserve_principal = np.minimum(w.reserve_loans / p["reserve_term_weeks"],
                                   np.maximum(w.M_cap - reserve_interest, 0))
    w.reserve_loans -= reserve_principal
    w.M_cap -= reserve_principal + reserve_interest
    w.M_gov += reserve_principal + reserve_interest

    arrears_paid = np.minimum(w.interest_arrears, w.M_gov)
    w.interest_arrears -= arrears_paid
    interest_paid += arrears_paid
    w.M_gov -= arrears_paid
    w.M_cap += arrears_paid

    buffer = p["treasury_buffer_weeks"] * revenue
    excess = np.maximum(w.M_gov - buffer, 0)
    bond_repaid = np.minimum(w.bonds, excess)
    w.bonds -= bond_repaid
    legacy_repaid = np.minimum(w.legacy_debt, excess - bond_repaid)
    w.legacy_debt -= legacy_repaid
    principal_repaid = bond_repaid + legacy_repaid
    w.M_gov -= principal_repaid
    w.M_cap += bond_repaid

    reserve_limit = p["reserve_limit_income_weeks"] * np.maximum(w.inc_s[:, CAP], 0)
    reserve_lent = np.minimum(np.maximum(w.M_gov - buffer, 0),
                             np.maximum(reserve_limit - w.reserve_loans, 0))
    w.reserve_loans += reserve_lent
    w.M_gov -= reserve_lent
    w.M_cap += reserve_lent

    cb_speed = p.get("cb_speed", 0.0)
    cb_max = p.get("cb_max_weekly_rate", 0.0)
    owner_buf = np.maximum(w.inc_s[:, CAP], 0) * p["owner_buffer_weeks"]
    cap_room = np.maximum(w.M_cap - owner_buf, 0)
    pop_room = np.maximum(w.M_pop[:, w.cfg.WI], 0).sum(1)
    if cb_speed > 0 and cb_max > 0 and w.cpi0 is not None:
        cpi_now = w._cpi(w._buyer_prices())
        gap = np.log(w.cpi0 / np.maximum(cpi_now, 1e-12))
        weekly_gdp = np.maximum(annual_gdp / 52.0, 1e-9)
        raw = np.clip(cb_speed * gap, -cb_max, cb_max) * weekly_gdp
        cb_issuance = np.maximum(raw, -(cap_room + pop_room))
    else:
        cb_issuance = np.zeros(w.cfg.R)
    pos = np.maximum(cb_issuance, 0.0)
    neg = np.minimum(cb_issuance, 0.0)
    cap_take = np.minimum(-neg, cap_room)
    pop_take = -neg - cap_take
    w.M_cap -= cap_take
    if (pos > 0).any():
        nw = w.N[:, w.cfg.WI]
        w.M_pop[:, w.cfg.WI] += pos[:, None] * nw / np.maximum(nw.sum(1, keepdims=True), 1e-300)
    if (pop_take > 0).any():
        mp = np.maximum(w.M_pop[:, w.cfg.WI], 0)
        w.M_pop[:, w.cfg.WI] -= pop_take[:, None] * mp / np.maximum(mp.sum(1, keepdims=True), 1e-300)
    w.cb_money += cb_issuance
    return dict(
        interest_due=interest_due, interest_paid=interest_paid, borrowing=borrowing,
        principal_repaid=principal_repaid, reserve_lent=reserve_lent,
        reserve_principal_repaid=reserve_principal, reserve_interest=reserve_interest,
        cb_issuance=cb_issuance,
        treasury_cash=w.M_gov, legacy_debt=w.legacy_debt, interest_arrears=w.interest_arrears,
        borrowing_headroom=credit_available(w, annual_gdp, w.M_cap),
        reserve_loans=w.reserve_loans, annual_gdp=annual_gdp, cb_money=w.cb_money,
        tax_scale=w.tax_scale.copy(),
    )
