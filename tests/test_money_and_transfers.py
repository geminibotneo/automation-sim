"""Step definitions for tests/features/money_and_transfers.feature (pytest-bdd)."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim.accounting import MoneyLedger

scenarios("features/money_and_transfers.feature")


@pytest.fixture
def ctx() -> dict:
    return {}


@given(parsers.parse("a ledger with two accounts holding {a:g} and {b:g} credits"))
def ledger_with_two_accounts(ctx: dict, a: float, b: float) -> None:
    ctx["ledger"] = MoneyLedger({"first": a, "second": b})
    ctx["error"] = None


@when(parsers.parse("{amount:g} credits are transferred from the first account to the second"))
def transfer_credits(ctx: dict, amount: float) -> None:
    ctx["ledger"].transfer("first", "second", amount)


@when(
    parsers.parse(
        "a transfer of {amount:g} credits is attempted from the first account to the second"
    )
)
def attempt_transfer_credits(ctx: dict, amount: float) -> None:
    try:
        ctx["ledger"].transfer("first", "second", amount)
    except ValueError as exc:
        ctx["error"] = exc


@then(parsers.parse("the first account holds {a:g} credits and the second holds {b:g} credits"))
def check_two_accounts(ctx: dict, a: float, b: float) -> None:
    ledger: MoneyLedger = ctx["ledger"]
    assert ledger.balance("first") == pytest.approx(a)
    assert ledger.balance("second") == pytest.approx(b)


@then(parsers.parse("total signed money across all accounts remains {total:g} credits"))
def check_total_money(ctx: dict, total: float) -> None:
    ledger: MoneyLedger = ctx["ledger"]
    assert ledger.total_money() == pytest.approx(total)


@then(parsers.parse("account balances remain {a:g} and {b:g} credits"))
def check_balances_remain(ctx: dict, a: float, b: float) -> None:
    ledger: MoneyLedger = ctx["ledger"]
    assert ledger.balance("first") == pytest.approx(a)
    assert ledger.balance("second") == pytest.approx(b)


@then("the transfer is rejected")
def check_transfer_rejected(ctx: dict) -> None:
    assert isinstance(ctx["error"], ValueError)
