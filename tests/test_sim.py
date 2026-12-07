import copy

import numpy as np
import pytest

from sim import Config, LeverChange, LeverError, World
from sim.run import run
from sim.saves import from_dict, to_dict


@pytest.fixture(scope="session")
def cfg():
    return Config()


@pytest.fixture(scope="session")
def baseline(cfg):
    """A full 'do nothing' game, 2026-2050."""
    return run(2050, cfg=cfg)


def test_full_run_finishes(baseline):
    assert baseline.finished
    assert len(baseline.history["gdp"]) == baseline.cfg.end_tick + 1


def test_money_is_conserved(baseline):
    # money is only moved between pops, owners and governments, never created or lost
    drift = baseline.series("money_check")
    scale = baseline.money0
    assert np.abs(drift).max() < 1e-9 * scale


def test_no_nan_or_negative(baseline):
    for name, rows in baseline.history.items():
        arr = np.array(rows)
        assert np.isfinite(arr).all(), name
    w = baseline
    assert (w.N >= 0).all() and (w.emp >= 0).all() and (w.emp <= w.N * (1 + 1e-9)).all()
    assert (w.agents > 0).all() and (w.robots >= 0).all()
    assert (w.pg > 0).all() and (w.preg > 0).all()
    assert (w.cap >= 0).all()
    assert np.allclose(w.N.sum(1), np.array(w.history["population"][-1][:w.cfg.R]), rtol=1e-9)


def test_start_is_calm(baseline):
    """The settle-in period leaves 2026 close to the calibrated starting point."""
    w = baseline
    un0 = w.history["unemployment_rate"][0][-1]
    assert 0.05 < un0 < 0.11
    cpi0 = w.history["cpi"][0][-1]
    assert abs(cpi0 - 1) < 0.05


def test_automation_takes_off(baseline):
    s = baseline.series("automated_share")
    assert s[0] < 0.05
    work = baseline.series("agent_work_share")
    assert work[0] < 0.05 and work[-1] > 0.9      # agents end up doing almost all knowledge work
    a = baseline.series("agents")
    assert a.max() > 50 * a[0]


def test_deterministic(cfg):
    a, b = World(cfg), World(cfg)
    for _ in range(52):
        a.step()
        b.step()
    for k in a.history:
        assert np.array_equal(np.array(a.history[k]), np.array(b.history[k])), k


def test_save_load_roundtrip(cfg):
    a = World(cfg)
    for _ in range(30):
        a.step()
    b = from_dict(to_dict(a), cfg)
    for _ in range(30):
        a.step([])
        b.step([])
    for k in a.history:
        assert np.array_equal(np.array(a.history[k]), np.array(b.history[k])), k


def test_lever_validation(cfg):
    w = World(cfg, warmup=False)
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("no_such_lever", 0.1)])
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("income_tax", 0.1)])  # missing key
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("basic_income", 99)])  # out of range
    with pytest.raises(LeverError):
        w.apply_changes([LeverChange("basic_income", 0.1, region="atlantis")])


def test_regional_override(cfg):
    w = World(cfg, warmup=False)
    w.apply_changes([
        LeverChange("automation_tax", 0.2, key="robots"),
        LeverChange("automation_tax", 0.5, key="robots", region="europe"),
    ])
    pol = w.levers.resolved()
    i = cfg.ri["europe"]
    assert pol["automation_tax.robots"][i] == 0.5
    assert pol["automation_tax.robots"][cfg.ri["africa"]] == 0.2
    w.apply_changes([LeverChange("automation_tax", None, key="robots", region="europe")])
    assert w.levers.resolved()["automation_tax.robots"][i] == 0.2


def test_basic_income_keeps_public_services_and_jobs(cfg):
    base = World(cfg)
    ubi = World(cfg)
    ubi.apply_changes([LeverChange("basic_income", 0.3)])
    machines_fill, public, gap = [], [], []
    for _ in range(104):
        base.step()
        ubi.step()
        machines_fill.append(ubi.latest("producer_fill.machines"))
        public.append(ubi.last["q_pub"].sum() / base.last["q_pub"].sum())
        gap.append(ubi.latest("unemployment_rate") - base.latest("unemployment_rate"))
    # Spec 0002: factories keep making the machines other producers need (0.95 before spec 0003;
    # public spending now stays up, so demand is higher and the floor is a little lower).
    assert min(machines_fill) >= 0.93
    # Spec 0003: public spending is a share of all revenue, so basic income no longer cuts it...
    assert min(public) >= 0.9
    # ...and doesn't cost jobs in services and health care.
    assert max(gap) <= 0.02
    # Not tested: whether manual workers end up better off. Basic income raises prices and wages
    # don't follow prices yet, so they don't (known issue; spec 0004).


def test_public_services_reach_people(cfg):
    w = World(cfg)
    share = w.latest("public_share_of_needs")
    assert 0.2 < share < 0.6
    w.apply_changes([LeverChange("public_spending", 0.0)])
    for _ in range(4):
        w.step()
    assert w.latest("public_share_of_needs") < 0.05


def test_start_is_recorded_before_the_first_week(cfg):
    w = World(cfg)
    assert w.tick == 0 and len(w.history["gdp"]) == 1          # provisional week 0
    start_gdp = w.latest("gdp")
    assert abs(w.latest("real_gdp") / start_gdp - 1) < 0.05    # 2026 prices are ~1
    assert w.events == []                                      # no events from the provisional week
    w.step()
    assert len(w.history["gdp"]) == 1                          # replaced, not added
    assert abs(w.latest("gdp") / start_gdp - 1) < 0.02
    w.step()
    assert len(w.history["gdp"]) == 2


def test_real_output_is_measured_at_2026_prices(baseline):
    gdp, real, cpi = (baseline.series(m) for m in ("gdp", "real_gdp", "cpi"))
    assert abs(real[0] / gdp[0] - 1) < 0.02                 # 2026 prices are ~1
    assert real[-1] > real[0]                                # machines raise real output
    # real GDP is GDP with price changes taken out, roughly GDP / prices
    assert abs((real[-1] / real[0]) / ((gdp[-1] / gdp[0]) / (cpi[-1] / cpi[0])) - 1) < 0.5


def test_mass_unemployment_pushes_wages_down(baseline):
    """Wage competition: once agents take most knowledge work, the jobless push knowledge wages down."""
    w = baseline
    emp = w.series("employment_rate.knowledge_workers", "north_america")
    wage = w.series("knowledge_wage_index", "north_america")
    low = np.argmax(emp < 0.3)
    assert emp[low] < 0.3, "expected mass knowledge-work unemployment in North America"
    assert wage[-1] < 0.5 * wage[0]


def test_minimum_wage_is_a_floor(cfg):
    w = World(cfg)
    i = cfg.ri["europe"]
    w.apply_changes([LeverChange("minimum_wage", 0.9, region="europe")])
    for _ in range(10):
        w.step()
    floor = 0.9 * w.avg_wage0[i]
    assert w.preg[i, cfg.KWG] * cfg.prod_k[i] >= floor * (1 - 1e-9)
    assert w.preg[i, cfg.MWG] * cfg.prod_m[i] >= floor * (1 - 1e-9)


def test_no_hidden_labor_shortage(baseline):
    """Spec 0004: a labor shortage raises wages and brings more machines, so it doesn't last.
    No region does less than half its planned work for more than half a year in a row."""
    w = baseline
    for r in w.cfg.regions:
        for kind in ("knowledge", "manual"):
            short = w.series(f"labor_fill.{kind}", r) < 0.5
            run_len = longest = 0
            for s in short:
                run_len = run_len + 1 if s else 0
                longest = max(longest, run_len)
            assert longest <= 26, f"{r} {kind}: {longest} weeks below half its planned work"


def test_poor_regions_dont_swing(baseline):
    """Spec 0004: after 2040 no region's wellbeing moves by more than 0.25 within a year
    (before the fix, hidden shortages made poor regions swing by up to 0.65)."""
    w = baseline
    t0 = 14 * 52
    for r in w.cfg.regions:
        wb = w.series("wellbeing", r)[t0:]
        assert np.abs(wb[52:] - wb[:-52]).max() < 0.25, r


# ---------------------------------------------------------------- spec 0005: research
def test_research_starts_as_today(baseline):
    """2026: every region spends 6% of its investment on research, split 40/30/30."""
    w = baseline
    for r in w.cfg.regions:
        assert abs(w.series("research_share", r)[0] - 0.06) < 0.002, r
        for k, share in (("agent", 0.4), ("robot", 0.3), ("production", 0.3)):
            assert abs(w.series(f"research_split.{k}", r)[0] - share) < 0.01, (r, k)


def test_leader_keeps_todays_pace(baseline):
    """The leading region's agents can do 96% of knowledge work between 2031 and 2036."""
    cap = baseline.series("agent_capability")       # world value = the frontier
    year = 2026 + np.argmax(cap > 0.96) / 52
    assert cap.max() > 0.96 and 2031 <= year <= 2036, year


def test_expensive_manual_work_pulls_robot_research(cfg):
    """A high minimum wage makes manual work expensive, so more of Europe's research goes to robots."""
    def robot_split(changes):
        w = World(cfg)
        w.apply_changes(changes)
        for _ in range(104):
            w.step()
        return w.series("research_split.robot", "europe")[-1]
    base = robot_split([])
    high = robot_split([LeverChange("minimum_wage", 0.9, region="europe")])
    assert high > base + 0.01, (base, high)


def test_spillover_closes_a_fifth_of_the_gap_a_year(cfg):
    """With no research progress anywhere, regions behind the frontier close 20% of the gap a year."""
    c2 = copy.deepcopy(cfg)
    for t in c2.tech["tracks"].values():
        t["rate"] = 0.0
    w = World(c2)
    T = np.ones(c2.R)
    T[c2.ri["north_america"]] = 2.0
    w.T["agent"] = T.copy()
    for _ in range(52):
        w.step()
    gap = 2.0 - w.T["agent"][c2.ri["africa"]]
    assert abs(gap - 0.8) < 0.02, gap


def test_research_grows_with_profits(baseline):
    """Spec 0006: owners never put less than the 2026 share (6%) of their investment into research."""
    w = baseline
    for r in w.cfg.regions + [None]:
        share = w.series("research_share", r)
        assert share.min() > 0.06 - 1e-6, r


# ---------------------------------------------------------------- spec 0008: agents stay put
def test_no_one_week_crashes(baseline):
    """Spec 0008: agents stay where they work, so a region's agents can't vanish for a week.
    No week does more than 10 points less of its planned work than the weeks before and after
    (before the fix, Africa fell from about 95% to 36% for single weeks). Lasting shortages are
    test_no_hidden_labor_shortage's business."""
    w = baseline
    for r in w.cfg.regions:
        for kind in ("knowledge", "manual"):
            f = w.series(f"labor_fill.{kind}", r)
            dip = np.minimum(f[:-2], f[2:]) - f[1:-1]
            assert dip.max() < 0.10, f"{r} {kind}: a {dip.max():.2f} dip in week {int(dip.argmax()) + 1}"


def test_world_agent_output_is_averaged_over_agents(baseline):
    """Spec 0008: the world value lies between the regions' values (it used to be averaged over
    human office workers and fell below them)."""
    w = baseline
    h = np.array(w.history["agent_output_per_week"])
    regions, world = h[:, :-1], h[:, -1]
    assert (world >= regions.min(1) - 1e-9).all() and (world <= regions.max(1) + 1e-9).all()


def test_saves_before_agents_stay_put_load(cfg):
    """Spec 0008: a save without last week's agent placement loads and plays on."""
    a = World(cfg)
    for _ in range(10):
        a.step()
    d = to_dict(a)
    del d["state"]["dep_prev"]
    b = from_dict(d, cfg)
    assert b.dep_prev is None
    for _ in range(5):
        b.step()
    assert b.dep_prev is not None


# ---------------------------------------------------------------- spec 0009: who goes short
def test_2026_hardship_matches_today(baseline):
    """Spec 0009: the share going without in 2026 matches today's undernourishment within a point."""
    w = baseline
    for i, r in enumerate(w.cfg.regions):
        got = w.series("going_without", r)[0]
        assert abs(got - w.cfg.undernourished[i]) < 0.01, (r, got)


def test_spread_formula_matches_sampled_households():
    """Spec 0009: shares and spending from the formula match 100,000 sampled households within 1%."""
    from sim.world import _share_below, _spent_up_to
    rng = np.random.default_rng(3)
    for m, d, sig in ((100.0, 80.0, 0.4), (50.0, 120.0, 0.6), (200.0, 60.0, 1.0)):
        b = m * np.exp(sig * rng.standard_normal(100_000) - sig * sig / 2)
        assert abs(float(_share_below(m, d, sig)) - (b < d).mean()) < 0.01
        assert abs(float(_spent_up_to(m, d, sig)) / np.minimum(b, d).mean() - 1) < 0.01


def test_jobless_go_without_more(baseline):
    """Spec 0009: wherever unemployment is above 10%, the jobless go without more than the employed."""
    w = baseline
    for r in w.cfg.regions:
        u = w.series("unemployment_rate", r)
        e, j = w.series("going_without.employed", r), w.series("going_without.jobless", r)
        hi = u > 0.10
        assert (j[hi] >= e[hi] - 1e-9).all(), r


def test_benefits_reduce_hardship(cfg, baseline):
    """Spec 0009: raising North America's unemployment benefit to 0.8 lowers its share going without in 2045."""
    w = World(cfg)
    w.apply_changes([LeverChange("unemployment_benefit", 0.8, region="north_america")])
    t = 19 * 52
    while w.tick <= t:
        w.step()
    assert w.series("going_without", "north_america")[t] < baseline.series("going_without", "north_america")[t] - 0.05


def test_pops_show_households(baseline):
    """Spec 0009: the pop records show households with and without a job."""
    from server.views import pops
    d = pops(baseline, "north_america")
    for rec in d["pops"]:
        if rec["pop"] in ("knowledge_workers", "manual_workers"):
            hh = rec["households"]
            assert set(hh) == {"employed", "jobless"}
            assert hh["jobless"]["going_without"] >= hh["employed"]["going_without"]
            assert 0 <= rec["going_without_severe"] <= rec["going_without"] <= 1


def test_saves_before_households_load(cfg):
    """Spec 0009: a save without households or income spread loads and plays on."""
    a = World(cfg)
    for _ in range(10):
        a.step()
    d = to_dict(a)
    del d["state"]["spread"], d["state"]["inc_pp_s"]
    b = from_dict(d, cfg)
    assert np.allclose(b.spread, a.spread)
    for _ in range(5):
        b.step()
    assert 0 <= b.series("going_without", "africa")[-1] <= 1


# ---------------------------------------------------------------- spec 0010: people
def test_2026_births_and_deaths_match_data(cfg, baseline):
    """Spec 0010: the first week's births and deaths match today's rates within 5%."""
    pop = np.array(baseline.history["population"][0][:cfg.R])
    births = np.array(baseline.history["births"][0][:cfg.R])
    deaths = np.array(baseline.history["deaths"][0][:cfg.R])
    assert np.allclose(births, cfg.birth_rate * pop, rtol=0.05)
    assert np.allclose(deaths, cfg.death_rate * pop, rtol=0.05)
    assert np.allclose(baseline.history["life_expectancy"][0][:cfg.R], cfg.life_expectancy, atol=0.5)


def test_without_hardship_populations_follow_data():
    """Spec 0010: with hardship and health care effects off, populations follow today's trends."""
    c = Config()
    c.params["people"].update(hardship_mortality=1.0, famine_deaths_per_year=0.0, famine_birth_cut=0.0,
                              health_care_effect=0.0)
    w = run(2050, cfg=c)
    growth = lambda r: w.series("population", r)[-1] / w.series("population", r)[0]
    assert 1.60 <= growth("africa") <= 1.85
    assert growth("europe") < 1 and growth("east_asia") < 1
    assert np.abs(np.array(w.history["life_expectancy"][-1][:c.R]) - c.life_expectancy).max() < 1.0
    assert np.abs(w.series("deaths_from_hardship")).max() < 1e-6


def test_going_without_costs_lives_and_famine_cuts_births(baseline):
    """Spec 0010: more people going without means more deaths from hardship; a famine cuts births."""
    w = copy.deepcopy(baseline)
    R, NP = w.cfg.R, w.N.shape[1]
    health = np.ones(R) * 1e3
    w.demo["health0"] = health.copy()

    def run_week(without, severe):
        v = copy.deepcopy(w)
        return v._demography(np.full((R, NP, 2), without), np.full((R, NP, 2), severe), health)

    calm, short, famine = run_week(0.0, 0.0), run_week(0.5, 0.0), run_week(0.5, 0.3)
    assert (short["deaths"] > calm["deaths"]).all()
    assert (famine["deaths"] > short["deaths"]).all()
    assert (famine["births"] < short["births"]).all()
    assert np.allclose(short["births"], calm["births"])
    assert (famine["life_expectancy"] < short["life_expectancy"]).all()
    assert (short["life_expectancy"] < calm["life_expectancy"]).all()


def test_more_health_care_raises_life_expectancy(baseline):
    """Spec 0010: more health care per person lowers death rates and raises life expectancy.
    (Raising public_spending in a full game doesn't show this yet: the deficit raises prices,
    so more people go without; see the spec's outcome.)"""
    w = copy.deepcopy(baseline)
    R, NP = w.cfg.R, w.N.shape[1]
    w.demo["health0"] = np.ones(R)
    zero = np.zeros((R, NP, 2))
    same = copy.deepcopy(w)._demography(zero, zero, np.ones(R))
    more = copy.deepcopy(w)._demography(zero, zero, np.full(R, 2.0))
    gain = more["life_expectancy"] - same["life_expectancy"]
    assert (more["deaths"] < same["deaths"]).all()
    assert ((gain > 0.5) & (gain < 6)).all()


def test_people_are_counted_exactly(baseline):
    """Spec 0010: people only change by births and deaths; age groups add up to the pops."""
    w = baseline
    assert np.allclose(w.age.sum(2), w.N)
    pop = w.series("population")
    flow = (w.series("births") - w.series("deaths")) * 7 / 365.25
    assert np.allclose(np.diff(pop), flow[1:], rtol=1e-9, atol=1e-6)
    assert (w.series("population", "africa")[-1] > 1.4 * w.series("population", "africa")[0])


def test_saves_before_people_load(cfg):
    """Spec 0010: a save without age groups loads, splits people by today's shares and plays on."""
    from sim.report import build
    a = World(cfg)
    for _ in range(10):
        a.step()
    d = to_dict(a)
    for k in ("age", "lfp", "part", "demo", "pop_peak"):
        del d["state"][k]
    for k in [k for k in d["history"] if k in ("population", "children", "working_age", "retired", "dependency_ratio",
                                                 "population_vs_peak", "births", "deaths", "deaths_from_hardship",
                                                 "life_expectancy")]:
        del d["history"][k]
    b = from_dict(d, cfg)
    assert np.allclose(b.age.sum(2), b.N)
    for _ in range(5):
        b.step()
    assert b.series("population")[-1] > 0
    build(b)


def test_save_to_file_roundtrip(cfg, tmp_path):
    """Saving to a file and loading it back gives the same game (broken since spec 0005, fixed with 0010)."""
    from sim.saves import load, save
    a = World(cfg)
    for _ in range(5):
        a.step()
    b = load(save(a, tmp_path / "game.json.gz"), cfg)
    a.step([])
    b.step([])
    for k in a.history:
        assert np.array_equal(np.array(a.history[k]), np.array(b.history[k])), k


# ---------------------------------------------------------------- spec 0011: trade
def test_trade_adds_up(cfg, baseline):
    """Spec 0011: each traded good's net trade adds up to zero over the regions, every week;
    the world's exports equal its imports."""
    goods = [cfg.goods[g] for g in np.where(cfg.is_global)[0]]
    for g in goods:
        net = np.array(baseline.history[f"net_exports.{g}"])
        assert np.abs(net[:, :cfg.R].sum(1)).max() < 1e-9, g
    ex, im = baseline.series("exports"), baseline.series("imports")
    assert np.allclose(ex, im, rtol=1e-9, atol=1e-9)
    assert np.allclose(baseline.series("trade_balance"), 0, atol=1e-9)


def test_2026_trade_balances(cfg, baseline):
    """Spec 0011: every region's trade balances in the first week (within 2% of its exports)."""
    ex = np.array(baseline.history["exports"][0][:cfg.R])
    bal = np.array(baseline.history["trade_balance"][0][:cfg.R])
    assert (np.abs(bal) <= 0.02 * ex).all()


def test_trade_and_output_in_the_api(cfg, baseline):
    """Spec 0011: the region record has trade and output values that add up; /api/state/trade lists every region."""
    from server.views import region_detail, trade
    w = baseline
    i = cfg.ri["north_america"]
    d = region_detail(w, "north_america")
    t = d["trade"]
    assert t["exports"] == pytest.approx(w.latest("exports", "north_america"), rel=1e-3)
    assert t["balance"] == pytest.approx(t["exports"] - t["imports"], rel=1e-3, abs=1e-3)
    ps = w._seller_prices()[i]
    made = sum(w.last["Q"][i, l] * ps[cfg.line_output[l]] for l in range(cfg.L))
    assert abs(sum(ind["output_value"] for ind in d["industries"]) - made) < 1e-3 * made
    for g in t["goods"]:
        sign = 1 if g["direction"] == "export" else -1
        assert sign * g["quantity"] == pytest.approx(w.latest(f"net_exports.{g['good']}", "north_america"), rel=1e-3)
    all_ = trade(w)
    assert [r["region"] for r in all_["regions"]] == list(cfg.regions)
    assert all(r["output"] for r in all_["regions"])


# ---------------------------------------------------------------- spec 0013: deaths you can see
def test_hardship_deaths_total_adds_up(baseline):
    """Spec 0013: the running total is the week-by-week sum of deaths from hardship; the share is
    that total over the 2026 population; the event fires in the default game."""
    w = baseline
    wk = 7 / 365.25
    rate = np.array(w.history["deaths_from_hardship"])
    total = np.array(w.history["hardship_deaths_total"])
    assert np.allclose(total, np.cumsum(rate, 0) * wk, rtol=1e-9, atol=1e-9)
    pop0 = np.array(w.history["population"][0])
    assert np.allclose(np.array(w.history["hardship_deaths_share"][-1]), total[-1] / pop0)
    assert 300 < total[-1][-1] < 600          # about 415 million in the default game (spec 0010)
    assert any(e["id"] == "hardship_deaths" and e["region"] is None for e in w.events)


def test_saves_before_deaths_total_load(cfg):
    """Spec 0013: a save without the running total loads, and the total starts from its history."""
    a = World(cfg)
    for _ in range(30):
        a.step()
    d = to_dict(a)
    for k in ("hardship_deaths_total", "hardship_deaths_share"):
        del d["history"][k]
    b = from_dict(d, cfg)
    a.step()
    b.step()
    assert np.allclose(b.history["hardship_deaths_total"][-1], a.history["hardship_deaths_total"][-1])
    assert np.isnan(b.history["hardship_deaths_total"][0][0])


def test_overview_and_map_show_deaths(baseline):
    """Spec 0013: the overview, its summary and the map carry deaths from hardship since 2026."""
    from server.views import overview, regions_summary
    o = overview(baseline)
    assert o["metrics"]["hardship_deaths_total"]["value"] > 100
    assert "died from hardship since 2026" in o["summary"]
    m = regions_summary(baseline)
    assert "hardship_deaths_share" in m["map_metrics"] and "life_expectancy" in m["map_metrics"]
    assert all(r["metrics"]["hardship_deaths_share"] >= 0 for r in m["regions"])
