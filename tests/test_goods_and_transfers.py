"""Step definitions for tests/features/goods_and_transfers.feature (pytest-bdd)."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim.accounting import GoodsLedger

scenarios("features/goods_and_transfers.feature")


@pytest.fixture
def ctx() -> dict:
    return {}


@given(parsers.parse("two inventories holding {a:g} and {b:g} units of {good}"))
def two_inventories(ctx: dict, a: float, b: float, good: str) -> None:
    ctx["ledger"] = GoodsLedger({"first": {good: a}, "second": {good: b}})
    ctx["good"] = good
    ctx["error"] = None


@given(parsers.parse("an inventory holding {amount:g} units of {good}"))
def single_inventory(ctx: dict, amount: float, good: str) -> None:
    ctx["ledger"] = GoodsLedger({"first": {good: amount}})
    ctx["good"] = good
    ctx["error"] = None


@when(parsers.parse("{amount:g} units of {good} are transferred from the first inventory to the second"))
def transfer_goods(ctx: dict, amount: float, good: str) -> None:
    ctx["ledger"].transfer("first", "second", good, amount)


@when(
    parsers.parse(
        "a transfer of {amount:g} units of {good} is attempted from the first inventory to the second"
    )
)
def attempt_transfer_goods(ctx: dict, amount: float, good: str) -> None:
    try:
        ctx["ledger"].transfer("first", "second", good, amount)
    except ValueError as exc:
        ctx["error"] = exc


@when(parsers.parse("removing {amount:g} units of {good} is attempted"))
def attempt_remove_goods(ctx: dict, amount: float, good: str) -> None:
    try:
        ctx["ledger"].remove("first", good, amount)
    except ValueError as exc:
        ctx["error"] = exc


@then(parsers.parse("the first inventory holds {a:g} units and the second holds {b:g} units"))
def check_two_inventories(ctx: dict, a: float, b: float) -> None:
    ledger: GoodsLedger = ctx["ledger"]
    good: str = ctx["good"]
    assert ledger.stock("first", good) == pytest.approx(a)
    assert ledger.stock("second", good) == pytest.approx(b)


@then(parsers.parse("total {good} across both inventories remains {total:g} units"))
def check_total_stock(ctx: dict, good: str, total: float) -> None:
    ledger: GoodsLedger = ctx["ledger"]
    assert ledger.total_stock(good) == pytest.approx(total)


@then(parsers.parse("net exports across both inventories sum to {expected:g}"))
def check_net_exports_sum(ctx: dict, expected: float) -> None:
    ledger: GoodsLedger = ctx["ledger"]
    good: str = ctx["good"]
    total_nx = ledger.net_exports("first", good) + ledger.net_exports("second", good)
    assert total_nx == pytest.approx(expected)


@then("the transfer is rejected")
def check_transfer_rejected(ctx: dict) -> None:
    assert isinstance(ctx["error"], ValueError)


@then(parsers.parse("inventory holdings remain {a:g} and {b:g} units"))
def check_holdings_remain(ctx: dict, a: float, b: float) -> None:
    ledger: GoodsLedger = ctx["ledger"]
    good: str = ctx["good"]
    assert ledger.stock("first", good) == pytest.approx(a)
    assert ledger.stock("second", good) == pytest.approx(b)


@then("the removal is rejected")
def check_removal_rejected(ctx: dict) -> None:
    assert isinstance(ctx["error"], ValueError)


@then(parsers.parse("the inventory still holds {amount:g} units"))
def check_single_inventory(ctx: dict, amount: float) -> None:
    ledger: GoodsLedger = ctx["ledger"]
    good: str = ctx["good"]
    assert ledger.stock("first", good) == pytest.approx(amount)
