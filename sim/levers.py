"""Player levers: global values with optional per-region overrides."""
from __future__ import annotations

import copy
from dataclasses import dataclass

import numpy as np


class LeverError(ValueError):
    pass


@dataclass
class LeverChange:
    lever: str
    value: float | None          # None = remove a regional override
    key: str | None = None
    region: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "LeverChange":
        if "lever" not in d or "value" not in d:
            raise LeverError("each change needs both a lever and a value")
        return cls(lever=d["lever"], value=d["value"], key=d.get("key"), region=d.get("region"))

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None or k == "value"}


class Levers:
    def __init__(self, cfg):
        self.cfg = cfg
        self.defs = cfg.lever_defs
        self.global_values: dict[str, dict | float] = {}
        for name, d in self.defs.items():
            self.global_values[name] = copy.deepcopy(d["default"])
        # overrides[region][lever] -> value or {key: value}
        self.overrides: dict[str, dict] = {}

    # --- validation -----------------------------------------------------
    def validate(self, ch: LeverChange) -> LeverChange:
        d = self.defs.get(ch.lever) if isinstance(ch.lever, str) else None
        if d is None:
            raise LeverError(f"unknown lever '{ch.lever}'. Known: {', '.join(self.defs)}")
        keys = d.get("keys")
        if keys:
            if ch.key is None:
                raise LeverError(f"lever '{ch.lever}' needs a key: one of {keys}")
            if ch.key not in keys:
                raise LeverError(f"lever '{ch.lever}' has no key '{ch.key}'. Keys: {keys}")
        elif ch.key is not None:
            raise LeverError(f"lever '{ch.lever}' takes no key")
        if ch.region is not None and (not isinstance(ch.region, str) or ch.region not in self.cfg.ri):
            raise LeverError(f"unknown region '{ch.region}'. Regions: {', '.join(self.cfg.regions)}")
        if ch.value is None:
            if ch.region is None:
                raise LeverError("value is required for a global lever (null only removes a regional override)")
        else:
            try:
                v = float(ch.value)
            except (TypeError, ValueError, OverflowError) as e:
                raise LeverError(f"{ch.lever} requires a numeric value") from e
            if not np.isfinite(v) or v < d["min"] or v > d["max"]:
                raise LeverError(f"{ch.lever} must be between {d['min']} and {d['max']} (got {ch.value})")
            ch.value = v
        return ch

    def apply(self, ch: LeverChange) -> None:
        ch = self.validate(ch)
        if ch.region is None:
            if ch.key:
                self.global_values[ch.lever][ch.key] = ch.value
            else:
                self.global_values[ch.lever] = ch.value
            return
        reg = self.overrides.setdefault(ch.region, {})
        if ch.value is None:
            if ch.key:
                reg.get(ch.lever, {}).pop(ch.key, None)
                if ch.lever in reg and not reg[ch.lever]:
                    del reg[ch.lever]
            else:
                reg.pop(ch.lever, None)
            if not reg:
                del self.overrides[ch.region]
            return
        if ch.key:
            reg.setdefault(ch.lever, {})[ch.key] = ch.value
        else:
            reg[ch.lever] = ch.value

    # --- resolution -------------------------------------------------------
    def value(self, lever: str, region: str, key: str | None = None) -> float:
        o = self.overrides.get(region, {}).get(lever)
        if key:
            if isinstance(o, dict) and key in o:
                return o[key]
            return self.global_values[lever][key]
        if o is not None:
            return o
        return self.global_values[lever]

    def resolved(self) -> dict[str, np.ndarray]:
        """Arrays per region: name or name.key -> (R,)"""
        out = {}
        for name, d in self.defs.items():
            if d.get("keys"):
                for k in d["keys"]:
                    out[f"{name}.{k}"] = np.array([self.value(name, r, k) for r in self.cfg.regions])
            else:
                out[name] = np.array([self.value(name, r) for r in self.cfg.regions])
        return out

    def to_dict(self) -> dict:
        return {"global": copy.deepcopy(self.global_values), "overrides": copy.deepcopy(self.overrides)}

    def load_dict(self, d: dict) -> None:
        # Older saves can predate a lever or a key such as income_tax.researchers.
        for name, definition in self.defs.items():
            default = definition["default"]
            saved = d["global"].get(name, default)
            self.global_values[name] = {**default, **saved} if isinstance(default, dict) else saved
        self.overrides = copy.deepcopy(d["overrides"])

    def describe(self) -> list[dict]:
        res = []
        for name, d in self.defs.items():
            res.append({
                "lever": name,
                "description": d["description"],
                "unit": d["unit"],
                "min": d["min"],
                "max": d["max"],
                "keys": d.get("keys"),
                "global": copy.deepcopy(self.global_values[name]),
                "overrides": {r: copy.deepcopy(o[name]) for r, o in self.overrides.items() if name in o},
            })
        return res
