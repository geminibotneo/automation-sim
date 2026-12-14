"""Isolated accounting ledgers enforcing core simulation conservation invariants.

Each ledger enforces its domain's structural laws by construction:
- MoneyLedger: fixed total signed money across accounts; negative balances (debt) allowed.
- GoodsLedger: nonnegative physical stocks; transfers conserve stock and zero-sum net exports.
- PopulationLedger: nonnegative counts; explicit add/remove, cohort transitions, and cross-group transfers.
"""

from __future__ import annotations

import math
from collections.abc import Mapping


def _validate_nonnegative_amount(amount: float, label: str = "amount") -> float:
    value = float(amount)
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{label} must be finite and non-negative, got {amount!r}")
    return value


def _validate_finite_amount(amount: float, label: str = "amount") -> float:
    value = float(amount)
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite, got {amount!r}")
    return value


class MoneyLedger:
    """Tracks signed money balances across named accounts with strict conservation."""

    def __init__(self, accounts: Mapping[str, float] | None = None) -> None:
        self._balances: dict[str, float] = {}
        if accounts is not None:
            for name, bal in accounts.items():
                self._balances[name] = _validate_finite_amount(bal, f"balance for {name!r}")

    def balance(self, account: str) -> float:
        return self._balances[account]

    def total_money(self) -> float:
        return sum(self._balances.values())

    def transfer(self, sender: str, receiver: str, amount: float) -> None:
        amt = _validate_nonnegative_amount(amount, "transfer amount")
        if sender not in self._balances:
            raise KeyError(f"Unknown sender account: {sender!r}")
        if receiver not in self._balances:
            raise KeyError(f"Unknown receiver account: {receiver!r}")
        if amt == 0.0:
            return
        self._balances[sender] -= amt
        self._balances[receiver] += amt


class GoodsLedger:
    """Tracks nonnegative physical goods stocks and net exports across named inventories."""

    def __init__(
        self,
        inventories: Mapping[str, Mapping[str, float]] | None = None,
    ) -> None:
        self._stocks: dict[str, dict[str, float]] = {}
        self._net_exports: dict[str, dict[str, float]] = {}
        if inventories is not None:
            for inv, goods in inventories.items():
                self._stocks[inv] = {
                    good: _validate_nonnegative_amount(qty, f"stock for {inv!r}/{good!r}")
                    for good, qty in goods.items()
                }
                self._net_exports[inv] = {}

    def stock(self, inventory: str, good: str) -> float:
        return self._stocks.get(inventory, {}).get(good, 0.0)

    def total_stock(self, good: str) -> float:
        return sum(goods.get(good, 0.0) for goods in self._stocks.values())

    def add(self, inventory: str, good: str, amount: float) -> None:
        amt = _validate_nonnegative_amount(amount, "add amount")
        inv_stocks = self._stocks.setdefault(inventory, {})
        self._net_exports.setdefault(inventory, {})
        inv_stocks[good] = inv_stocks.get(good, 0.0) + amt

    def remove(self, inventory: str, good: str, amount: float) -> None:
        amt = _validate_nonnegative_amount(amount, "remove amount")
        available = self.stock(inventory, good)
        if amt > available:
            raise ValueError(
                f"Cannot remove {amt} of {good!r} from {inventory!r}: only {available} available"
            )
        if amt == 0.0:
            return
        self._stocks[inventory][good] = available - amt

    def transfer(self, sender: str, receiver: str, good: str, amount: float) -> None:
        amt = _validate_nonnegative_amount(amount, "transfer amount")
        available = self.stock(sender, good)
        if amt > available:
            raise ValueError(
                f"Cannot transfer {amt} of {good!r} from {sender!r}: only {available} available"
            )
        if amt == 0.0:
            return
        self._stocks[sender][good] = available - amt
        recv_stocks = self._stocks.setdefault(receiver, {})
        recv_stocks[good] = recv_stocks.get(good, 0.0) + amt

        sender_nx = self._net_exports.setdefault(sender, {})
        sender_nx[good] = sender_nx.get(good, 0.0) + amt
        recv_nx = self._net_exports.setdefault(receiver, {})
        recv_nx[good] = recv_nx.get(good, 0.0) - amt

    def net_exports(self, inventory: str, good: str) -> float:
        return self._net_exports.get(inventory, {}).get(good, 0.0)


class PopulationLedger:
    """Tracks nonnegative population counts across named groups and optional cohorts."""

    def __init__(
        self,
        groups: Mapping[str, float | Mapping[str, float]] | None = None,
    ) -> None:
        self._groups: dict[str, dict[str | None, float]] = {}
        if groups is not None:
            for name, spec in groups.items():
                if isinstance(spec, Mapping):
                    self._groups[name] = {
                        cohort: _validate_nonnegative_amount(
                            qty, f"population for {name!r}/{cohort!r}"
                        )
                        for cohort, qty in spec.items()
                    }
                else:
                    self._groups[name] = {
                        None: _validate_nonnegative_amount(spec, f"population for {name!r}")
                    }

    def count(self, group: str, cohort: str | None = None) -> float:
        cohorts = self._groups.get(group, {})
        if cohort is None:
            return sum(cohorts.values())
        return cohorts.get(cohort, 0.0)

    def total(self) -> float:
        return sum(sum(cohorts.values()) for cohorts in self._groups.values())

    def add(self, group: str, amount: float, cohort: str | None = None) -> None:
        amt = _validate_nonnegative_amount(amount, "add amount")
        cohorts = self._groups.setdefault(group, {})
        cohorts[cohort] = cohorts.get(cohort, 0.0) + amt

    def remove(self, group: str, amount: float, cohort: str | None = None) -> None:
        amt = _validate_nonnegative_amount(amount, "remove amount")
        available = self._groups.get(group, {}).get(cohort, 0.0)
        if amt > available:
            raise ValueError(
                f"Cannot remove {amt} from {group!r} (cohort={cohort!r}): only {available} available"
            )
        if amt == 0.0:
            return
        self._groups[group][cohort] = available - amt

    def transition_cohort(
        self,
        group: str,
        from_cohort: str,
        to_cohort: str,
        amount: float,
    ) -> None:
        amt = _validate_nonnegative_amount(amount, "transition amount")
        available = self._groups.get(group, {}).get(from_cohort, 0.0)
        if amt > available:
            raise ValueError(
                f"Cannot transition {amt} from {from_cohort!r} to {to_cohort!r} in {group!r}: "
                f"only {available} available"
            )
        if amt == 0.0:
            return
        cohorts = self._groups[group]
        cohorts[from_cohort] = available - amt
        cohorts[to_cohort] = cohorts.get(to_cohort, 0.0) + amt

    def transfer(
        self,
        from_group: str,
        to_group: str,
        amount: float,
        cohort: str | None = None,
    ) -> None:
        amt = _validate_nonnegative_amount(amount, "transfer amount")
        available = self._groups.get(from_group, {}).get(cohort, 0.0)
        if amt > available:
            raise ValueError(
                f"Cannot transfer {amt} from {from_group!r} to {to_group!r} "
                f"(cohort={cohort!r}): only {available} available"
            )
        if amt == 0.0:
            return
        self._groups[from_group][cohort] = available - amt
        dest = self._groups.setdefault(to_group, {})
        dest[cohort] = dest.get(cohort, 0.0) + amt
