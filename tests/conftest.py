"""Shared pytest fixtures across test modules."""
import pytest

from sim import Config
from sim.run import run


@pytest.fixture(scope="session")
def cfg():
    return Config()


@pytest.fixture(scope="session")
def baseline(cfg):
    """A full 'do nothing' game, 2026-2050."""
    return run(2050, cfg=cfg)
