"""Shared pytest fixtures across test modules."""
import copy

import pytest

from sim import Config, World


@pytest.fixture(scope="session")
def cfg():
    return Config()


@pytest.fixture(scope="session")
def _warm_world(cfg):
    """A freshly warmed-up 2026 World, cloned by `make_world` to avoid repeating the 156-week warmup."""
    return World(cfg)


def _clone_world(w: World) -> World:
    """Deepcopy a World while sharing its read-only Config to avoid copying parsed YAML trees."""
    return copy.deepcopy(w, {id(w.cfg): w.cfg})


@pytest.fixture
def make_world(_warm_world):
    """Return a fresh, isolated 2026 World (clone of the warmed-up template)."""
    def _factory() -> World:
        return _clone_world(_warm_world)
    return _factory


@pytest.fixture(scope="session")
def _baseline_bundle(_warm_world):
    """A full 'do nothing' game (2026-2050) plus a year-5 (2031) snapshot captured along the way."""
    w = _clone_world(_warm_world)
    year_5 = None
    while not w.finished:
        w.step()
        if w.tick == 5 * 52:
            year_5 = _clone_world(w)
    return w, year_5


@pytest.fixture(scope="session")
def baseline(_baseline_bundle):
    """A full 'do nothing' game, 2026-2050."""
    return _baseline_bundle[0]


@pytest.fixture(scope="session")
def baseline_year_5(_baseline_bundle):
    """A snapshot of the baseline game at year 5 (2031), cloned by tests that branch mid-run."""
    return _baseline_bundle[1]
