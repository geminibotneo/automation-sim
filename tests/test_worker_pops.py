"""Worker pops are a list in data, not code (spec worker-pops)."""
import shutil
from pathlib import Path

import numpy as np
import pytest
import yaml

from sim import Config, World
from sim.saves import RENAMED, from_dict, to_dict
from sim.world import _logistic_phi, retraining

from old_saves import without_researchers

DATA = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(scope="module")
def cfg():
    return Config()


def _edit(path: Path, fn):
    d = yaml.safe_load(path.read_text())
    fn(d)
    path.write_text(yaml.safe_dump(d, sort_keys=False))


@pytest.fixture(scope="module")
def three_pops(tmp_path_factory):
    """A test world with a third, mental worker pop that only research employs. No code names it."""
    d = tmp_path_factory.mktemp("data")
    for f in DATA.glob("*.yaml"):
        shutil.copy(f, d / f.name)
    _edit(d / "goods.yaml", lambda g: g["goods"].append({"id": "test_work", "kind": "labor", "scope": "regional"}))

    def pops(p):
        p["workers"]["testers"] = {"work": "test_work", "kind": "mental", "share": [0.01] * 7,
                                   "output_per_worker": [2000, 1500, 700, 200, 450, 150, 700],
                                   "difficulty": 0.6, "retrain_in": 0.0005}
        p["workers"]["knowledge_workers"]["share"] = [s - 0.01 for s in p["workers"]["knowledge_workers"]["share"]]
    _edit(d / "pops.yaml", pops)

    def levers(lv):
        lv["levers"]["income_tax"]["keys"].append("testers")
        lv["levers"]["income_tax"]["default"]["testers"] = 0.22
    _edit(d / "levers.yaml", levers)
    _edit(d / "needs.yaml", lambda n: n["class_multiplier"].update(testers=1.0))

    def params(p):
        p["households"]["savings"]["testers"] = 0.08
        p["investment"]["rd_work"] = "test_work"
    _edit(d / "params.yaml", params)
    c = Config(d)
    w = World(c)
    for _ in range(104):
        w.step()
    return w


def test_a_third_pop_is_data_only(three_pops):
    w = three_pops
    c = w.cfg
    assert c.pop_types == ["capitalists", "knowledge_workers", "manual_workers", "researchers", "testers"]
    j = c.works.index("test_work")
    assert abs(w.series("money_check")[-1]) < 1e-6 * w.series("gdp").max()
    assert np.isfinite(w.series("workers.testers")).all() and w.series("workers.testers")[-1] > 0
    for m in ("employment_rate.testers", "wage.test_work", "wage_index.test_work", "capability.test_work",
              "machine_share.test_work", "labor_fill.test_work", "income_per_person.testers", "wellbeing.testers"):
        assert m in w.history, m
    # research buys the new work, and agents take part of it
    assert w.last["lab"]["D"][:, j].sum() > 0
    assert w.last["lab"]["M"][:, j].sum() > 0
    # an easier work: agents can do more of it than of office work
    assert (w.phi_w[:, j] > w.phi_w[:, c.works.index("knowledge_work")]).all()


def test_people_are_counted_with_three_pops(three_pops):
    w = three_pops
    assert np.allclose(w.age.sum(2), w.N)
    assert (w.emp <= w.N + 1e-9).all() and (w.N >= 0).all()


def test_retraining_with_two_pops_is_todays_rule():
    jobless = np.array([[5.0, 2.0], [0.0, 3.0]])
    gap = np.array([[1.0, 4.0], [2.0, 0.0]])
    rate = np.array([0.003, 0.02])
    rt = retraining(jobless, gap, rate)
    for r in range(2):
        assert np.isclose(rt[r, 1, 0], rate[0] * min(gap[r, 0], jobless[r, 1]))     # manual -> knowledge
        assert np.isclose(rt[r, 0, 1], rate[1] * min(gap[r, 1], jobless[r, 0]))     # knowledge -> manual
        assert rt[r, 0, 0] == rt[r, 1, 1] == 0


def test_retraining_goes_only_where_jobs_are_open():
    jobless = np.array([[10.0, 4.0, 6.0]])
    gap = np.array([[0.0, 3.0, 0.0]])            # only the second pop has jobs it can't fill
    rate = np.array([0.003, 0.02, 0.0005])
    rt = retraining(jobless, gap, rate, boost=np.array([2.0]))
    assert rt[0, :, [0, 2]].sum() == 0           # nobody moves into pops without open jobs
    assert rt[0, :, 1].sum() <= 2.0 * rate[1] * gap[0, 1] + 1e-12
    assert np.isclose(rt[0, 0, 1] / rt[0, 2, 1], 10.0 / 6.0)    # shared by each source's jobless


def test_difficulty_below_one_means_capable_earlier(cfg):
    a = cfg.tech["agents"]
    T = np.array([1.0, 2.0, 4.0])
    assert (_logistic_phi(T, a, 0.6) > _logistic_phi(T, a, 1.0)).all()
    assert np.allclose(_logistic_phi(T, a, 1.0), _logistic_phi(T, a))


def test_saves_before_worker_pops_load(cfg):
    """A save from before spec worker-pops (knowledge and manual work in separate fields, old indicator
    names) loads and plays on, with its history under the new names."""
    a = World(cfg)
    for _ in range(10):
        a.step()
    d = without_researchers(to_dict(a), cfg)
    st = d["state"]
    sig, w0 = np.array(st.pop("sigma")["__nd__"]), np.array(st.pop("wage0")["__nd__"])
    enc = lambda x: {"__nd__": x.tolist(), "dtype": "float64"}
    assert sig.shape[1] == 2
    st.update(sigma_k=enc(sig[:, 0]), sigma_m=enc(sig[:, 1]), wage0_k=enc(w0[:, 0]), wage0_m=enc(w0[:, 1]))
    st["dep_prev"] = enc(np.array(st["dep_prev"]["__nd__"])[:, :, 0])
    st["auto_share_prev"] = enc(np.zeros((cfg.R, 2)))
    old = {v: k for k, v in RENAMED.items()}
    d["history"] = {old.get(k, k): v for k, v in d["history"].items() if not k.startswith("capability.") or k in old}
    b = from_dict(d, cfg)
    assert np.allclose(b.sigma[:, :2], sig) and np.allclose(b.wage0[:, :2], w0) and b.dep_prev.ndim == 3
    assert "wage.knowledge_work" in b.history and "wage_knowledge" not in b.history
    for _ in range(5):
        b.step()
    assert len(b.history["wage.knowledge_work"]) == len(b.history["gdp"])
    assert np.isfinite(b.series("unemployment_rate")).all()
