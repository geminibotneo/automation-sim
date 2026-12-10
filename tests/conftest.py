"""Shared pytest fixtures across test modules."""
import copy

import pytest

from sim import Config, World
from sim.run import run


@pytest.fixture(scope="session")
def cfg():
    return Config()


@pytest.fixture(scope="session")
def _warm_world(cfg):
    """A freshly warmed-up 2026 World, cloned by `make_world` to avoid repeating the 156-week warmup."""
    return World(cfg)


@pytest.fixture
def make_world(_warm_world):
    """Return a fresh, isolated 2026 World (deepcopy of the warmed-up template)."""
    def _factory() -> World:
        return copy.deepcopy(_warm_world)
    return _factory


@pytest.fixture(scope="session")
def baseline(cfg):
    """A full 'do nothing' game, 2026-2050."""
    return run(2050, cfg=cfg)
