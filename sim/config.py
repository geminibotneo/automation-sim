"""Loads the YAML data files into numpy-friendly structures."""
from __future__ import annotations

import datetime as dt
import hashlib
from pathlib import Path

import numpy as np
import yaml

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Human pop types (column order in the pop arrays).
CAP, KW, MW = 0, 1, 2
NP = 3  # number of human pop types
POP_TYPES = ["capitalists", "knowledge_workers", "manual_workers"]

# Millions (people / robots / agents) x credits per unit -> billions of credits.
K = 1e-3


def _load(path: Path):
    with open(path) as f:
        return yaml.safe_load(f)


class Config:
    """Static model definition: regions, goods, recipes, parameters."""

    FILES = ["regions", "goods", "buildings", "pops", "needs", "tech", "levers", "params", "events"]

    def __init__(self, data_dir: Path | str = DATA_DIR):
        data_dir = Path(data_dir)
        raw = {name: _load(data_dir / f"{name}.yaml") for name in self.FILES}
        self.raw = raw
        h = hashlib.sha256()
        for name in self.FILES:
            h.update((data_dir / f"{name}.yaml").read_bytes())
        self.data_hash = h.hexdigest()[:16]

        # Regions
        self.regions = [r["id"] for r in raw["regions"]["regions"]]
        self.region_names = [r["name"] for r in raw["regions"]["regions"]]
        self.R = len(self.regions)
        self.ri = {r: i for i, r in enumerate(self.regions)}
        self.population = np.array([r["population"] for r in raw["regions"]["regions"]], float)
        rr = raw["regions"]["regions"]
        self.age_shares = np.array([r["age_shares"] for r in rr], float)        # 0-19 / 20-64 / 65+ (spec population)
        self.birth_rate = np.array([r["birth_rate"] for r in rr], float) / 1000  # per person a year
        self.death_rate = np.array([r["death_rate"] for r in rr], float) / 1000
        self.life_expectancy = np.array([r["life_expectancy"] for r in rr], float)
        self.dist = np.array(raw["regions"]["distance"], float)
        assert self.dist.shape == (self.R, self.R)

        # Goods
        goods = raw["goods"]["goods"]
        self.goods = [g["id"] for g in goods]
        self.G = len(self.goods)
        self.gi = {g: i for i, g in enumerate(self.goods)}
        self.is_global = np.array([g["scope"] == "global" for g in goods])
        self.good_kind = [g["kind"] for g in goods]
        self.prod_share = np.zeros((self.G, self.R))
        for i, g in enumerate(goods):
            if g["scope"] == "global":
                s = np.array(g["initial_production_share"], float)
                self.prod_share[i] = s / s.sum()
        self.KWG = self.gi["knowledge_work"]
        self.MWG = self.gi["manual_work"]
        self.is_labor = np.zeros(self.G, bool)
        self.is_labor[[self.KWG, self.MWG]] = True

        # Buildings and production lines (building, output good)
        b = raw["buildings"]["buildings"]
        self.buildings = list(b.keys())
        self.B = len(self.buildings)
        self.build_cost = np.array([b[x]["build_cost"] for x in self.buildings], float)
        self.depreciation = np.array([b[x]["depreciation"] for x in self.buildings], float)
        self.lines: list[tuple[str, str]] = []
        rows = []
        tmax_rows = []
        for bname in self.buildings:
            tmax_cfg = b[bname].get("throughput_max", 1.0)
            for out, recipe in b[bname]["outputs"].items():
                self.lines.append((bname, out))
                row = np.zeros(self.G)
                for g, v in recipe.items():
                    row[self.gi[g]] = v
                rows.append(row)
                tmax = float(tmax_cfg.get(out, 1.0)) if isinstance(tmax_cfg, dict) else float(tmax_cfg)
                tmax_rows.append(tmax)
        self.L = len(self.lines)
        self.A0 = np.array(rows)  # (L, G) inputs per unit output
        self.line_throughput_max = np.array(tmax_rows, float)
        self.line_building = np.array([self.buildings.index(bn) for bn, _ in self.lines])
        self.line_output = np.array([self.gi[g] for _, g in self.lines])
        self.multi_output = np.array([len(b[bn]["outputs"]) > 1 for bn, _ in self.lines])
        # Which lines produce each good
        self.producers = {g: [l for l in range(self.L) if self.line_output[l] == g] for g in range(self.G)}

        # Pops
        p = raw["pops"]["pops"]
        arr = lambda k: np.array(p[k], float)
        self.capitalist_share = arr("capitalist_share")
        self.knowledge_share = arr("knowledge_share")
        self.unemployed_share = arr("unemployed_share")
        self.undernourished = arr("undernourished")   # 2026 share going without basic needs (spec going-without)
        self.participation = arr("participation")
        self.prod_k = arr("prod_knowledge")
        self.prod_m = arr("prod_manual")
        self.agents0 = arr("agents")
        self.robots0 = arr("robots")
        self.living_standard = self.prod_m / 850.0

        # Needs
        n = raw["needs"]
        self.need_basic = np.zeros(self.G)
        self.need_everyday = np.zeros(self.G)
        self.luxury = np.zeros(self.G)
        for g, v in n["tiers"]["basic"].items():
            self.need_basic[self.gi[g]] = v
        for g, v in n["tiers"]["everyday"].items():
            self.need_everyday[self.gi[g]] = v
        for g, v in n["luxury"].items():
            self.luxury[self.gi[g]] = v
        self.luxury /= self.luxury.sum()
        self.class_mult = np.array([n["class_multiplier"][t] for t in POP_TYPES], float)
        self.wb_weights = n["wellbeing_weights"]

        # Tech, levers, params, events
        self.tech = raw["tech"]
        self.lever_defs = raw["levers"]["levers"]
        self.params = raw["params"]
        self.events = raw["events"]["events"]
        self.start_date = dt.date.fromisoformat(str(self.params["start_date"]))
        self.end_date = dt.date.fromisoformat(str(self.params["end_date"]))
        self.warmup = int(self.params["warmup_weeks"])
        self.end_tick = (self.end_date - self.start_date).days // 7

    def date_of(self, tick: int) -> dt.date:
        return self.start_date + dt.timedelta(weeks=tick)

    def rules_text(self) -> str:
        """Human/agent readable description of the model, generated from the data."""
        lines = ["# Model rules (generated from data files)", ""]
        lines.append("Regions: " + ", ".join(self.region_names))
        lines.append("")
        lines.append("## Production recipes (inputs per 1 unit of output; labor is rescaled per region)")
        for (bn, out), row in zip(self.lines, self.A0):
            ins = ", ".join(f"{self.goods[g]} {row[g]:.2f}" for g in np.nonzero(row)[0])
            lines.append(f"- {bn} -> {out}: {ins}")
        lines.append("")
        lines.append("## Needs per person per week (reference living standard)")
        lines.append("basic: " + ", ".join(f"{self.goods[g]} {v:g}" for g, v in enumerate(self.need_basic) if v))
        lines.append("everyday: " + ", ".join(f"{self.goods[g]} {v:g}" for g, v in enumerate(self.need_everyday) if v))
        lines.append("")
        lines.append("## Technology: dT = rate * (RD/RD0)^alpha * T^beta * (1 - T/t_max)")
        for k, t in self.tech["tracks"].items():
            lines.append(f"- {k}: " + ", ".join(f"{a}={b}" for a, b in t.items()))
        lines.append("- agents: " + ", ".join(f"{a}={b}" for a, b in self.tech["agents"].items()))
        lines.append("- robots: " + ", ".join(f"{a}={b}" for a, b in self.tech["robots"].items()))
        lines.append("")
        lines.append("## Levers")
        for k, d in self.lever_defs.items():
            lines.append(f"- {k} ({d['unit']}, {d['min']}..{d['max']}): {d['description']}")
        return "\n".join(lines)
