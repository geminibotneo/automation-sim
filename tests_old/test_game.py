"""Step definitions for tests/features/game.feature (pytest-bdd)."""
import asyncio

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from server.game import Game, GameError
from sim import LeverError

scenarios("features/game.feature")


@pytest.fixture
def ctx():
    return {}


@given("a new game session")
def new_game_session(make_world, ctx):
    ctx["game"] = Game(world=make_world())


@when(parsers.parse("advancing time by {weeks:d} weeks is requested"))
def request_advance_weeks(ctx, weeks):
    ctx["error"] = None
    try:
        asyncio.run(ctx["game"].time_action("advance", weeks))
    except GameError as exc:
        ctx["error"] = exc


@when("advancing time with the default duration is requested")
def request_default_advance(ctx):
    ctx["error"] = None
    asyncio.run(ctx["game"].time_action("advance"))


@when(parsers.parse('regional lever "{lever}" for "{region}" is set to {value:g}'))
def set_regional_lever(ctx, lever, region, value):
    asyncio.run(ctx["game"].set_levers([{"lever": lever, "region": region, "value": value}]))


@when(parsers.parse('mixed valid and invalid lever batches targeting "{lever}" for "{region}" are submitted'))
def submit_invalid_lever_batches(ctx, lever, region):
    game = ctx["game"]
    current = game.world.levers.value(lever, region)
    valid_change = {"lever": lever, "region": region, "value": current + 0.1}
    invalid_items = (
        {"lever": lever, "region": region},
        {"lever": lever, "value": "abc"},
    )
    results = []
    for invalid in invalid_items:
        err = None
        try:
            asyncio.run(game.set_levers([valid_change, invalid]))
        except LeverError as exc:
            err = exc
        results.append((err, game.world.levers.value(lever, region)))
    ctx["batch_results"] = results


@when(parsers.parse('regional lever "{lever}" for "{region}" is cleared'))
def clear_regional_lever(ctx, lever, region):
    asyncio.run(ctx["game"].set_levers([{"lever": lever, "region": region, "value": None}]))


@when(parsers.parse("the game advances {weeks:d} weeks while a dashboard reader polls state concurrently"))
def advance_with_concurrent_reader(ctx, weeks):
    game = ctx["game"]
    ticks = []
    mismatch = None

    async def observe():
        nonlocal mismatch
        advance = asyncio.create_task(game.time_action("advance", weeks))
        while not advance.done():
            world = game.world
            ticks.append(world.tick)
            expected_len = max(1, world.tick)
            if not world.history:
                mismatch = f"empty history at tick {world.tick}"
            else:
                for metric, rows in world.history.items():
                    if len(rows) != expected_len:
                        mismatch = f"{metric} had {len(rows)} rows at tick {world.tick} (expected {expected_len})"
                        break
            await asyncio.sleep(0)
        await advance

    asyncio.run(observe())
    ctx["ticks"] = ticks
    ctx["mismatch"] = mismatch


@then(parsers.parse("the game rejects the request and remains at tick {tick:d}"))
def game_rejects_and_stays_at_tick(ctx, tick):
    assert isinstance(ctx["error"], GameError)
    assert ctx["game"].world.tick == tick


@then(parsers.parse("the game advances to tick {tick:d}"))
def game_advances_to_tick(ctx, tick):
    assert ctx["game"].world.tick == tick


@then(parsers.parse('every invalid batch is rejected and "{lever}" for "{region}" remains {expected:g}'))
def invalid_batches_rejected(ctx, lever, region, expected):
    assert ctx["batch_results"]
    for err, observed in ctx["batch_results"]:
        assert isinstance(err, LeverError)
        assert observed == expected
    assert ctx["game"].world.levers.value(lever, region) == expected


@then(parsers.parse('"{region}" has no regional override for "{lever}" and reverts to the global value'))
def no_regional_override_reverts(ctx, region, lever):
    levers = ctx["game"].world.levers
    assert region not in levers.overrides
    assert levers.value(lever, region) == levers.global_values[lever]


@then("every observed snapshot has matching history lengths across all indicators")
def snapshots_have_matching_lengths(ctx):
    assert ctx["mismatch"] is None, ctx["mismatch"]


@then(parsers.parse("intermediate ticks {start:d} through {end:d} are observed and the advance completes at tick {final:d}"))
def intermediate_ticks_and_final(ctx, start, end, final):
    assert set(range(start, end + 1)).issubset(ctx["ticks"])
    assert ctx["game"].world.tick == final
