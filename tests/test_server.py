"""Step definitions for tests/features/server.feature (pytest-bdd, spec version-and-restart)."""
import os
import sys
from datetime import date

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenarios, then, when

from server import app
from sim.version import version_info

scenarios("features/server.feature")


class _Game:
    def __init__(self):
        self.running = True
        self.published = []

    def _publish(self, msg):
        self.published.append(msg)


@pytest.fixture
def ctx():
    return {}


@pytest.fixture(scope="module")
def current_version():
    return version_info()


@pytest.fixture(scope="module")
def client():
    # Intentionally do not enter lifespan context so the background Game clock is not started.
    c = TestClient(app.app)
    yield c
    c.close()


@given("the game server API")
def game_server_api():
    pass


@given("a running game server invoked outside uvicorn")
def server_outside_uvicorn(monkeypatch, ctx):
    game = _Game()
    monkeypatch.setattr(app, "game", game)
    monkeypatch.setattr(sys, "argv", ["pytest"])
    ctx["game"] = game


@given("a running game server launched via uvicorn CLI")
def server_via_uvicorn_cli(monkeypatch, ctx):
    game, calls = _Game(), []
    monkeypatch.setattr(app, "game", game)
    monkeypatch.setattr(app, "_schedule_restart", calls.append)
    monkeypatch.setattr(sys, "argv", ["/x/.venv/bin/uvicorn", "server.app:app", "--port", "8080"])
    ctx["game"] = game
    ctx["calls"] = calls


@given("a running game server launched via python module uvicorn")
def server_via_uvicorn_module(monkeypatch, ctx):
    game, calls = _Game(), []
    monkeypatch.setattr(app, "game", game)
    monkeypatch.setattr(app, "_schedule_restart", calls.append)
    monkeypatch.setattr(sys, "argv", [os.path.join("/x", "uvicorn", "__main__.py"), "server.app:app"])
    ctx["game"] = game
    ctx["calls"] = calls


@when("version metadata is queried")
def query_version_metadata(current_version, ctx):
    ctx["version"] = current_version


@when(parsers.parse('GET "{path}" is requested'))
def get_route(client, ctx, path):
    ctx["response"] = client.get(path)


@when(parsers.parse('POST "{path}" is requested'))
def post_route(client, ctx, path):
    ctx["response"] = client.post(path)


@then("it includes a non-empty commit hash and a matching label with modified suffix when dirty")
def check_version_commit_and_label(ctx):
    v = ctx["version"]
    assert v["commit"], "tests run in a git checkout, so the commit is known"
    assert v["label"].startswith(v["commit"])
    assert v["label"].endswith("+modified") == v["modified"]


@then("the commit date is a valid YYYY-MM-DD date")
def check_version_date(ctx):
    d = ctx["version"]["date"]
    assert len(d) == 10
    date.fromisoformat(d)


@then("the response reports the current git commit and a startup timestamp")
def check_version_endpoint(current_version, ctx):
    v = ctx["response"].json()
    assert v["commit"] == current_version["commit"]
    assert v["started_at"]


@then(parsers.parse("the server responds with status {status:d}"))
def check_status_code(ctx, status):
    assert ctx["response"].status_code == status


@then("the restart response succeeds, the game stops, and a restarting event is published")
def check_restart_response(ctx):
    body = ctx["response"].json()
    assert body["ok"]
    assert not ctx["game"].running
    assert ctx["game"].published[-1]["type"] == "restarting"


@then("the scheduled restart command reruns uvicorn with the same arguments")
def check_restart_command(ctx):
    assert ctx["calls"] == [[sys.executable, "-m", "uvicorn", "server.app:app", "--port", "8080"]]


@then("the scheduled restart command reruns uvicorn with the same module arguments")
def check_module_restart_command(ctx):
    assert ctx["calls"] == [[sys.executable, "-m", "uvicorn", "server.app:app"]]
