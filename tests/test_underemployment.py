"""Step definitions for tests/features/underemployment.feature (pytest-bdd, spec underemployment)."""
import copy

import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from sim import LeverChange
from sim.saves import from_dict, to_dict
from sim.world import K

scenarios("features/underemployment.feature")


@pytest.fixture
def ctx():
    return {}


@given("a new world starting in 2026")
def new_world(make_world, ctx):
    ctx["world"] = make_world()


@given("the baseline at year 5")
def year5(baseline_year_5, ctx):
    w = copy.deepcopy(baseline_year_5, {id(baseline_year_5.cfg): baseline_year_5.cfg})
    w.step()
    ctx["world"] = w


def _benefit_and_full_wage(w, wage):
    """Benefit per worker and full-week wage after tax per worker (R, NW), as the step computed them."""
    c = w.cfg
    pol = w.levers.resolved()
    ref = w.avg_wage0 * (w._cpi(w.last["pb"]) / w.cpi0)
    ben = (pol["unemployment_benefit"] * ref)[:, None]
    t_w = np.stack([pol[f"income_tax.{p}"] for p in c.worker_pops], 1)
    return ben, wage * c.prod_w * (1 - t_w)


@when(parsers.parse("the world runs for {weeks:d} weeks, recording household incomes every {every:d} weeks"))
def run_recording(ctx, weeks, every):
    w = ctx["world"]
    c = w.cfg
    rows = []
    for k in range(weeks):
        wage = w.preg[:, c.WG].copy()                 # the wage this week's pay uses
        w.step()
        if k % every == 0:
            rows.append((w.last["net_hh"][:, c.WI].copy(), w.last["hh_groups"]["people"][:, c.WI].copy(),
                         w.last["ben_lead"].copy()))
    ctx["rows"] = rows


@then("within every worker pop and region where a full week's wage after tax is at least the benefit, "
      "employed households get at least as much per person as jobless ones")
def employed_not_worse(ctx):
    checked = 0
    for net, people, lead in ctx["rows"]:
        ok = (lead == 0) & (people[..., 0] > 0) & (people[..., 1] > 0)
        e = net[..., 0] / np.maximum(people[..., 0], 1e-300)
        j = net[..., 1] / np.maximum(people[..., 1], 1e-300)
        assert (e[ok] >= j[ok] * (1 - 1e-9)).all(), (e[ok], j[ok])
        checked += int(ok.sum())
    assert checked > 0


@when("everyone in every worker pop is given a job and the simulation runs for 1 week")
def everyone_employed(ctx):
    w = ctx["world"]
    WI = w.cfg.WI
    w.emp[:, WI] = w.N[:, WI] * 0.999                # a few jobless, so both benefits are paid
    ctx["U"] = w.unemployed_workers()[:, WI].copy()
    w.step()


@then("the benefit for each idle full-time equivalent equals the benefit for each jobless worker")
def idle_paid_like_jobless(ctx):
    w = ctx["world"]
    c = w.cfg
    lab = w.last["lab"]
    idle_fte = (lab["H"] - lab["emp"]) / (c.prod_w * K)
    assert (idle_fte > 0).any()
    ben_idle = w.last["ben_idle_p"]
    ben_job = w.last["ben_p"][:, c.WI] - ben_idle
    per_idle = ben_idle / np.maximum(idle_fte * K, 1e-300)
    per_job = ben_job / np.maximum(ctx["U"] * K, 1e-300)
    m = (idle_fte > 1e-9) & (ctx["U"] > 1e-9)
    np.testing.assert_allclose(per_idle[m], per_job[m], rtol=1e-9)
    assert w.last["ben_p"].sum() > 0


@then("employment falls back to the jobs kept, without laying off anyone who worked that week")
def back_to_jobs_kept(ctx):
    w = ctx["world"]
    c = w.cfg
    lab = w.last["lab"]
    pw = c.prod_w * K * w.part[:, c.WI]
    worked = lab["emp"] / pw
    kept = np.maximum(w.work_s, lab["emp"]) / pw
    assert (w.last["lay"] > 0).any()
    # births, deaths and retirement move the counts by a few hundredths of a percent after the labor step
    assert (w.emp[:, c.WI] >= worked * (1 - 1e-3) - w.last["quits"]).all()
    assert (w.emp[:, c.WI] <= np.maximum(kept, worked) * (1 + 1e-3) + w.last["hire"] + 1e-9).all()
    assert abs(w.latest("money_check")) < w.money0 * 1e-9


@when("the unemployment benefit is raised to 1.5 and the simulation runs for 1 week")
def high_benefit(ctx):
    w = ctx["world"]
    ctx["emp0"] = w.emp[:, w.cfg.WI].copy()
    w.step([LeverChange.from_dict(dict(lever="unemployment_benefit", value=1.5))])


@then("pops whose wage the benefit beats by 100% or more all quit and nobody is hired into them")
def all_quit(ctx):
    w = ctx["world"]
    lead, quits, lay = w.last["ben_lead"], w.last["quits"], w.last["lay"]
    full = lead >= 1
    assert full.any()
    stay = np.maximum(ctx["emp0"] - lay, 0)
    np.testing.assert_allclose(quits[full], stay[full], rtol=1e-3)   # emp0 is before this week's births and deaths
    assert (w.last["hire"][full] == 0).all()


@then("pops the benefit beats by less lose that share of the employed who weren't laid off")
def some_quit(ctx):
    w = ctx["world"]
    lead, quits, lay = w.last["ben_lead"], w.last["quits"], w.last["lay"]
    part = (lead > 0) & (lead < 1)
    assert part.any()
    stay = np.maximum(ctx["emp0"] - lay, 0)
    np.testing.assert_allclose(quits[part], lead[part] * stay[part], rtol=1e-3)


@then("pops the benefit doesn't beat don't quit")
def none_quit(ctx):
    w = ctx["world"]
    zero = w.last["ben_lead"] == 0
    assert (w.last["quits"][zero] == 0).all()


@then("saving and reloading preserves the staffing average and produces identical next-week history")
def roundtrip(cfg, ctx):
    w = ctx["world"]
    loaded = from_dict(to_dict(w), cfg)
    np.testing.assert_array_equal(loaded.work_s, w.work_s)
    w.step()
    loaded.step()
    for name in w.history:
        np.testing.assert_array_equal(loaded.history[name][-1], w.history[name][-1])


@then("a save without the staffing average loads and steps with money conserved")
def legacy(cfg, ctx):
    saved = to_dict(ctx["world"])
    del saved["state"]["work_s"]
    old = from_dict(saved, cfg)
    assert old.work_s is None
    old.step()
    assert old.work_s is not None
    assert abs(old.latest("money_check")) < old.money0 * 1e-9
