"""The server reports its version and can restart itself (spec version-and-restart)."""
import os
import sys

from fastapi.testclient import TestClient

from server import app
from sim.version import version_info


def test_version_is_the_git_commit():
    v = version_info()
    assert v["commit"], "tests run in a git checkout, so the commit is known"
    assert v["label"].startswith(v["commit"])
    assert v["label"].endswith("+modified") == v["modified"]
    assert len(v["date"]) == 10                       # YYYY-MM-DD


def test_version_route():
    v = TestClient(app.app).get("/api/version").json()
    assert v["commit"] == version_info()["commit"]
    assert v["started_at"]


class _Game:
    def __init__(self):
        self.running = True
        self.published = []

    def _publish(self, msg):
        self.published.append(msg)


def test_restart_refuses_outside_uvicorn(monkeypatch):
    monkeypatch.setattr(app, "game", _Game())
    monkeypatch.setattr(sys, "argv", ["pytest"])
    assert TestClient(app.app).post("/api/restart").status_code == 409


def test_restart_reruns_the_same_command(monkeypatch):
    game, calls = _Game(), []
    monkeypatch.setattr(app, "game", game)
    monkeypatch.setattr(app, "_schedule_restart", calls.append)
    monkeypatch.setattr(sys, "argv", ["/x/.venv/bin/uvicorn", "server.app:app", "--port", "8080"])
    assert TestClient(app.app).post("/api/restart").json()["ok"]
    assert not game.running
    assert game.published[-1]["type"] == "restarting"
    assert calls == [[sys.executable, "-m", "uvicorn", "server.app:app", "--port", "8080"]]

    calls.clear()
    monkeypatch.setattr(sys, "argv", [os.path.join("/x", "uvicorn", "__main__.py"), "server.app:app"])
    assert app._restart_argv() == [sys.executable, "-m", "uvicorn", "server.app:app"]
