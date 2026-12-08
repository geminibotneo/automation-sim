"""Researchers: research is its own work, done by its own pop (spec researchers)."""
import numpy as np
import pytest

from sim import Config, World
from sim.run import run
from sim.saves import from_dict, to_dict
from sim.world import retraining

from old_saves import without_researchers


@pytest.fixture(scope="module")
def cfg():
    return Config()


@pytest.fixture(scope="module")
def start(cfg):
    return World(cfg)


@pytest.fixture(scope="module")
def baseline(cfg):
    return run(2038, cfg=cfg)


def test_researchers_match_the_data(cfg):
    w, c = World(cfg, warmup=False), cfg            # 2026 as calibrated, before the settle-in weeks
    j = c.worker_pops.index("researchers")
    non_owners = w.N[:, c.WI].sum(1)
    assert np.allclose(w.N[:, c.WI[j]] / non_owners, c.worker_share[:, j])
    assert c.works[c.rd_work] == "research_work" and c.mental[j]


def test_2026_research_spending_follows_rd_data(cfg, start):
    """2026 research = R&D data × GDP (or at least what the researchers cost); researchers and
    research agents are paid first, the rest buys support work; owners pay what the government doesn't."""
    w, c = start, cfg
    ip = c.params["investment"]
    assert ((w.rd_share0 >= ip["rd_min"]) & (w.rd_share0 <= ip["rd_max"])).all()
    assert ((w.rd_res_share > 0) & (w.rd_res_share <= 1)).all()
    assert len(set(np.round(w.rd_share0, 4))) > 1          # differs by region
    # the first week's research spending: its work part buys research and support work
    lab = w.last["lab"]
    assert (w.last["rd_w"][:, c.rd_work] > 0).all() and (w.last["rd_w"][:, c.rd_support] > 0).all()
    # researchers are about as employed as in 2026's data (normal unemployment), not short of work
    emp = w.emp[:, c.WI[c.rd_work]] / w.N[:, c.WI[c.rd_work]]
    assert (emp > 0.85).all(), emp
    assert (lab["f"][:, c.rd_work] > 0.97).all()


def test_research_first(cfg, start, baseline):
    c = cfg
    jr, jk = c.works.index("research_work"), c.works.index("knowledge_work")
    assert (start.phi_w[:, jr] > start.phi_w[:, jk]).all()          # same agent tech level
    a = baseline.history
    years = lambda m, r: next((t for t, row in enumerate(a[m]) if row[r] >= 0.96), None)
    for r in range(c.R + 1):
        tr, tk = years("capability.research_work", r), years("capability.knowledge_work", r)
        assert tr is not None and (tk is None or tr < tk), (c.regions + ["world"])[r]


def test_research_grows_when_agents_do_it(baseline):
    t2035 = int(9 * 52.18)
    assert np.nanmax(baseline.history["research_units"][t2035][:-1]) > 2


def test_retraining_into_research(cfg):
    c = cfg
    jk, jr = c.works.index("knowledge_work"), c.works.index("research_work")
    jobless = np.zeros((1, c.NW))
    jobless[0, jk] = 100.0
    gap = np.zeros((1, c.NW))
    assert retraining(jobless, gap, c.retrain_in)[0, jk, jr] == 0        # no open research jobs: nobody moves
    gap[0, jr] = 10.0
    rt = retraining(jobless, gap, c.retrain_in)
    assert np.isclose(rt[0, jk, jr], 0.0005 * 10.0)


def test_saves_before_researchers_load(cfg):
    """A save from before spec researchers (no researchers pop, no research work good, one world
    research share) loads: researchers are carved out of knowledge workers, and the game plays on."""
    a = World(cfg)
    for _ in range(10):
        a.step()
    d = without_researchers(to_dict(a), cfg)
    res = cfg.NP - 1
    b = from_dict(d, cfg)
    assert b.N.shape == a.N.shape and b.preg.shape == a.preg.shape
    assert np.allclose(b.N.sum(1), a.N.sum(1))
    assert np.allclose(b.N[:, res] / b.N[:, 1:].sum(1), cfg.worker_share[:, -1], rtol=0.05)
    for _ in range(5):
        b.step()
    assert np.isfinite(b.series("unemployment_rate")).all()
    assert len(b.history["wage.research_work"]) == len(b.history["gdp"])
    assert abs(b.series("money_check")[-1]) < 1e-6 * b.series("gdp").max()


def test_older_save_without_households_or_researchers(cfg):
    a = World(cfg)
    a.step()
    d = without_researchers(to_dict(a), cfg)
    for field in ("age", "lfp", "part", "demo", "pop_peak", "inc_pp_s", "spread",
                  "rd_split", "bill_s", "bill0", "rd_budget0", "fin_last", "prov_pp", "pub_pp0"):
        del d["state"][field]
    taxes = d["levers"]["global"]["income_tax"]
    taxes["knowledge_workers"] = 0.35
    b = from_dict(d, cfg)
    b.step()
    assert np.allclose(b.age.sum(2), b.N)
    assert b.levers.global_values["income_tax"]["knowledge_workers"] == 0.35
    assert b.levers.global_values["income_tax"]["researchers"] == cfg.lever_defs["income_tax"]["default"]["researchers"]
