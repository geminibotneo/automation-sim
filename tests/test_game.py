import asyncio

import pytest

from server.game import Game, GameError
from sim import LeverError


def test_advance_defaults_to_one_and_rejects_zero():
    game = Game()
    with pytest.raises(GameError):
        asyncio.run(game.time_action("advance", 0))
    assert game.world.tick == 0
    asyncio.run(game.time_action("advance"))
    assert game.world.tick == 1


def test_invalid_lever_batch_preserves_policy():
    game = Game()
    change = {"lever": "basic_income", "region": "europe", "value": 0.1}
    asyncio.run(game.set_levers([change]))
    for invalid in ({"lever": "basic_income", "region": "europe"},
                    {"lever": "basic_income", "value": "abc"}):
        with pytest.raises(LeverError):
            asyncio.run(game.set_levers([{**change, "value": 0.2}, invalid]))
        assert game.world.levers.value("basic_income", "europe") == 0.1
    asyncio.run(game.set_levers([{**change, "value": None}]))
    assert "europe" not in game.world.levers.overrides


def test_dashboard_reads_complete_weeks_during_advance():
    game = Game()

    async def observe():
        advance = asyncio.create_task(game.time_action("advance", 4))
        ticks = []
        while not advance.done():
            world = game.world
            ticks.append(world.tick)
            assert all(len(rows) == max(1, world.tick) for rows in world.history.values())
            await asyncio.sleep(0)
        await advance
        assert set(range(1, 4)).issubset(ticks)

    asyncio.run(observe())
