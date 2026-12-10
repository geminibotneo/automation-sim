"""Step definitions for tests/features/worker_pops.feature (pytest-bdd, spec worker-pops)."""
import shutil
from pathlib import Path

import numpy as np
import pytest
import yaml
from pytest_bdd import given, parsers, scenarios, then, when

from old_saves import enc, without_researchers
from sim import Config, World
from sim.saves import RENAMED, from_dict, to_dict
from sim.world import _logistic_phi, retraining

scenarios("features/worker_pops.feature")

DATA = Path(__file__).resolve().parent.parent / "data"


def _edit(path: Path, fn):
    d = yaml.safe_load(path.read_text())
    fn(d)
    path.write_text(yaml.safe_dump(d, sort_keys=False))


@pytest.fixture(scope="module")
def extra_pop_world(tmp_path_factory):
    """A test world with an extra mental worker pop that only research employs. No code names it."""
    d = tmp_path_factory.mktemp("data")
    for f in DATA.glob("*.yaml"):
        shutil.copy(f, d / f.name)
    _edit(d / "goods.yaml", lambda g: g["goods"].append({"id": "test_work", "kind": "labor", "scope": "regional"}))

    def pops(p):
        p["workers"]["testers"] = {
            "work": "test_work",
            "kind": "mental",
            "share": [0.01] * 7,
            "output_per_worker": [2000, 1500, 700, 200, 450, 150, 700],
            "difficulty": 0.6,
            "retrain_in": 0.0005,
        }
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
    for _ in range(12):
        w.step()
    return w


@pytest.fixture
def ctx():
    return {}


@given('a world configured in YAML with an extra easier "testers" mental worker pop assigned to research')
def world_with_extra_pop(extra_pop_world, ctx):
    ctx["world"] = extra_pop_world


@given("two worker pops with jobless pools and open job gaps across two regions")
def two_pop_retraining_inputs(ctx):
    ctx["jobless"] = np.array([[5.0, 2.0], [0.0, 3.0]])
    ctx["gap"] = np.array([[1.0, 4.0], [2.0, 0.0]])
    ctx["rate"] = np.array([0.003, 0.02])


@given("three worker pops where only the second pop has open jobs")
def three_pop_retraining_inputs(ctx):
    ctx["jobless"] = np.array([[10.0, 4.0, 6.0]])
    ctx["gap"] = np.array([[0.0, 3.0, 0.0]])
    ctx["rate"] = np.array([0.003, 0.02, 0.0005])


@given("the default agent technology parameters")
def default_agent_tech(cfg, ctx):
    ctx["agent_tech"] = cfg.tech["agents"]


@given(parsers.parse("a world simulated for {weeks:d} weeks and downgraded to a pre-worker-pops save"))
def downgraded_pre_worker_pops_save(cfg, make_world, ctx, weeks):
    a = make_world()
    for _ in range(weeks):
        a.step()
    d = without_researchers(to_dict(a), cfg)
    st = d["state"]
    sig, w0 = np.array(st.pop("sigma")["__nd__"]), np.array(st.pop("wage0")["__nd__"])
    assert sig.shape[1] == 2
    st.update(sigma_k=enc(sig[:, 0]), sigma_m=enc(sig[:, 1]), wage0_k=enc(w0[:, 0]), wage0_m=enc(w0[:, 1]))
    st["dep_prev"] = enc(np.array(st["dep_prev"]["__nd__"])[:, :, 0])
    st["auto_share_prev"] = enc(np.zeros((cfg.R, 2)))
    old = {v: k for k, v in RENAMED.items()}
    d["history"] = {old.get(k, k): v for k, v in d["history"].items() if not k.startswith("capability.") or k in old}
    ctx["save"] = d
    ctx["orig_sig"] = sig
    ctx["orig_w0"] = w0


@when(parsers.parse("the extra-pop world runs for {weeks:d} weeks"))
def extra_pop_world_ran(ctx, weeks):
    assert ctx["world"].tick == weeks


@when("weekly retraining is computed")
def compute_retraining(ctx):
    ctx["rt"] = retraining(ctx["jobless"], ctx["gap"], ctx["rate"])


@when(parsers.parse("weekly retraining is computed with a boost of {boost:g}"))
def compute_retraining_boosted(ctx, boost):
    ctx["boost"] = boost
    ctx["rt_unboosted"] = retraining(ctx["jobless"], ctx["gap"], ctx["rate"])
    ctx["rt"] = retraining(ctx["jobless"], ctx["gap"], ctx["rate"], boost=np.array([boost]))


@when("agent capability is evaluated across tech levels")
def eval_agent_capability(ctx):
    ctx["tech_levels"] = np.array([1.0, 2.0, 4.0])


@when(parsers.parse("the pre-worker-pops save is loaded and run for {weeks:d} weeks"))
def load_and_run_pre_worker_pops(cfg, ctx, weeks):
    b = from_dict(ctx["save"], cfg)
    ctx["loaded"] = b
    ctx["loaded_sigma"] = b.sigma.copy()
    ctx["loaded_wage0"] = b.wage0.copy()
    ctx["loaded_dep_prev_ndim"] = b.dep_prev.ndim
    ctx["has_new_wage_key"] = "wage.knowledge_work" in b.history and "wage_knowledge" not in b.history
    for _ in range(weeks):
        b.step()


@then(parsers.parse('the configured pop types include "{pop}"'))
def pop_types_include(ctx, pop):
    c = ctx["world"].cfg
    assert pop in c.pop_types
    assert pop in c.worker_pops


@then(parsers.parse('money is conserved and "{pop}" population stays finite and positive across all ticks'))
def money_and_pop_positive(ctx, pop):
    w = ctx["world"]
    assert np.abs(w.series("money_check")).max() < 1e-6 * w.series("gdp").max()
    pop_series = w.series(f"workers.{pop}")
    assert np.isfinite(pop_series).all() and (pop_series > 0).all()


@then(parsers.parse('all standard per-pop and per-work indicators are recorded for "{pop}" and "{work}"'))
def standard_indicators_recorded(ctx, pop, work):
    w = ctx["world"]
    for m in (
        f"employment_rate.{pop}",
        f"wage.{work}",
        f"wage_index.{work}",
        f"capability.{work}",
        f"machine_share.{work}",
        f"labor_fill.{work}",
        f"income_per_person.{pop}",
        f"wellbeing.{pop}",
    ):
        assert m in w.history, m


@then(parsers.parse(
    'research demands "{work}", agents perform part of it, and agents have higher capability in "{work}" than in "{other}"'
))
def research_demands_and_agents_capable(ctx, work, other):
    w = ctx["world"]
    c = w.cfg
    j = c.works.index(work)
    assert w.last["lab"]["D"][:, j].sum() > 0
    assert w.last["lab"]["M"][:, j].sum() > 0
    assert (w.phi_w[:, j] > w.phi_w[:, c.works.index(other)]).all()


@then("age cohorts sum to each pop's population")
def age_cohorts_sum(ctx):
    w = ctx["world"]
    assert np.allclose(w.age.sum(2), w.N)


@then("employment never exceeds population and all pop counts stay nonnegative")
def employment_and_pop_bounds(ctx):
    w = ctx["world"]
    assert (w.emp <= w.N + 1e-9).all() and (w.N >= 0).all()


@then("flows between the two pops equal each target's rate times the minimum of its gap and the other pop's jobless count")
def two_pop_retraining_rule(ctx):
    rt, gap, jobless, rate = ctx["rt"], ctx["gap"], ctx["jobless"], ctx["rate"]
    for r in range(2):
        assert np.isclose(rt[r, 1, 0], rate[0] * min(gap[r, 0], jobless[r, 1]))
        assert np.isclose(rt[r, 0, 1], rate[1] * min(gap[r, 1], jobless[r, 0]))


@then("no workers retrain into their own pop")
def no_self_retraining(ctx):
    assert (np.diagonal(ctx["rt"], axis1=1, axis2=2) == 0).all()


@then("nobody retrains into pops without open jobs")
def no_retraining_without_open_jobs(ctx):
    assert ctx["rt"][0, :, [0, 2]].sum() == 0


@then(parsers.parse("total inflow into the second pop reflects the {boost:g} boost and stays within its boosted rate times its job gap"))
def inflow_within_boosted_rate(ctx, boost):
    rt, rt0, rate, gap = ctx["rt"], ctx["rt_unboosted"], ctx["rate"], ctx["gap"]
    assert rt[0, :, 1].sum() > rt0[0, :, 1].sum()
    assert np.isclose(rt[0, :, 1].sum(), boost * rate[1] * gap[0, 1])


@then("inflows from the other pops are proportional to their jobless counts")
def inflows_proportional(ctx):
    rt, jobless = ctx["rt"], ctx["jobless"]
    assert np.isclose(rt[0, 0, 1] / rt[0, 2, 1], jobless[0, 0] / jobless[0, 2])


@then(parsers.parse("capability with difficulty {easy:g} exceeds capability with difficulty {base:g} across tech levels"))
def lower_difficulty_capable_earlier(ctx, easy, base):
    a, T = ctx["agent_tech"], ctx["tech_levels"]
    assert (_logistic_phi(T, a, easy) > _logistic_phi(T, a, base)).all()


@then(parsers.parse("difficulty {base:g} matches the default capability curve"))
def unit_difficulty_matches_default(ctx, base):
    a, T = ctx["agent_tech"], ctx["tech_levels"]
    assert np.allclose(_logistic_phi(T, a, base), _logistic_phi(T, a))


@then("legacy labor arrays and renamed indicators are migrated cleanly")
def legacy_arrays_and_names_migrated(ctx):
    assert np.allclose(ctx["loaded_sigma"][:, :2], ctx["orig_sig"])
    assert np.allclose(ctx["loaded_wage0"][:, :2], ctx["orig_w0"])
    assert ctx["loaded_dep_prev_ndim"] == 3
    assert ctx["has_new_wage_key"]


@then("knowledge wage history has an entry for every simulated week, unemployment stays finite, and money is conserved")
def legacy_history_and_unemployment(ctx):
    b = ctx["loaded"]
    assert len(b.history["wage.knowledge_work"]) == len(b.history["gdp"])
    assert np.isfinite(b.series("unemployment_rate")).all()
    assert np.abs(b.series("money_check")).max() < 1e-6 * b.money0
