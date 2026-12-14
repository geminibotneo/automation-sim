"""Step definitions for tests/features/population_transitions.feature (pytest-bdd)."""

from __future__ import annotations

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim.accounting import PopulationLedger

scenarios("features/population_transitions.feature")


@pytest.fixture
def ctx() -> dict:
    return {}


@given(parsers.parse("a population group with {count:g} members"))
def population_group(ctx: dict, count: float) -> None:
    ctx["ledger"] = PopulationLedger({"group": count})
    ctx["error"] = None


@given(parsers.parse("a population group with {a:g} {cohort_a} and {b:g} {cohort_b} members"))
def population_group_with_cohorts(
    ctx: dict, a: float, cohort_a: str, b: float, cohort_b: str
) -> None:
    ctx["ledger"] = PopulationLedger({"group": {cohort_a: a, cohort_b: b}})
    ctx["error"] = None


@given(
    parsers.parse("a {group_a} group with {a:g} members and a {group_b} group with {b:g} members")
)
def two_population_groups(ctx: dict, group_a: str, a: float, group_b: str, b: float) -> None:
    ctx["ledger"] = PopulationLedger({group_a: a, group_b: b})
    ctx["error"] = None


@when(parsers.parse("{amount:g} members are added to the group"))
def add_members(ctx: dict, amount: float) -> None:
    ctx["ledger"].add("group", amount)


@when(parsers.parse("{amount:g} members are removed from the group"))
def remove_members(ctx: dict, amount: float) -> None:
    ctx["ledger"].remove("group", amount)


@when(parsers.parse("removing {amount:g} members from the group is attempted"))
def attempt_remove_members(ctx: dict, amount: float) -> None:
    try:
        ctx["ledger"].remove("group", amount)
    except ValueError as exc:
        ctx["error"] = exc


@when(parsers.parse("{amount:g} members transition from {from_cohort} to {to_cohort}"))
def transition_cohort(ctx: dict, amount: float, from_cohort: str, to_cohort: str) -> None:
    ctx["ledger"].transition_cohort("group", from_cohort, to_cohort, amount)


@when(parsers.parse("{amount:g} members transfer from {from_group} to {to_group}"))
def transfer_members(ctx: dict, amount: float, from_group: str, to_group: str) -> None:
    ctx["ledger"].transfer(from_group, to_group, amount)


@when(parsers.parse("transferring {amount:g} members from {from_group} to {to_group} is attempted"))
def attempt_transfer_members(ctx: dict, amount: float, from_group: str, to_group: str) -> None:
    try:
        ctx["ledger"].transfer(from_group, to_group, amount)
    except ValueError as exc:
        ctx["error"] = exc


@then(parsers.parse("the group has {count:g} members"))
def check_group_count(ctx: dict, count: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count("group") == pytest.approx(count)


@then("the removal is rejected")
def check_removal_rejected(ctx: dict) -> None:
    assert isinstance(ctx["error"], ValueError)


@then(parsers.parse("the group still has {count:g} members"))
def check_group_still_has(ctx: dict, count: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count("group") == pytest.approx(count)


@then(parsers.parse("the group has {a:g} {cohort_a} and {b:g} {cohort_b} members"))
def check_group_cohorts(ctx: dict, a: float, cohort_a: str, b: float, cohort_b: str) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count("group", cohort_a) == pytest.approx(a)
    assert ledger.count("group", cohort_b) == pytest.approx(b)


@then(parsers.parse("the group's total population remains {total:g}"))
def check_group_total(ctx: dict, total: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count("group") == pytest.approx(total)


@then(parsers.parse("{group_a} has {a:g} members and {group_b} has {b:g} members"))
def check_two_groups(ctx: dict, group_a: str, a: float, group_b: str, b: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count(group_a) == pytest.approx(a)
    assert ledger.count(group_b) == pytest.approx(b)


@then(parsers.parse("total population across both groups remains {total:g}"))
def check_total_population(ctx: dict, total: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.total() == pytest.approx(total)


@then("the transfer is rejected")
def check_transfer_rejected(ctx: dict) -> None:
    assert isinstance(ctx["error"], ValueError)


@then(parsers.parse("{group_a} still has {a:g} members and {group_b} still has {b:g} members"))
def check_two_groups_unchanged(ctx: dict, group_a: str, a: float, group_b: str, b: float) -> None:
    ledger: PopulationLedger = ctx["ledger"]
    assert ledger.count(group_a) == pytest.approx(a)
    assert ledger.count(group_b) == pytest.approx(b)
