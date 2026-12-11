"""Save / load a running world (gzip JSON; numpy arrays stored as lists)."""
from __future__ import annotations

import copy
import gzip
import json
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import fiscal
from .config import Config
from .world import World

FORMAT = 1

# Plain attributes of World that make up its state.
STATE_ATTRS = [
    "tick", "seed", "N", "emp", "agents", "robots", "T", "pg", "preg", "sur", "cap", "util", "mix",
    "sigma", "M_pop", "M_cap", "M_gov", "transport_loss", "inc_s", "gov_rev_s", "transfers_s",
    "avg_wage", "sell_last", "fill_last", "compute_fill", "agent_marg", "agent_room", "agent_best_v",
    "rob_marg", "wellbeing", "wb_slow", "rd_units_last", "rd0", "mrel0", "mix0", "roi0", "roi_s",
    "wage0", "avg_wage0", "money0", "cpi0", "pub_pp0", "action_log", "events", "fin_last", "provisional", "prov_pp", "pub_share0",
    "rd_split", "bill_s", "bill0", "rd_budget0", "dep_prev", "inc_pp_s", "spread",
    "age", "lfp", "part", "demo", "pop_peak",
    "fiscal_active", "bonds", "legacy_debt", "interest_arrears", "reserve_loans", "cb_money",
    "auto_share_prev", "prod_last", "rd_share0", "rd_res_share", "rd_units0",
    "buildings", "build_progress", "derelicts", "wear", "repair_progress", "derelict_decay", "maint_fill",
    "need_s", "trend_s", "normal_use", "rob_next", "rob_target", "alloc_s", "rob_on", "D_want", "rob_unhoused", "fric_share", "premium0",
    "stock_comm", "stock_hh", "use_s", "cons_s", "hh_drawn", "hh_short", "house_share",
]

# State older saves hold that is no longer used: the 4-week staffing average and the best robot's pay (spec gig-labor-market).
DROPPED = {"work_s", "rob_best"}

# Per-building-type state, (R, B) (spec buildings); warehouses were added after it (spec stockpiling).
BUILDING_STATE = ["cap", "buildings", "build_progress", "derelicts", "wear", "repair_progress", "derelict_decay", "maint_fill"]


def _enc(v):
    """State value -> JSON-able. Looks inside dicts and lists (technology levels and the
    demography rates are dicts of arrays)."""
    if isinstance(v, np.ndarray):
        return {"__nd__": v.tolist(), "dtype": str(v.dtype)}
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    if isinstance(v, dict):
        return {k: _enc(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_enc(x) for x in v]
    return copy.deepcopy(v)


def _dec(v):
    if isinstance(v, dict) and "__nd__" in v:
        return np.array(v["__nd__"], dtype=v["dtype"])
    if isinstance(v, dict):
        return {k: _dec(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_dec(x) for x in v]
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
    w.provisional = False
    w.pub_share0 = None
    w.cpi0 = None
    w.pub_pp0 = None
    w.dep_prev = None                      # saves from before agents stayed put: agents placed afresh once
    w.auto_share_prev = np.zeros((cfg.R, cfg.NW))  # saves made before spec automation-throughput
    w.prod_last = np.ones((cfg.R, cfg.L))
    w.rd_units0 = None                     # saves made before spec researchers: research units count from loading
    # saves made before spec owner-investment: demand, 2026 use and robot targets start from the next week
    w.need_s = w.trend_s = w.normal_use = w.rob_next = w.rob_target = w.alloc_s = None
    w.inv_plan = None
    for k, v in d["state"].items():
        if k in DROPPED:
            continue
        setattr(w, k, _dec(v))
    # Create missing goods arrays at the saved width before adding any new goods.
    if not hasattr(w, "fin_last"):
        w.fin_last = np.ones_like(w.preg)
    if not hasattr(w, "prov_pp"):
        w.prov_pp = np.zeros_like(w.preg)
    _upgrade_worker_pops(w, cfg)
    _upgrade_regional_tech(w, cfg)
    _upgrade_people(w, cfg)
    _upgrade_researchers(w, cfg)
    _upgrade_households(w, cfg)
    _upgrade_warehouses(w, cfg)
    _upgrade_buildings(w, cfg)
    w.rng = np.random.default_rng(w.seed)
    w._fired = {tuple(k) for k in d["fired"]}
    w.history = defaultdict(list, {RENAMED.get(k, k): [np.array(row) for row in v] for k, v in d["history"].items()})
    # Early regional-tech saves appended a vector for the world value of agent output.
    for tick, row in enumerate(w.history.get("agent_output_per_week", [])):
        if len(row) > cfg.R + 1:
            regional = row[:cfg.R]
            deployed = w.history["agents_deployed"][tick][:cfg.R]
            world = np.average(regional, weights=deployed) if deployed.sum() > 0 else regional.mean()
            w.history["agent_output_per_week"][tick] = np.append(regional, world)
    _upgrade_real_terms(w, cfg)
    _upgrade_stockpiling(w, cfg)
    _upgrade_gig_labor(w, cfg)
    if not hasattr(w, "fiscal_active") or not w.fiscal_active:
        fiscal.initialize(w)
    elif not hasattr(w, "cb_money"):
        w.cb_money = np.zeros(cfg.R)
    w.data_hash_saved = d.get("data_hash")
    w._auto_params()
    return w


# Indicators renamed by spec worker-pops: old name -> new name.
RENAMED = {
    "knowledge_workers": "workers.knowledge_workers", "manual_workers": "workers.manual_workers",
    "wage_knowledge": "wage.knowledge_work", "wage_manual": "wage.manual_work",
    "knowledge_wage_index": "wage_index.knowledge_work", "manual_wage_index": "wage_index.manual_work",
    "labor_fill.knowledge": "labor_fill.knowledge_work", "labor_fill.manual": "labor_fill.manual_work",
    "agent_work_share": "machine_share.knowledge_work", "robot_work_share": "machine_share.manual_work",
    "agent_capability": "capability.agents", "robot_capability": "capability.robots",
    "research_bill.knowledge": "research_bill.mental", "research_bill.manual": "research_bill.physical",
}


def _upgrade_worker_pops(w: World, cfg: Config) -> None:
    """Saves made before spec worker-pops keep knowledge and manual work in separate attributes,
    and place agents per owner and work region only (all on knowledge work)."""
    if hasattr(w, "sigma_k"):
        w.sigma = np.stack([w.sigma_k, w.sigma_m], 1)
        del w.sigma_k, w.sigma_m
    if hasattr(w, "wage0_k"):
        w.wage0 = np.stack([w.wage0_k, w.wage0_m], 1)
        del w.wage0_k, w.wage0_m
    if w.dep_prev is not None and np.ndim(w.dep_prev) == 2:
        w.dep_prev = np.asarray(w.dep_prev)[:, :, None]
    if hasattr(w, "auto_share_prev") and np.shape(w.auto_share_prev) != (cfg.R, cfg.NW):
        w.auto_share_prev = np.zeros((cfg.R, cfg.NW))


def _upgrade_researchers(w: World, cfg: Config) -> None:
    """Saves made before spec researchers have no researchers, no research work, and one world 2026
    research share of investment. Researchers are taken out of the pop that sells the support work
    (knowledge workers) by the 2026 shares: people, jobs, savings and income; the research work good
    starts at that pop's prices. The 2026 research share and its split come from a fresh calibration."""
    if np.shape(w.N)[1] == cfg.NP and hasattr(w, "rd_share0"):
        return
    fresh = World(cfg, warmup=False)
    if np.shape(w.N)[1] < cfg.NP:
        assert np.shape(w.N)[1] == cfg.NP - 1 and cfg.worker_pops[-1] == "researchers", "only researchers can be added"
        ks = int(cfg.WI[cfg.rd_support])                   # pop index of the support work's pop
        j_new, j_sup = cfg.NW - 1, cfg.rd_support
        sh = cfg.worker_share
        f = sh[:, j_new] / np.maximum(sh[:, j_new] + sh[:, j_sup], 1e-300)          # (R,)

        def carve(a):                                      # extensive: people, money
            a = np.asarray(a, float)
            fr = f.reshape((-1,) + (1,) * (a.ndim - 2))
            new = a[:, ks] * fr
            a = a.copy()
            a[:, ks] = a[:, ks] * (1 - fr)
            return np.concatenate([a, new[:, None]], 1)

        def copy_col(a, col):                              # intensive: shares, per person, per unit
            a = np.asarray(a, float)
            return np.concatenate([a, a[:, col][:, None]], 1)

        for k in ("N", "emp", "M_pop", "inc_s", "age"):
            setattr(w, k, carve(getattr(w, k)))
        for k in ("wellbeing", "part"):
            setattr(w, k, copy_col(getattr(w, k), ks))
        if hasattr(w, "inc_pp_s"):
            w.inc_pp_s = copy_col(w.inc_pp_s, ks)
        w.sigma = np.concatenate([w.sigma, np.ones((cfg.R, 1))], 1)   # no production line uses research
        w.wage0 = copy_col(w.wage0, j_sup) if w.wage0 is not None else None
        w.auto_share_prev = np.zeros((cfg.R, cfg.NW))
        if w.dep_prev is not None:
            w.dep_prev = np.concatenate([w.dep_prev, np.zeros(w.dep_prev.shape[:2] + (1,))], 2)
        g_sup = cfg.WG[j_sup]
        if np.shape(w.preg)[1] == cfg.G - 1:
            w.pg = np.append(w.pg, 1.0)
            w.preg = copy_col(w.preg, g_sup)
            w.sur = copy_col(w.sur, g_sup)
            for k in ("sell_last", "fill_last", "fin_last"):
                setattr(w, k, copy_col(getattr(w, k), g_sup))
            for k in ("prov_pp", "pub_pp0"):
                if getattr(w, k, None) is not None:
                    setattr(w, k, np.concatenate([getattr(w, k), np.zeros((cfg.R, 1))], 1))
    w.rd_share0 = fresh.rd_share0
    w.rd_res_share = fresh.rd_res_share
    if w.rd_budget0 is not None:                           # owners' 2026 research budget, at the regions' own 2026 shares
        w.rd_budget0 = w.rd_budget0 / cfg.params["investment"]["rd_share"] * w.rd_share0


def _upgrade_regional_tech(w: World, cfg: Config) -> None:
    """Saves made before spec research have one world technology level: copy it to every region.
    Research then follows the bills from the week the save is loaded."""
    if not hasattr(w, "rd_split"):
        w.rd_split = np.broadcast_to(w._rd_base(), (cfg.R, len(cfg.tech["tracks"]))).copy()
        w.bill_s = w.bill0 = w.rd_budget0 = None
    if all(np.ndim(v) == 0 for v in w.T.values()):
        w.T = {k: np.full(cfg.R, float(v)) for k, v in w.T.items()}
        w.rd_units_last = np.zeros((cfg.R, len(cfg.tech["tracks"])))
        w.rd0 = None
        w.agent_room = 0.0
        w.agent_best_v = np.zeros(cfg.R)


def _upgrade_people(w: World, cfg: Config) -> None:
    """Saves made before spec population have no age groups: split people by the 2026 age shares;
    births and deaths start from the week the save is loaded."""
    if hasattr(w, "age"):
        return
    w.age = w.N[:, :, None] * cfg.age_shares[:, None, :]
    w.lfp = cfg.participation / cfg.age_shares[:, 1]
    w.part = np.broadcast_to(cfg.participation[:, None], w.N.shape).copy()
    w.demo = None
    w.pop_peak = w.N.sum(1).copy()


def _upgrade_households(w: World, cfg: Config) -> None:
    """Saves made before spec going-without have no households with and without a job: take the income
    spread from a freshly calibrated 2026, and split each pop's smoothed income by benefits."""
    if hasattr(w, "spread") and hasattr(w, "inc_pp_s"):
        return
    from .config import CAP, K
    w.spread = World(cfg, warmup=False).spread
    ben = w.levers.resolved()["unemployment_benefit"][:, None] * w.avg_wage[:, None] * w.part   # per person
    jobless = np.maximum(w.N - w.emp, 0)
    w.inc_pp_s = np.zeros((cfg.R, cfg.NP, 2))
    for k in cfg.WI:
        w.inc_pp_s[:, k, 1] = ben[:, k]
        rest = np.maximum(w.inc_s[:, k] - ben[:, k] * jobless[:, k] * K, 0)
        w.inc_pp_s[:, k, 0] = rest / np.maximum(w.emp[:, k] * K, 1e-300)
    w.inc_pp_s[:, CAP, 0] = w.inc_s[:, CAP] / np.maximum(w.N[:, CAP] * K, 1e-300)


def _upgrade_buildings(w: World, cfg: Config) -> None:
    """Saves made before spec buildings store continuous cap only: convert cap / unit_capacity
    into discrete buildings and build_progress."""
    if hasattr(w, "buildings"):
        if not hasattr(w, "maint_fill"):
            w.maint_fill = np.ones((cfg.R, cfg.B), float)
        return
    raw = np.maximum(w.cap, 0.0) / cfg.unit_capacity[None, :]
    w.buildings = np.floor(raw).astype(np.int64)
    w.build_progress = raw - w.buildings
    w.derelicts = np.zeros((cfg.R, cfg.B), dtype=np.int64)
    w.wear = np.zeros((cfg.R, cfg.B), dtype=float)
    w.repair_progress = np.zeros((cfg.R, cfg.B), dtype=float)
    w.derelict_decay = np.zeros((cfg.R, cfg.B), dtype=float)
    w.maint_fill = np.ones((cfg.R, cfg.B), dtype=float)
    w.cap = w.buildings * cfg.unit_capacity[None, :]


def _upgrade_warehouses(w: World, cfg: Config) -> None:
    """Saves made before spec stockpiling have no warehouse building type: add it with no warehouses.
    Its normal return is the robots' (the 2026 average building return); built-in storage on the
    other buildings is there at once."""
    wb = cfg.warehouse_b
    if wb is None or np.shape(w.cap)[1] == cfg.B:
        return
    assert np.shape(w.cap)[1] == cfg.B - 1, "only the warehouse type can be added"
    for k in BUILDING_STATE:
        if hasattr(w, k):
            a = np.asarray(getattr(w, k))
            fill = 1.0 if k == "maint_fill" else 0
            setattr(w, k, np.insert(a, wb, np.array(fill, dtype=a.dtype), axis=1))
    if w.roi0 is not None:                  # (R, B + 1): buildings, then robots
        w.roi0 = np.insert(w.roi0, wb, w.roi0[:, -1], axis=1)
    if w.roi_s is not None:
        w.roi_s = np.insert(w.roi_s, wb, np.nan, axis=1)


def _upgrade_stockpiling(w: World, cfg: Config) -> None:
    """Saves made before spec stockpiling hold no stocks: owners start with only their idle robot bodies,
    pantries are empty, and normal use and consumption start from the first week played."""
    if hasattr(w, "stock_comm"):
        return
    w.stock_comm = np.zeros((cfg.R, cfg.G))
    w.stock_hh = np.zeros((cfg.R, cfg.NP, cfg.G))
    w.use_s = None
    w.cons_s = None
    w.hh_drawn = np.zeros((cfg.R, cfg.NP, cfg.G))
    w.hh_short = np.zeros((cfg.R, cfg.NP, cfg.G))
    w.house_share = None
    if cfg.rb_good is not None:
        idle = w.history.get("robots_idle")
        idle = np.asarray(idle[-1], float)[: cfg.R] if idle else np.zeros(cfg.R)
        w._auto_params()
        w.stock_comm[:, cfg.rb_good] = np.maximum(np.nan_to_num(idle), 0) * w.body_cost * 1e-3


def _upgrade_gig_labor(w: World, cfg: Config) -> None:
    """Saves made before spec gig-labor-market: robots in service start from the robots at work in the
    save, nobody is unhoused yet, and the whole robot fleet takes commercial storage."""
    if not hasattr(w, "rob_unhoused"):
        w.rob_unhoused = np.zeros(cfg.R)
    if not hasattr(w, "premium0"):          # 2026 pay premiums: 2026 wages after today's income tax
        pol = w.levers.resolved()
        t_w = np.stack([pol[f"income_tax.{p}"] for p in cfg.worker_pops], 1)
        w.premium0 = w.wage0 * cfg.prod_w * (1 - t_w)
    if not hasattr(w, "fric_share"):        # people between jobs: the 2026 unemployment rate
        w.fric_share = np.broadcast_to(cfg.unemployed_share[:, None], (cfg.R, cfg.NW)).copy()
    if not hasattr(w, "D_want"):            # placed against this week's planned work until there is a last week
        w.D_want = None
    if hasattr(w, "rob_on"):
        return
    dep = w.history.get("robots_deployed")
    w.rob_on = np.minimum(np.nan_to_num(np.asarray(dep[-1], float)[: cfg.R]), w.robots) if dep else None
    if cfg.rb_good is not None:
        w._auto_params()
        w.stock_comm[:, cfg.rb_good] = w.robots * w.body_cost * 1e-3


def _upgrade_real_terms(w: World, cfg: Config) -> None:
    """Saves made before specs indexation and government have no 2026 CPI or real public provision per person:
    take 2026 CPI from the first week of history, and public provision per person from prov_pp."""
    if w.cpi0 is None:
        cpis = w.history.get("cpi")
        if cpis:
            w.cpi0 = np.array(cpis[0][:cfg.R], float)
        else:
            w.cpi0 = w._cpi(w._buyer_prices())
    if w.pub_pp0 is None:
        ps = w.levers.resolved()["public_spending"]
        if w.prov_pp.sum() > 0 and (ps > 0).all():
            w.pub_pp0 = w.prov_pp / ps[:, None]
        else:
            fallback = World(cfg, warmup=False).prov_pp
            w.pub_pp0 = np.where((ps > 0)[:, None] & (w.prov_pp.sum(1, keepdims=True) > 0),
                                 w.prov_pp / np.where(ps > 0, ps, 1.0)[:, None], fallback)


def save(w: World, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with gzip.open(temp_path, "wt") as f:
            json.dump(to_dict(w), f)
        temp_path.replace(path)
    finally:
        temp_path.unlink(missing_ok=True)
    return path


def load(path: str | Path, cfg: Config | None = None) -> World:
    with gzip.open(path, "rt") as f:
        return from_dict(json.load(f), cfg)
