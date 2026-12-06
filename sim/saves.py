"""Save / load a running world (gzip JSON; numpy arrays stored as lists)."""
from __future__ import annotations

import copy
import gzip
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from .config import Config
from .world import World

FORMAT = 1

# Plain attributes of World that make up its state.
STATE_ATTRS = [
    "tick", "seed", "N", "emp", "agents", "robots", "T", "pg", "preg", "sur", "cap", "util", "mix",
    "sigma_k", "sigma_m", "M_pop", "M_cap", "M_gov", "transport_loss", "inc_s", "gov_rev_s", "transfers_s",
    "avg_wage", "sell_last", "fill_last", "compute_fill", "agent_marg", "agent_room", "agent_best_v",
    "rob_marg", "wellbeing", "wb_slow", "rd_units_last", "rd0", "mrel0", "mix0", "roi0", "roi_s",
    "wage0_k", "wage0_m", "avg_wage0", "money0", "action_log", "events", "fin_last", "provisional", "prov_pp", "pub_share0",
]


def _enc(v):
    if isinstance(v, np.ndarray):
        return {"__nd__": v.tolist(), "dtype": str(v.dtype)}
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    return copy.deepcopy(v)


def _dec(v):
    if isinstance(v, dict) and "__nd__" in v:
        return np.array(v["__nd__"], dtype=v["dtype"])
    return copy.deepcopy(v)


def to_dict(w: World) -> dict:
    return {
        "format": FORMAT,
        "data_hash": w.cfg.data_hash,
        "state": {k: _enc(getattr(w, k)) for k in STATE_ATTRS},
        "levers": w.levers.to_dict(),
        "fired": [list(k) for k in w._fired],
        "history": {k: np.array(v).tolist() for k, v in w.history.items()},
    }


def from_dict(d: dict, cfg: Config | None = None) -> World:
    cfg = cfg or Config()
    if d.get("format") != FORMAT:
        raise ValueError(f"unsupported save format {d.get('format')}")
    w = World.__new__(World)
    w.cfg = cfg
    from .levers import Levers
    w.levers = Levers(cfg)
    w.levers.load_dict(d["levers"])
    w.fin_last = np.ones((cfg.R, cfg.G))   # defaults for saves made before spec 0002
    w.provisional = False
    w.prov_pp = np.zeros((cfg.R, cfg.G))   # saves made before spec 0003 keep the old budget rule
    w.pub_share0 = None
    for k, v in d["state"].items():
        setattr(w, k, _dec(v))
    w.rng = np.random.default_rng(w.seed)
    w._fired = {tuple(k) for k in d["fired"]}
    w.history = defaultdict(list, {k: [np.array(row) for row in v] for k, v in d["history"].items()})
    w.data_hash_saved = d.get("data_hash")
    w._auto_params()
    return w


def save(w: World, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt") as f:
        json.dump(to_dict(w), f)
    return path


def load(path: str | Path, cfg: Config | None = None) -> World:
    with gzip.open(path, "rt") as f:
        return from_dict(json.load(f), cfg)
