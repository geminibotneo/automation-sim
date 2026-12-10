"""The single running game: world + clock + subscribers."""
from __future__ import annotations

import asyncio
import re
from pathlib import Path

from sim import Config, LeverChange, World
from sim import saves

from . import views

SAVE_DIR = Path(__file__).resolve().parent.parent / "saves"
# seconds of real time per simulated week, per speed setting
SPEEDS = {1: 1.0, 2: 0.5, 3: 0.25, 4: 0.1, 5: 0.03}
MAX_ADVANCE = 52 * 30


class GameError(ValueError):
    pass


class Game:
    def __init__(self, seed: int = 1, world: World | None = None):
        if world is not None:
            self.world = world
            self.cfg = world.cfg
        else:
            self.cfg = Config()
            self.world = World(self.cfg, seed=seed)
        self.lock = asyncio.Lock()
        self.running = False
        self.speed = 2
        self.subscribers: set[asyncio.Queue] = set()
        self._task: asyncio.Task | None = None

    # ------------------------------------------------------------ clock
    def start_clock(self):
        if self._task is None:
            self._task = asyncio.create_task(self._clock())

    async def _clock(self):
        while True:
            delay = 0.1
            async with self.lock:
                if self.running and not self.world.finished:
                    self.world.step()
                    self._publish(views.tick_report(self.world))
                    if self.world.finished:
                        self.running = False
                        self._publish(self.time_info("finished"))
                    delay = SPEEDS[self.speed]
            await asyncio.sleep(delay)

    def time_info(self, kind: str = "time") -> dict:
        return {"type": kind, **views.clock_info(self.world), "running": self.running, "speed": self.speed,
                "speeds": {k: f"{v}s per week" for k, v in SPEEDS.items()}}

    async def time_action(self, action: str, value: int | None = None) -> dict:
        async with self.lock:
            if action == "pause":
                self.running = False
            elif action == "resume":
                if self.world.finished:
                    raise GameError("the game has reached its end date")
                self.running = True
            elif action == "speed":
                if value not in SPEEDS:
                    raise GameError(f"speed must be one of {sorted(SPEEDS)}")
                self.speed = int(value)
            elif action == "advance":
                if self.running:
                    raise GameError("pause the clock before advancing")
                n = 1 if value is None else value
                if not 1 <= n <= MAX_ADVANCE:
                    raise GameError(f"advance between 1 and {MAX_ADVANCE} weeks")
                await self._advance(n)
                self._publish(views.tick_report(self.world))
            else:
                raise GameError("action must be pause, resume, speed or advance")
        info = self.time_info()
        self._publish(info)
        return info

    async def _advance(self, n: int):
        for _ in range(n):
            if self.world.finished:
                break
            self.world.step()
            # Serve dashboard reads between complete weeks.
            await asyncio.sleep(0)

    # ------------------------------------------------------------ levers
    async def set_levers(self, changes: list[dict]) -> dict:
        parsed = [LeverChange.from_dict(d) for d in changes]
        async with self.lock:
            # Validate the whole batch before applying any changes.
            for ch in parsed:
                self.world.levers.validate(ch)
            self.world.apply_changes(parsed)
        msg = {"type": "levers", "tick": self.world.tick, "changes": [c.to_dict() for c in parsed]}
        self._publish(msg)
        return {"ok": True, "takes_effect_at_tick": self.world.tick, "levers": self.world.levers.describe()}

    # ------------------------------------------------------------ sessions
    @staticmethod
    def _save_path(name: str) -> Path:
        if not re.fullmatch(r"[A-Za-z0-9_\-]{1,64}", name or ""):
            raise GameError("save names use letters, digits, - and _ (max 64)")
        return SAVE_DIR / f"{name}.json.gz"

    async def save(self, name: str) -> dict:
        path = self._save_path(name)
        async with self.lock:
            await asyncio.to_thread(saves.save, self.world, path)
        return {"ok": True, "name": name, **views.clock_info(self.world)}

    async def load(self, name: str) -> dict:
        path = self._save_path(name)
        if not path.exists():
            raise GameError(f"no save named '{name}'")
        async with self.lock:
            self.world = await asyncio.to_thread(saves.load, path, self.cfg)
            self.running = False
        self._publish(self.time_info("loaded"))
        return {"ok": True, "name": name, **views.clock_info(self.world)}

    def list_saves(self) -> list[dict]:
        SAVE_DIR.mkdir(exist_ok=True)
        return [{"name": p.name[: -len(".json.gz")], "modified": p.stat().st_mtime}
                for p in sorted(SAVE_DIR.glob("*.json.gz"), key=lambda p: -p.stat().st_mtime)]

    async def new_game(self, seed: int = 1) -> dict:
        async with self.lock:
            self.world = await asyncio.to_thread(World, self.cfg, seed)
            self.running = False
        self._publish(self.time_info("new_game"))
        return {"ok": True, **views.clock_info(self.world)}

    # ------------------------------------------------------------ pub/sub
    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=200)
        self.subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue):
        self.subscribers.discard(q)

    def _publish(self, msg: dict):
        for q in list(self.subscribers):
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            q.put_nowait(msg)
