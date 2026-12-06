"""The simulation core: world state and the weekly tick.

Units
-----
* pops, agents, robots: millions
* goods and money: billions of credits (bn) per week; 1 unit of a good
  costs 1 credit at the 2026 calibration prices
* per-person / per-agent values: credits; multiply by K (1e-3) with millions
  to get bn

Tick phases (see DESIGN.md section 4):
  1 actions  2 tech  3 owner decisions  4 labor  5 goods + production
  6 (surcharge)  7 income, taxes, government  8 pops adapt
  9 construction / robots / depreciation  10 indicators + events
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from .config import CAP, KW, MW, NP, POP_TYPES, K, Config
from .levers import LeverChange, Levers


def _logistic_phi(T, d: dict):
    return d["phi_max"] / (1.0 + np.exp(-d["phi_k"] * (np.log(T) - np.log(d["phi_half"]))))


class World:
    def __init__(self, cfg: Config | None = None, seed: int = 1, warmup: bool = True):
        self.cfg = cfg or Config()
        self.seed = seed
        self.rng = np.random.default_rng(seed)  # reserved; the model is currently deterministic
        self.levers = Levers(self.cfg)
        self.action_log: list[dict] = []
        self.history: dict[str, list] = defaultdict(list)
        self.events: list[dict] = []
        self._fired: set = set()
        self._init_state()
        self._calibrate()
        self.tick = -self.cfg.warmup if warmup else 0
        self.provisional = False
        if warmup:
            while self.tick < 0:
                self.step()
        self._mark_start()
        if warmup:
            # Record the calibrated start as a provisional week 0, so indicators exist
            # before the first week is played. The first real week replaces it.
            self._record(self._start_locals, provisional=True)
            del self._start_locals

    # ------------------------------------------------------------------ state
    def _init_state(self):
        c = self.cfg
        R, G, L, B = c.R, c.G, c.L, c.B
        pop = c.population
        # N: people per pop. emp: people in households whose worker has a job
        # (same unit as N; employment rate = emp / N). Owners count as employed.
        self.N = np.zeros((R, NP))
        self.N[:, CAP] = pop * c.capitalist_share
        rest = pop - self.N[:, CAP]
        self.N[:, KW] = rest * c.knowledge_share
        self.N[:, MW] = rest * (1 - c.knowledge_share)
        self.emp = self.N * (1 - c.unemployed_share[:, None])
        self.emp[:, CAP] = self.N[:, CAP]
        self.agents = c.agents0.copy()
        self.robots = c.robots0.copy()
        # one technology level per region and track (spec 0005)
        self.T = {k: np.full(R, float(v["start"])) for k, v in c.tech["tracks"].items()}
        self.pg = np.ones(G)
        self.preg = np.ones((R, G))
        self.sur = np.zeros((R, G))
        self.cap = np.zeros((R, B))
        self.util = np.ones((R, L))
        self.mix = np.ones((R, L))
        self.sigma_k = np.ones(R)
        self.sigma_m = np.ones(R)
        self.M_pop = np.zeros((R, NP))
        self.M_cap = np.zeros(R)
        self.M_gov = np.zeros(R)
        self.transport_loss = 0.0
        self.inc_s = np.zeros((R, NP))
        self.gov_rev_s = np.zeros(R)
        self.avg_wage = np.ones(R)
        self.sell_last = np.ones((R, G))
        self.fill_last = np.ones((R, G))
        self.fin_last = np.ones((R, G))     # share of producers' input needs met last week
        self.prov_pp = np.zeros((R, G))     # public services per person (units / week), spec 0003
        self.pub_share0 = None              # 2026 share of revenue for public purchases, set at the start
        self.compute_fill = 1.0
        self.agent_marg = 0.0
        self.agent_room = 0.0
        self.agent_best_v = 0.0
        self.rob_marg = np.zeros(R)
        self.wellbeing = np.full((R, NP), 0.8)
        self.wb_slow = np.full(R, 0.8)
        self.rd_units_last = np.zeros((R, len(c.tech["tracks"])))   # research units per region and track
        self.rd0 = None                 # per track: the 2026 research of the region that spent most
        self.rd_split = np.broadcast_to(self._rd_base(), (R, len(c.tech["tracks"]))).copy()
        self.bill_s = None              # smoothed bills research could cut (knowledge, manual, inputs)
        self.bill0 = None               # the same in 2026
        self.dep_prev = None            # last week's agent placement, owner x work region (spec 0008)
        self.rd_budget0 = None          # owners' research budget in 2026
        self.mrel0 = None
        self.mix0 = None
        self.roi0 = None
        self.roi_s = None
        self.transfers_s = np.zeros(R)
        self._auto_params()

    def _auto_params(self):
        t = self.cfg.tech
        a, r = t["agents"], t["robots"]
        Ta, Tr = self.T["agent"], self.T["robot"]
        self.qa = a["q0"] * Ta ** a["q_exp"]
        self.ca = a["compute0"] * Ta ** a["compute_exp"]
        self.ea = a["energy"]
        self.phi_a = _logistic_phi(Ta, a)
        self.qr = r["q0"] * Tr ** r["q_exp"]
        self.cr = r["compute0"] * Tr ** r["compute_exp"]
        self.er = r["energy"]
        self.mr = r["machines"]
        self.body_cost = r["body_cost0"] * Tr ** r["body_cost_exp"]
        self.phi_r = _logistic_phi(Tr, r)

    def _rd_base(self) -> np.ndarray:
        """2026 split of research over the tracks (agent, robot, production)."""
        b = np.array([t["rd_share"] for t in self.cfg.tech["tracks"].values()], float)
        return b / b.sum()

    def _coefs(self) -> np.ndarray:
        """Effective input coefficients (R, L, G)."""
        c = self.cfg
        A = np.broadcast_to(c.A0, (c.R, c.L, c.G)).copy()
        prod_f = self.T["production"] ** c.tech["production_input_exp"]
        nonlab = ~c.is_labor
        A[:, :, nonlab] *= prod_f[:, None, None]
        A[:, :, c.KWG] *= self.sigma_k[:, None]
        A[:, :, c.MWG] *= self.sigma_m[:, None]
        return A

    def _buyer_prices(self) -> np.ndarray:
        c = self.cfg
        pb = self.preg.copy()
        pb[:, c.is_global] = self.pg[c.is_global] * (1 + self.sur[:, c.is_global])
        return pb

    def _seller_prices(self) -> np.ndarray:
        c = self.cfg
        ps = self.preg.copy()
        ps[:, c.is_global] = self.pg[c.is_global]
        return ps

    def workers(self):
        """Employed workers (millions) in knowledge and manual work."""
        p = self.cfg.participation
        return self.emp[:, KW] * p, self.emp[:, MW] * p

    def unemployed_workers(self):
        """Working-age people without a job, per pop (R, NP); zero for owners."""
        return (self.N - self.emp) * self.cfg.participation[:, None]

    # ------------------------------------------------------------ consumption
    def _consume(self, budget: np.ndarray, pb: np.ndarray, prov: np.ndarray | None = None):
        """Tiered purchases. budget (R,NP) bn. prov (R,G): public services each person receives
        (units per person per week); they count toward needs before people shop (spec 0003).
        Returns purchases (R,NP,G), tier fulfilment (R,NP,3) and the provision used (R,NP,G)."""
        c = self.cfg
        R = c.R
        q = np.zeros((R, NP, c.G))
        used = np.zeros((R, NP, c.G))
        tiers = np.zeros((R, NP, 3))  # fulfilment of basic, everyday, luxury ratio
        for r in range(R):
            scale = c.living_standard[r]
            for k in range(NP):
                persons = self.N[r, k]
                B = max(0.0, budget[r, k])
                n1 = c.need_basic * persons * scale * c.class_mult[k] * K
                n2 = c.need_everyday * persons * scale * c.class_mult[k] * K
                c1 = float(n1 @ pb[r])
                c2 = float(n2 @ pb[r])
                if c1 <= 0:
                    continue
                # public provision covers needs first (basic tier, then everyday); any excess is lost
                p = prov[r] * persons * K if prov is not None else np.zeros(c.G)
                p1 = np.minimum(p, n1)
                p2 = np.minimum(p - p1, n2)
                used[r, k] = p1 + p2
                m1, m2 = n1 - p1, n2 - p2              # what is left to buy
                d1, d2 = float(m1 @ pb[r]), float(m2 @ pb[r])
                if B <= d1:
                    f1 = B / d1 if d1 > 0 else 1.0
                    q[r, k] = m1 * f1
                    tiers[r, k] = ((c1 - d1 + f1 * d1) / c1, (c2 - d2) / c2 if c2 > 0 else 0, 0)
                    continue
                q[r, k] = m1
                B -= d1
                if B <= d2:
                    f2 = B / d2 if d2 > 0 else 1.0
                    q[r, k] += m2 * f2
                    tiers[r, k] = (1, (c2 - d2 + f2 * d2) / c2 if c2 > 0 else 1, 0)
                    continue
                q[r, k] += m2
                B -= d2
                q[r, k] += c.luxury * B / pb[r]
                tiers[r, k] = (1, 1, min(1.0, B / (c1 + c2)))
        return q, tiers, used

    # ---------------------------------------------------------------- markets
    def _labor(self, Q, A, rdk_units, pb):
        c = self.cfg
        wk = self.preg[:, c.KWG]
        wm = self.preg[:, c.MWG]
        Dk_lines = (Q * A[:, :, c.KWG]).sum(1)
        Dm = (Q * A[:, :, c.MWG]).sum(1)
        Dk = Dk_lines + rdk_units
        # agents: owned by a region and carrying its agent technology; each owner's agents
        # work wherever in the world they earn most (spec 0005)
        R = c.R
        avail = self.agents * self.compute_fill
        cost_a = self.ca * self.pg[c.gi["compute"]] + self.ea * self.pg[c.gi["energy"]]   # per owner
        v = self.qa[:, None] * (c.prod_k * wk)[None, :]           # value of one agent: owner x work region
        per = self.qa[:, None] * c.prod_k[None, :] * K             # work units one agent does
        # Deployment ramps up with the margin over running cost (tasks and machines differ),
        # instead of switching every machine in a region on or off at once.
        ramp = c.tech["deploy_ramp"]
        s_a = np.clip((v / np.maximum(cost_a, 1e-12)[:, None] - 1) / ramp, 0.0, 1.0)
        lim = self.phi_a[:, None] * Dk[None, :] * s_a              # work an owner's agents may take in a region
        prof = v > cost_a[:, None]
        used = np.zeros(R)
        dep_oj = np.zeros((R, R))
        rem = avail.copy()
        marg = 0.0
        # Agents stay where they worked last week (spec 0008): each owner keeps all but
        # agent_move_per_week of its agents in a region, while they are profitable there and
        # the work is there. The rest are placed below, wherever they earn most.
        if self.dep_prev is not None:
            keep = 1.0 - c.tech["agent_move_per_week"]
            for o in range(R):
                for j in range(R):
                    if not prof[o, j] or self.dep_prev[o, j] <= 0 or rem[o] <= 0:
                        continue
                    room = max(lim[o, j] - used[j], 0.0)
                    take = min(self.dep_prev[o, j] * keep, room / per[o, j], rem[o])
                    dep_oj[o, j] += take
                    used[j] += take * per[o, j]
                    rem[o] -= take
        for idx in np.argsort(-(v - cost_a[:, None]).ravel(), kind="stable"):
            o, j = divmod(int(idx), R)
            if not prof[o, j]:
                break
            if rem[o] <= 0:
                continue
            room = max(lim[o, j] - used[j], 0.0)
            take = min(room / per[o, j], rem[o])
            dep_oj[o, j] += take
            used[j] += take * per[o, j]
            rem[o] -= take
            if rem[o] <= 1e-12 and take * per[o, j] < room - 1e-12 and marg == 0.0:
                marg = float(v[o, j])
        A_units = used
        dep = dep_oj.sum(0)
        agent_rev_owner = (dep_oj * per * wk[None, :]).sum(1)     # what each owner's agents earned
        # room for more agents: profitable work nobody does, minus idle agents
        work_avail = np.where(prof, lim, 0.0).max(0)
        unfilled = np.maximum(work_avail - used, 0).sum()
        room_ratio = unfilled / max(used.sum(), 1e-12) - rem.sum() / max(avail.sum(), 1e-12)
        best_v = np.where(prof, v, 0.0).max(1)
        # robots: regional
        avail_r = self.robots * self.compute_fill
        vr = self.qr * c.prod_m * wm
        cost_r = self.cr * self.pg[c.gi["compute"]] + self.er * pb[:, c.gi["energy"]] + self.mr * pb[:, c.gi["machines"]]
        capR = self.phi_r * Dm / (self.qr * c.prod_m * K)
        capR = capR * np.clip((vr / np.maximum(cost_r, 1e-12) - 1) / ramp, 0.0, 1.0)
        depR = np.minimum(avail_r, capR)
        R_units = depR * self.qr * c.prod_m * K
        room_r = np.where(vr > cost_r, (capR - avail_r) / np.maximum(avail_r, 1e-9), -1.0)
        rob_marg = vr * np.clip(room_r / 0.10, 0.0, 1.0)
        # humans fill the rest
        Wk, Wm = self.workers()
        Hk = Wk * c.prod_k * K
        Hm = Wm * c.prod_m * K
        empk = np.clip(Dk - A_units, 0, Hk)
        empm = np.clip(Dm - R_units, 0, Hm)
        fk = np.where(Dk > 0, (A_units + empk) / np.maximum(Dk, 1e-12), 1.0)
        fm = np.where(Dm > 0, (R_units + empm) / np.maximum(Dm, 1e-12), 1.0)
        return dict(Dk=Dk, Dk_lines=Dk_lines, Dm=Dm, A_units=A_units, R_units=R_units, Hk=Hk, Hm=Hm,
                    empk=empk, empm=empm, fk=np.minimum(fk, 1), fm=np.minimum(fm, 1),
                    agents_dep=dep, robots_dep=depR, agent_marg=marg, cost_a=cost_a,
                    agent_room=room_ratio, agent_best_v=best_v, agent_rev_owner=agent_rev_owner,
                    rob_marg=rob_marg, cost_r=cost_r, dep_oj=dep_oj)

    def _clear(self, Q, A, fixed, upkeep):
        """Match supply and demand. Producers and machine upkeep get their inputs first (Fin);
        households, government and investment share what is left (F). SR = share sold.
        Din (returned) includes the upkeep."""
        c = self.cfg
        Din = (Q[:, :, None] * A).sum(1)
        Din[:, c.is_labor] = 0
        Din = Din + upkeep
        D = fixed + Din
        S = np.zeros_like(D)
        for l in range(c.L):
            S[:, c.line_output[l]] += Q[:, l]
        F = np.ones_like(D)
        Fin = np.ones_like(D)
        SR = np.ones_like(D)
        g = c.is_global
        Dt, St, Dit = D[:, g].sum(0), S[:, g].sum(0), Din[:, g].sum(0)
        Fin[:, g] = np.where(Dit > 0, np.minimum(1, St / np.maximum(Dit, 1e-12)), 1)
        rest = np.maximum(St - Dit, 0)
        Ft = fixed[:, g].sum(0)
        F[:, g] = np.where(Ft > 0, np.minimum(1, rest / np.maximum(Ft, 1e-12)), 1)
        SR[:, g] = np.where(St > 0, np.minimum(1, Dt / np.maximum(St, 1e-12)), 1)
        rg = ~g & ~c.is_labor
        Fin[:, rg] = np.where(Din[:, rg] > 0, np.minimum(1, S[:, rg] / np.maximum(Din[:, rg], 1e-12)), 1)
        rest_r = np.maximum(S[:, rg] - Din[:, rg], 0)
        F[:, rg] = np.where(fixed[:, rg] > 0, np.minimum(1, rest_r / np.maximum(fixed[:, rg], 1e-12)), 1)
        SR[:, rg] = np.where(S[:, rg] > 0, np.minimum(1, D[:, rg] / np.maximum(S[:, rg], 1e-12)), 1)
        return D, Din, S, F, SR, Fin

    # ------------------------------------------------------------ calibration
    def _calibrate(self):
        c = self.cfg
        P = c.params
        R, G, L = c.R, c.G, c.L
        pol = self.levers.resolved()
        pb = np.ones((R, G))
        Wk, Wm = self.workers()
        Hk = Wk * c.prod_k * K
        Hm = Wm * c.prod_m * K
        A_units = self.agents * self.qa * c.prod_k * K
        R_units = self.robots * self.qr * c.prod_m * K
        hh = P["households"]
        ci = hh["owner_consumption"] + hh["owner_investment"]
        # Owner income is pinned to a share of wages (capital share of value added);
        # without this the calibration has a whole family of solutions.
        profit_target = P["production"]["owner_income_to_wages"] * (Hk + Hm)
        profit = profit_target.copy()
        gc, ge, gmach = c.gi["compute"], c.gi["energy"], c.gi["machines"]
        gcp, grb = c.gi["construction_points"], c.gi["robot_bodies"]
        x = np.zeros((R, L))
        lam = np.ones(R)
        glob_lines = [l for l in range(L) if c.is_global[c.line_output[l]]]
        for it in range(600):
            share = c.prod_share * lam[None, :]
            share /= np.maximum(share.sum(1, keepdims=True), 1e-12)
            A = self._coefs()
            # incomes
            aw = (Hk + Hm) / ((Wk + Wm) * K)
            t_k, t_m, t_c = pol["income_tax.knowledge_workers"], pol["income_tax.manual_workers"], pol["income_tax.capitalists"]
            U = self.unemployed_workers()
            ben_p = pol["unemployment_benefit"][:, None] * aw[:, None] * U * K
            ben = ben_p.sum(1)
            net = np.zeros((R, NP))
            net[:, KW] = Hk * (1 - t_k) + ben_p[:, KW]
            net[:, MW] = Hm * (1 - t_m) + ben_p[:, MW]
            net[:, CAP] = profit_target * (1 - t_c)
            rev = Hk * t_k + Hm * t_m + t_c * profit_target
            budget = net.copy()
            budget[:, CAP] = np.maximum(net[:, CAP], 0) * hh["owner_consumption"] / ci
            invest = np.maximum(net[:, CAP], 0) * hh["owner_investment"] / ci
            # government (before households: its services are delivered to people)
            rd_g = pol["rd_funding"] * rev
            pub = pol["public_spending"] * np.maximum(rev - ben - rd_g, 0)
            prov = self._provision_pp(0.6 * pub, 0.4 * pub)
            q, _, _ = self._consume(budget, pb, prov)
            f = q.sum(1)
            f[:, c.gi["services"]] += 0.6 * pub
            f[:, c.gi["health_care"]] += 0.4 * pub
            rd = invest * P["investment"]["rd_share"] + pol["rd_funding"] * rev
            rest = invest * (1 - P["investment"]["rd_share"])
            rob_rep = self.robots * c.tech["robots"]["retire_rate"] * self.body_cost * K
            f[:, grb] += rob_rep
            f[:, gcp] += np.maximum(rest - rob_rep, 0)
            kshare = P["investment"]["rd_knowledge_share"]
            rdk = rd * kshare
            f[:, gc] += rd * (1 - kshare)
            # upkeep of automated pops
            f[:, gc] += (self.agents * self.ca + self.robots * self.cr) * K
            f[:, ge] += (self.agents * self.ea + self.robots * self.er) * K
            f[:, gmach] += self.robots * self.mr * K
            # gross output (one producing line per good)
            for _ in range(100):
                dem = f + np.einsum("rl,rlg->rg", x, A * (~c.is_labor))
                xn = np.zeros_like(x)
                for l in range(L):
                    g = c.line_output[l]
                    if c.is_global[g]:
                        xn[:, l] = dem[:, g].sum() * share[g]
                    else:
                        xn[:, l] = dem[:, g]
                if np.abs(xn - x).max() < 1e-9:
                    x = xn
                    break
                x = xn
            Dk_lines = (x * A[:, :, c.KWG]).sum(1)
            Dm_lines = (x * A[:, :, c.MWG]).sum(1)
            if it > 0:
                capA = self.phi_a * (Dk_lines + rdk) / (self.qa * c.prod_k * K)
                dep = np.zeros(R)
                rem = self.agents.sum()
                for j in np.argsort(-c.prod_k, kind="stable"):
                    dep[j] = min(capA[j], rem)
                    rem -= dep[j]
                A_units = dep * self.qa * c.prod_k * K
            # balance trade: regions produce about as much global goods as they buy
            prod_g = x[:, glob_lines].sum(1)
            dem_g = dem[:, c.is_global].sum(1)
            lam = np.clip(lam * np.clip((dem_g / np.maximum(prod_g, 1e-9)) ** 0.3, 0.9, 1.1), 0.05, 20)
            target_k = np.maximum(Hk + A_units - rdk, 1e-6)
            target_m = np.maximum(Hm + R_units, 1e-6)
            rk = np.clip(np.sqrt(target_k / np.maximum(Dk_lines, 1e-9)), 0.8, 1.25)
            rm = np.clip(np.sqrt(target_m / np.maximum(Dm_lines, 1e-9)), 0.8, 1.25)
            self.sigma_k = np.clip(self.sigma_k * rk, 0.2, 5)
            self.sigma_m = np.clip(self.sigma_m * rm, 0.2, 5)
            nonlab_cost = (x[:, :, None] * A * (~c.is_labor)).sum((1, 2))
            upkeep = (self.agents * (self.ca + self.ea) + self.robots * (self.cr + self.er + self.mr)) * K
            new_profit = x.sum(1) - nonlab_cost - Dk_lines - Dm_lines + A_units + R_units - upkeep
            if (abs(rk - 1).max() < 1e-6 and abs(rm - 1).max() < 1e-6
                    and np.abs(dem_g / np.maximum(prod_g, 1e-9) - 1).max() < 1e-4):
                profit = new_profit
                break
            profit = new_profit
        self.calibration_iterations = it + 1
        self.trade_lambda = lam
        u0 = P["production"]["calibration_utilization"]
        for b in range(c.B):
            ls = [l for l in range(L) if c.line_building[l] == b]
            tot = x[:, ls].sum(1)
            self.cap[:, b] = tot / u0
            for l in ls:
                self.mix[:, l] = np.where(tot > 0, x[:, l] / np.maximum(tot, 1e-12), 1.0 / len(ls))
        self.util[:] = u0
        # steady-state balances and smoothed incomes
        sav = hh["savings"]
        s = np.array([0.0, sav["knowledge_workers"], sav["manual_workers"]])
        net[:, CAP] = profit - t_c * np.maximum(profit, 0)
        self.inc_s = net.copy()
        self.M_pop = np.where(s[None, :] > 0, s[None, :] * net / hh["dissave_rate"], 0.0)
        self.M_pop[:, CAP] = 0
        self.M_cap = np.maximum(net[:, CAP], 0) * (1 - ci) / hh["owner_balance_draw"]
        self.gov_rev_s = rev.copy()
        self.transfers_s = ben.copy()
        self.avg_wage = aw.copy()
        self.calib_profit = profit
        self.prov_pp = prov
        self.rob_marg = self.qr * c.prod_m * 1.0

    def _provision_pp(self, services, health_care):
        """Public services and health care delivered (bn units / week, per region) -> units per person."""
        c = self.cfg
        prov = np.zeros((c.R, c.G))
        per = 1 / np.maximum(self.N.sum(1) * K, 1e-12)
        prov[:, c.gi["services"]] = services * per
        prov[:, c.gi["health_care"]] = health_care * per
        return prov

    def _mark_start(self):
        c = self.cfg
        self.wage0_k = self.preg[:, c.KWG].copy()
        self.wage0_m = self.preg[:, c.MWG].copy()
        self.avg_wage0 = self.avg_wage.copy()      # credits per worker per week in 2026
        self.money0 = self.total_money()
        # Public spending from 2026 on: a share of all revenue, 1 = each region's 2026 share (spec 0003)
        rd = self.levers.resolved()["rd_funding"] * self.gov_rev_s
        self.pub_share0 = np.maximum(self.gov_rev_s - self.transfers_s - rd, 0) / np.maximum(self.gov_rev_s, 1e-12)

    def total_money(self) -> float:
        return float(self.M_pop.sum() + self.M_cap.sum() + self.M_gov.sum() + self.transport_loss)

    # ------------------------------------------------------------------- tick
    def apply_changes(self, changes):
        for ch in changes:
            if isinstance(ch, dict):
                ch = LeverChange.from_dict(ch)
            self.levers.apply(ch)
            self.action_log.append({"tick": self.tick, **ch.to_dict()})

    def step(self, changes=()):
        c = self.cfg
        P = c.params
        R, G, L = c.R, c.G, c.L
        frozen = self.tick < 0
        # 1 actions
        if changes:
            self.apply_changes(changes)
        pol = self.levers.resolved()
        # 2 technology
        if not frozen and self.rd_units_last.sum() > 0:
            if self.rd0 is None:        # the 2026 leader advances at the old world speed
                lead = int(np.argmax(self.rd_units_last.sum(1)))
                self.rd0 = self.rd_units_last[lead].copy()
            spill = 1 - (1 - c.tech["spillover_per_year"]) ** (1 / 52)
            for j, (k, t) in enumerate(c.tech["tracks"].items()):
                T = self.T[k]
                ratio = np.maximum(self.rd_units_last[:, j], 0) / max(self.rd0[j], 1e-12)
                dT = t["rate"] * ratio ** t["alpha"] * T ** t["beta"] * np.maximum(0.0, 1 - T / t["t_max"])
                self.T[k] = T + dT + spill * (T.max() - T)
        self._auto_params()
        A = self._coefs()
        pb = self._buyer_prices()
        ps = self._seller_prices()
        # 3 owner decisions -------------------------------------------------
        unit_cost = (A * pb[:, None, :]).sum(-1)
        out_price = ps[:, c.line_output]
        margin = out_price - unit_cost
        mrel = margin / np.maximum(out_price, 1e-12)
        sell_out = self.sell_last[:, c.line_output]
        pp = P["production"]
        if self.mrel0 is None:          # "normal" margin of each line = margin at calibration
            self.mrel0 = mrel.copy()
            self.mix0 = self.mix.copy()
        # supply curve: produce more when the margin is above normal, less when below
        u0 = pp["calibration_utilization"]
        target = np.clip(u0 + pp["supply_slope"] * (mrel - self.mrel0), 0.02, 1.0)
        self.util = np.clip(self.util + pp["util_lambda"] * (target - self.util), 0.01, 1.0)
        for b in range(c.B):
            ls = [l for l in range(L) if c.line_building[l] == b]
            if len(ls) < 2:
                continue
            # Margin above / below normal, plus a pull towards outputs that other
            # producers are short of (e.g. machines), before their price catches up.
            short = 1 - self.fin_last[:, c.line_output[ls]]
            score = np.clip((mrel[:, ls] - self.mrel0[:, ls]) / pp["mix_sigma"] + pp["shortage_weight"] * short, -5, 5)
            tgt = np.maximum(self.mix0[:, ls], 0.01) * np.exp(score)
            tgt /= tgt.sum(1, keepdims=True)
            self.mix[:, ls] += pp["mix_lambda"] * (tgt - self.mix[:, ls])
        if not frozen:
            # Owners add agents while there is profitable work for them, slowing
            # down as the agent count approaches the work available.
            ga = c.tech["agents"]["growth_max"]
            cost_a = self.ca * self.pg[c.gi["compute"]] + self.ea * self.pg[c.gi["energy"]]
            m = np.clip((self.agent_best_v - cost_a) / np.maximum(cost_a, 1e-12), 0.0, 1.0)
            room = float(self.agent_room)       # unfilled profitable work vs work done, minus idle agents
            if room > 0:
                g = ga * m * min(1.0, room / 0.10)
            else:
                g = np.full(R, max(-0.01, 0.1 * room))
            self.agents = np.maximum(self.agents * (1 + g), 1e-3)
        # budgets
        hh = P["households"]
        sav = hh["savings"]
        s = np.array([0.0, sav["knowledge_workers"], sav["manual_workers"]])
        budget = (1 - s[None, :]) * self.inc_s + hh["dissave_rate"] * np.maximum(self.M_pop, 0)
        inc_cap = np.maximum(self.inc_s[:, CAP], 0)
        draw = hh["owner_balance_draw"] * np.maximum(self.M_cap, 0)
        ci = hh["owner_consumption"] + hh["owner_investment"]
        budget[:, CAP] = hh["owner_consumption"] * inc_cap + draw * hh["owner_consumption"] / ci
        invest = hh["owner_investment"] * inc_cap + draw * hh["owner_investment"] / ci
        # investment plan
        ip = P["investment"]
        # Research follows the bills it could cut (spec 0005): knowledge work -> agent research,
        # manual work -> robot research, goods inputs -> production research.
        base = self._rd_base()
        if self.pub_share0 is not None and self.bill_s is not None:
            if self.rd_budget0 is None:         # 2026 frame: today's budget and split
                self.rd_budget0 = invest * ip["rd_share"]
                self.bill0 = self.bill_s.copy()
            pull = base[None, :] * self.bill_s / np.maximum(self.bill0, 1e-12)
            # ... and at least the 2026 share of investment, so it also grows with profits (spec 0006)
            rd_cap = np.maximum(self.rd_budget0 * pull.sum(1), ip["rd_share"] * invest)
            rd_cap = np.clip(rd_cap, ip["rd_min"] * invest, ip["rd_max"] * invest)
            self.rd_split = pull / np.maximum(pull.sum(1, keepdims=True), 1e-12)
        else:
            rd_cap = invest * ip["rd_share"]
        rest = invest - rd_cap
        cp_val = np.zeros((R, c.B))
        rb_val = np.zeros(R)
        gcp, grb = c.gi["construction_points"], c.gi["robot_bodies"]
        # Investment goes to each option in proportion to its existing capital,
        # tilted towards options with a better annual return than average.
        roi = np.full((R, c.B + 1), np.nan)
        kval = np.zeros((R, c.B + 1))
        for b in range(c.B):
            ls = [l for l in range(L) if c.line_building[l] == b]
            best = (margin[:, ls] * sell_out[:, ls] ** 2).max(1)
            roi[:, b] = best * 52 / (c.build_cost[b] * pb[:, gcp])
            kval[:, b] = self.cap[:, b] * c.build_cost[b]
        cost_r = self.cr * self.pg[c.gi["compute"]] + self.er * pb[:, c.gi["energy"]] + self.mr * pb[:, c.gi["machines"]]
        if not frozen:
            roi[:, c.B] = (self.rob_marg - cost_r) * 52 / (self.body_cost * pb[:, grb])
            # robots: capital at least a small seed so a new technology can take off
            kval[:, c.B] = np.maximum(self.robots * self.body_cost * K, ip["seed_capital"] * kval[:, : c.B].sum(1))
        if self.roi0 is None:           # "normal" return of each option = return at calibration
            self.roi0 = roi.copy()
            bk = kval[:, : c.B]
            self.roi0[:, c.B] = (roi[:, : c.B] * bk).sum(1) / np.maximum(bk.sum(1), 1e-12)
        if self.roi_s is None:
            self.roi_s = roi.copy()
        self.roi_s = np.where(np.isfinite(roi) & np.isfinite(self.roi_s), self.roi_s + ip["roi_smoothing"] * (roi - self.roi_s), roi)
        roi = self.roi_s
        self.roi = roi
        for r in range(R):
            ok = np.isfinite(roi[r]) & (kval[r] > 0)
            tilt = np.clip((roi[r] - self.roi0[r]) / ip["roi_sigma"], -ip["max_tilt"], ip["max_tilt"])
            w = np.where(ok, kval[r] * np.exp(np.nan_to_num(tilt)), 0.0)
            w /= w.sum()
            spend = rest[r]
            if frozen:   # settle-in: only replace retiring robots, the robot count stays fixed
                rb_val[r] = min(spend, self.robots[r] * c.tech["robots"]["retire_rate"] * self.body_cost[r] * K * pb[r, grb])
                cp_val[r] = (spend - rb_val[r]) * w[: c.B] / max(w[: c.B].sum(), 1e-12)
                continue
            cp_val[r] = spend * w[: c.B]
            rb_val[r] = spend * w[c.B]
        # government plan
        rd_gov = pol["rd_funding"] * np.maximum(self.gov_rev_s, 0)
        if self.pub_share0 is None:     # settle-in: balanced budget after transfers
            pub = pol["public_spending"] * np.maximum(self.gov_rev_s - self.transfers_s - rd_gov, 0)
        else:                           # from 2026: a share of all revenue (spec 0003)
            pub = pol["public_spending"] * self.pub_share0 * np.maximum(self.gov_rev_s, 0)
        rd_val = rd_cap + rd_gov
        kshare = ip["rd_knowledge_share"]
        rdk_units = rd_val * kshare / self.preg[:, c.KWG]
        # fixed (non-production) demand
        qc, tiers, qprov = self._consume(budget, pb, self.prov_pp)
        fixed = qc.sum(1)
        gs, gh = c.gi["services"], c.gi["health_care"]
        gc, ge, gm = c.gi["compute"], c.gi["energy"], c.gi["machines"]
        q_pub = np.zeros((R, G))
        q_pub[:, gs] = 0.6 * pub / pb[:, gs]
        q_pub[:, gh] = 0.4 * pub / pb[:, gh]
        q_inv = np.zeros((R, G))
        q_inv[:, gcp] = cp_val.sum(1) / pb[:, gcp]
        q_inv[:, grb] = rb_val / pb[:, grb]
        q_rd = np.zeros((R, G))
        q_rd[:, gc] = rd_val * (1 - kshare) / pb[:, gc]
        q_up = np.zeros((R, G))
        q_up[:, gc] = (self.agents * self.ca + self.robots * self.cr) * K
        q_up[:, ge] = (self.agents * self.ea + self.robots * self.er) * K
        q_up[:, gm] = self.robots * self.mr * K
        fixed = fixed + q_pub + q_inv + q_rd    # machine upkeep (q_up) is served with producers
        # 4/5 labor, goods, production (a few passes so input shortages limit output)
        Q0 = self.cap[:, c.line_building] * self.util * self.mix
        Q = Q0
        need = A > 0
        # The scarcest input limits output. Goods: limit from the latest pass. Labor: its supply
        # is fixed this week, so keep the tightest labor limit seen (otherwise output flips
        # between the plan and near zero when workers are short).
        lab_lim = np.ones_like(Q0)
        for _ in range(3):
            lab = self._labor(Q, A, rdk_units, pb)
            D, Din, S, F, SR, Fin = self._clear(Q, A, fixed, q_up)
            Fg = np.where(c.is_labor[None, :], 1.0, Fin)
            Fl = np.ones_like(F)
            Fl[:, c.KWG] = lab["fk"]
            Fl[:, c.MWG] = lab["fm"]
            lim_g = np.where(need, Fg[:, None, :], 1.0).min(-1)
            fl = np.where(need, Fl[:, None, :], 1.0).min(-1)
            lab_lim = np.minimum(lab_lim, np.where(fl < 1, fl * Q / np.maximum(Q0, 1e-15), 1.0))
            Q = Q0 * np.minimum(lim_g, lab_lim)
        # labor wanted if only goods (not workers) limited output: sets vacancies
        lab_plan = self._labor(Q0 * lim_g, A, rdk_units, pb)
        lab = self._labor(Q, A, rdk_units, pb)
        self.dep_prev = lab["dep_oj"]
        D, Din, S, F, SR, Fin = self._clear(Q, A, fixed, q_up)
        fk, fm = lab["fk"], lab["fm"]
        wk, wm = self.preg[:, c.KWG], self.preg[:, c.MWG]
        # 7 money flows ---------------------------------------------------
        nonlab = ~c.is_labor
        spend_goods = lambda q: (q * F * pb)[:, nonlab].sum(1)
        line_rev = (S * SR * ps)[:, nonlab].sum(1)
        line_inputs = ((Din - q_up) * Fin * pb)[:, nonlab].sum(1)
        line_labor = lab["Dk_lines"] * fk * wk + lab["Dm"] * fm * wm
        agent_rev = lab["agent_rev_owner"]
        robot_rev = lab["R_units"] * wm
        tax_auto = pol["automation_tax.agents"] * agent_rev + pol["automation_tax.robots"] * robot_rev
        upkeep = (q_up * Fin * pb)[:, nonlab].sum(1)
        # import surcharges are earned by the importing region's owners (logistics)
        gl = c.is_global
        logistics = ((Din * Fin + (D - Din) * F)[:, gl] * self.pg[gl] * self.sur[:, gl]).sum(1)
        op = line_rev - line_inputs - line_labor + agent_rev + robot_rev - tax_auto - upkeep + logistics
        tax_cap = pol["income_tax.capitalists"] * np.maximum(op, 0)
        net_cap = op - tax_cap
        cons = np.stack([spend_goods(qc[:, k]) for k in range(NP)], 1)
        inv_spent_cp = q_inv[:, gcp] * F[:, gcp] * pb[:, gcp]
        inv_spent_rb = q_inv[:, grb] * F[:, grb] * pb[:, grb]
        rd_k_spent = rdk_units * fk * wk
        rd_c_spent = q_rd[:, gc] * F[:, gc] * pb[:, gc]
        rd_spent = rd_k_spent + rd_c_spent
        cap_share_rd = np.where(rd_val > 0, rd_cap / np.maximum(rd_val, 1e-12), 0)
        rd_spent_cap = rd_spent * cap_share_rd
        rd_spent_gov = rd_spent - rd_spent_cap
        pub_spent = spend_goods(q_pub)
        gross_k = lab["empk"] * wk
        gross_m = lab["empm"] * wm
        tax_k = pol["income_tax.knowledge_workers"] * gross_k
        tax_m = pol["income_tax.manual_workers"] * gross_m
        part = c.participation
        # benefits go to working-age people without a job; they stay in their pop
        ben_p = pol["unemployment_benefit"][:, None] * self.avg_wage[:, None] * self.unemployed_workers() * K
        ben = ben_p.sum(1)
        ubi_pp = pol["basic_income"] * self.avg_wage * part * K
        ubi = ubi_pp[:, None] * self.N[:, [KW, MW]]
        net = np.zeros((R, NP))
        net[:, CAP] = net_cap
        net[:, KW] = gross_k - tax_k + ben_p[:, KW] + ubi[:, 0]
        net[:, MW] = gross_m - tax_m + ben_p[:, MW] + ubi[:, 1]
        self.M_pop[:, KW] += net[:, KW] - cons[:, KW]
        self.M_pop[:, MW] += net[:, MW] - cons[:, MW]
        self.M_cap += net_cap - cons[:, CAP] - inv_spent_cp - inv_spent_rb - rd_spent_cap
        gov_rev = tax_k + tax_m + tax_cap + tax_auto
        transfers = ben + ubi.sum(1)
        gov_spend = transfers + rd_spent_gov + pub_spent
        self.M_gov += gov_rev - gov_spend
        g = c.is_global
        # smoothed incomes
        a = hh["income_smoothing"]
        self.inc_s += a * (net - self.inc_s)
        self.gov_rev_s += a * (gov_rev - self.gov_rev_s)
        self.transfers_s += a * (transfers - self.transfers_s)
        emp_workers = lab["empk"] / (c.prod_k * K) + lab["empm"] / (c.prod_m * K)
        self.avg_wage = np.where(emp_workers > 0, (gross_k + gross_m) / np.maximum(emp_workers * K, 1e-12), self.avg_wage)
        # R&D units (for next tick's tech progress)
        rd_units = rdk_units * fk + q_rd[:, gc] * F[:, gc]
        self.rd_units_last = rd_units[:, None] * self.rd_split
        # bills research could cut, at planned output (smoothed)
        bill = np.stack([lab_plan["Dk_lines"] * wk, lab_plan["Dm"] * wm,
                         ((Din - q_up) * pb)[:, nonlab].sum(1)], 1)
        if self.bill_s is None:
            self.bill_s = bill
        else:
            self.bill_s = self.bill_s + ip["rd_bill_smoothing"] * (bill - self.bill_s)
        # 5b prices -----------------------------------------------------------
        pr_ = P["prices"]
        Dt, St = D[:, g].sum(0), S[:, g].sum(0)
        ex = np.clip((Dt - St) / np.maximum(St, 1e-9), -pr_["clip"], pr_["clip"])
        self.pg[g] = np.maximum(self.pg[g] * (1 + pr_["eta"] * ex), pr_["min_price"])
        rg = ~g & ~c.is_labor
        exr = np.clip((D[:, rg] - S[:, rg]) / np.maximum(S[:, rg], 1e-9), -pr_["clip"], pr_["clip"])
        self.preg[:, rg] = np.maximum(self.preg[:, rg] * (1 + pr_["eta"] * exr), pr_["min_price"])
        wp = P["wages"]
        # Wage competition: jobless workers above the region's normal (2026) unemployment
        # rate also offer their labor, so mass unemployment pushes wages down.
        U = self.unemployed_workers()
        lf = self.N * part[:, None]
        excess = np.maximum(U - c.unemployed_share[:, None] * lf, 0) * wp["unemployed_pressure"]
        sk = lab["Hk"] + lab["A_units"] + excess[:, KW] * c.prod_k * K
        sm = lab["Hm"] + lab["R_units"] + excess[:, MW] * c.prod_m * K
        # demand is the planned work, so a shortage that cut output still raises wages (spec 0004)
        exk = np.clip((lab_plan["Dk"] - sk) / np.maximum(sk, 1e-9), -wp["clip"], wp["clip"])
        exm = np.clip((lab_plan["Dm"] - sm) / np.maximum(sm, 1e-9), -wp["clip"], wp["clip"])
        self.preg[:, c.KWG] = np.maximum(wk * (1 + wp["eta"] * exk), pr_["min_price"])
        self.preg[:, c.MWG] = np.maximum(wm * (1 + wp["eta"] * exm), pr_["min_price"])
        if hasattr(self, "avg_wage0"):   # minimum wage (not during the settle-in before 2026)
            floor = pol["minimum_wage"] * self.avg_wage0
            self.preg[:, c.KWG] = np.maximum(self.preg[:, c.KWG], floor / c.prod_k)
            self.preg[:, c.MWG] = np.maximum(self.preg[:, c.MWG], floor / c.prod_m)
        # 6 import surcharge
        for gi in np.nonzero(g)[0]:
            Sg = S[:, gi]
            for r in range(R):
                others = np.arange(R) != r
                so = Sg[others].sum()
                dbar = (c.dist[r, others] * Sg[others]).sum() / so if so > 0 else 0.0
                imp = max(0.0, 1 - Sg[r] / D[r, gi]) if D[r, gi] > 0 else 0.0
                self.sur[r, gi] = pr_["transport_tau"] * imp * dbar
        self.sell_last = SR
        self.fill_last = F
        self.compute_fill = float(Fin[0, gc])
        self.fin_last = Fin
        got = q_pub * F
        self.prov_pp = self._provision_pp(got[:, gs], got[:, gh])
        self.agent_marg = lab["agent_marg"]
        # Machine building follows the work owners planned, not the work a shortage let them
        # do (otherwise a shortage looks like no need for more machines; spec 0004).
        self.agent_room = lab_plan["agent_room"]
        self.agent_best_v = lab_plan["agent_best_v"]
        self.rob_marg = lab_plan["rob_marg"]
        # 8 pops adapt ----------------------------------------------------------
        lp = P["labor"]
        sub = pol["retraining_subsidy"]
        boost = 1 + lp["retrain_subsidy_boost"] * sub
        # employment adjusts towards the jobs left for humans; people keep their pop
        emp_k_p = lab["empk"] / (c.prod_k * K * part)
        emp_m_p = lab["empm"] / (c.prod_m * K * part)
        lay_k = lp["layoff_rate"] * np.maximum(self.emp[:, KW] - emp_k_p, 0)
        lay_m = lp["layoff_rate"] * np.maximum(self.emp[:, MW] - emp_m_p, 0)
        vac_k = np.maximum((lab_plan["Dk"] - lab_plan["A_units"]) / (c.prod_k * K * part) - self.emp[:, KW], 0)
        vac_m = np.maximum((lab_plan["Dm"] - lab_plan["R_units"]) / (c.prod_m * K * part) - self.emp[:, MW], 0)
        un_k = np.maximum(self.N[:, KW] - self.emp[:, KW], 0)
        un_m = np.maximum(self.N[:, MW] - self.emp[:, MW], 0)
        hire_k = lp["rehire_rate"] * np.minimum(vac_k, un_k)
        hire_m = lp["rehire_rate"] * np.minimum(vac_m, un_m)
        # retraining: jobless people switch pop when the other kind of work has vacancies
        rt_k = lp["retrain_to_knowledge"] * boost * np.minimum(np.maximum(vac_k - hire_k, 0), un_m)
        rt_m = lp["retrain_to_manual"] * boost * np.minimum(np.maximum(vac_m - hire_m, 0), un_k)
        mv_k = np.where(self.N[:, MW] > 0, rt_k / np.maximum(self.N[:, MW], 1e-12), 0) * self.M_pop[:, MW]
        mv_m = np.where(self.N[:, KW] > 0, rt_m / np.maximum(self.N[:, KW], 1e-12), 0) * self.M_pop[:, KW]
        self.M_pop[:, KW] += mv_k - mv_m
        self.M_pop[:, MW] += mv_m - mv_k
        self.N[:, KW] += rt_k - rt_m
        self.N[:, MW] += rt_m - rt_k
        self.emp[:, KW] += hire_k + rt_k - lay_k
        self.emp[:, MW] += hire_m + rt_m - lay_m
        self.emp = np.clip(self.emp, 0, self.N)
        # wellbeing
        wb = c.wb_weights
        fill_basic = np.array([(c.need_basic * F[r] * pb[r]).sum() / max((c.need_basic * pb[r]).sum(), 1e-12) for r in range(R)])
        fill_every = np.array([(c.need_everyday * F[r] * pb[r]).sum() / max((c.need_everyday * pb[r]).sum(), 1e-12) for r in range(R)])
        wb_t = (wb["basic"] * tiers[:, :, 0] * fill_basic[:, None] + wb["everyday"] * tiers[:, :, 1] * fill_every[:, None]
                + wb["luxury"] * tiers[:, :, 2])
        self.wellbeing += hh["wellbeing_smoothing"] * (wb_t - self.wellbeing)
        # 9 construction, robots, depreciation --------------------------------
        cp_got = cp_val / pb[:, [gcp]] * F[:, [gcp]]
        self.cap += cp_got / c.build_cost[None, :]
        self.cap *= 1 - c.depreciation[None, :]
        if not frozen:
            new_rob = (rb_val / pb[:, grb] * F[:, grb]) / (self.body_cost * K)
            self.robots = self.robots * (1 - c.tech["robots"]["retire_rate"]) + new_rob
        # 10 indicators and events -------------------------------------------
        self.last = {k: v for k, v in locals().items() if k in ("lab", "lab_plan", "D", "S", "F", "Fin", "Din", "SR", "Q", "Q0", "mrel", "budget", "invest", "cons", "inv_spent_cp", "inv_spent_rb", "rd_spent_cap", "net_cap", "rd_cap", "cp_val", "rb_val", "q_pub", "q_inv", "q_rd", "q_up", "rdk_units", "line_rev", "line_inputs", "line_labor", "agent_rev", "robot_rev", "upkeep", "logistics", "op",
                                                                     "qc", "qprov", "tiers", "fill_basic", "fill_every", "pb", "net", "gross_k", "gross_m", "tax_k", "tax_m", "tax_cap", "tax_auto", "ben", "ben_p", "ubi")}
        if self.tick >= 0:
            self._record(locals())
        elif self.tick == -1:
            self._start_locals = locals()
        self.tick += 1

    # ------------------------------------------------------------ indicators
    def _record(self, v, provisional=False):
        c = self.cfg
        R = c.R
        h = self.history
        if self.provisional:          # the first real week replaces the provisional week 0
            for series in h.values():
                series.pop()
        self.provisional = provisional

        def put(name, arr_r, world=None):
            arr_r = np.asarray(arr_r, float)
            if world is None:
                world = arr_r.sum()
            h[name].append(np.append(arr_r, world))

        pop = self.N.sum(1)
        part = c.participation
        humans_w = (self.N[:, KW] + self.N[:, MW]) * part
        lab = v["lab"]
        put("agents", self.agents)
        put("robots", self.robots)
        put("agents_deployed", lab["agents_dep"])
        put("robots_deployed", lab["robots_dep"])
        put("human_workforce", humans_w)
        put("agent_work_share", lab["A_units"] / np.maximum(lab["Dk"], 1e-12), lab["A_units"].sum() / max(lab["Dk"].sum(), 1e-12))
        put("robot_work_share", lab["R_units"] / np.maximum(lab["Dm"], 1e-12), lab["R_units"].sum() / max(lab["Dm"].sum(), 1e-12))
        # share of the planned work that got done (below 1: a labor shortage limits output)
        plan = v["lab_plan"]
        for kind, done, want in (("knowledge", lab["A_units"] + lab["empk"], plan["Dk"]),
                                 ("manual", lab["R_units"] + lab["empm"], plan["Dm"])):
            put(f"labor_fill.{kind}", np.where(want > 0, np.minimum(done / np.maximum(want, 1e-12), 1), 1.0),
                min(done.sum() / max(want.sum(), 1e-12), 1.0))
        auto = self.agents + self.robots
        put("automated_share", auto / humans_w, auto.sum() / humans_w.sum())
        lf = self.N[:, KW] + self.N[:, MW]
        unemp = lf - self.emp[:, KW] - self.emp[:, MW]
        put("unemployment_rate", unemp / lf, unemp.sum() / lf.sum())
        put("knowledge_workers", self.N[:, KW])
        put("manual_workers", self.N[:, MW])
        put("unemployed", unemp)
        for k, name in ((KW, "knowledge_workers"), (MW, "manual_workers")):
            put(f"employment_rate.{name}", self.emp[:, k] / np.maximum(self.N[:, k], 1e-12),
                self.emp[:, k].sum() / max(self.N[:, k].sum(), 1e-12))
        cons, pub_spent = v["cons"], v["pub_spent"]
        gdp = cons.sum(1) + pub_spent + v["inv_spent_cp"] + v["inv_spent_rb"] + v["rd_spent"]
        put("gdp", gdp)
        put("gdp_per_capita", gdp / (pop * K), gdp.sum() / (pop.sum() * K))
        # Real output: one unit of every good (and of work) is worth 1 credit at 2026 prices,
        # so final goods actually delivered, counted in units, are GDP at 2026 prices.
        F, nonlab = v["F"], ~c.is_labor
        real_cons = (v["qc"].sum(1) * F)[:, nonlab].sum(1)
        real_other = ((v["q_pub"] + v["q_inv"] + v["q_rd"]) * F)[:, nonlab].sum(1) + v["rdk_units"] * v["lab"]["fk"]
        put("real_gdp", real_cons + real_other)
        put("real_consumption", real_cons)
        wk, wm = v["wk"], v["wm"]
        wages_k = wk * c.prod_k
        wages_m = wm * c.prod_m
        Wk, Wm = self.workers()
        put("wage_knowledge", wages_k, (wages_k * Wk).sum() / max(Wk.sum(), 1e-12))
        put("wage_manual", wages_m, (wages_m * Wm).sum() / max(Wm.sum(), 1e-12))
        ik = wk / self.wage0_k
        im = wm / self.wage0_m
        put("knowledge_wage_index", ik, (ik * Wk).sum() / max(Wk.sum(), 1e-12))
        put("manual_wage_index", im, (im * Wm).sum() / max(Wm.sum(), 1e-12))
        labor_inc = v["gross_k"] + v["gross_m"]
        cap_inc = np.maximum(v["op"], 0)
        put("labor_income", labor_inc)
        put("capital_income", cap_inc)
        put("automation_income", v["agent_rev"] + v["robot_rev"])
        put("wage_share", labor_inc / np.maximum(labor_inc + cap_inc, 1e-12),
            labor_inc.sum() / max((labor_inc + cap_inc).sum(), 1e-12))
        net = v["net"]
        netp = np.maximum(net, 0)
        put("owner_income_share", netp[:, CAP] / np.maximum(netp.sum(1), 1e-12), netp[:, CAP].sum() / max(netp.sum(), 1e-12))
        # Gini over pop groups (per-capita net income, person weighted), per region and world
        def gini(inc, w):
            o = np.argsort(inc)
            inc, w = inc[o], w[o]
            if w.sum() <= 0 or (inc * w).sum() <= 0:
                return 0.0
            cw = np.cumsum(w) / w.sum()
            ci = np.cumsum(inc * w) / (inc * w).sum()
            prev_w = np.concatenate([[0], cw[:-1]])
            prev_i = np.concatenate([[0], ci[:-1]])
            return float(1 - ((cw - prev_w) * (ci + prev_i)).sum())
        pc = netp / np.maximum(self.N, 1e-9)
        g_r = [gini(pc[r], self.N[r]) for r in range(R)]
        put("gini", g_r, gini(pc.ravel(), self.N.ravel()))
        for k, name in enumerate(POP_TYPES):
            put(f"income_per_person.{name}", pc[:, k] / K, (netp[:, k].sum() / max(self.N[:, k].sum(), 1e-9)) / K)
            put(f"wellbeing.{name}", self.wellbeing[:, k], (self.wellbeing[:, k] * self.N[:, k]).sum() / self.N[:, k].sum())
        wb_avg = (self.wellbeing * self.N).sum(1) / pop
        put("wellbeing", wb_avg, (self.wellbeing * self.N).sum() / pop.sum())
        self.wb_slow += 0.01 * (wb_avg - self.wb_slow)
        disc = np.clip((0.8 - wb_avg) / 0.8 + 3 * np.maximum(self.wb_slow - wb_avg, 0), 0, 1)
        put("discontent", disc, (disc * pop).sum() / pop.sum())
        put("gov_revenue", v["gov_rev"])
        put("gov_spending", v["gov_spend"])
        put("gov_transfers", v["transfers"])
        put("gov_balance", v["gov_rev"] - v["gov_spend"])
        # public services people received (spec 0003), and their share of basic + everyday needs
        prov_val = (v["qprov"] * v["pb"][:, None, :]).sum((1, 2))
        need = (c.need_basic + c.need_everyday)[None, None, :] * self.N[:, :, None] * c.living_standard[:, None, None] \
            * c.class_mult[None, :, None] * K
        need_val = (need * v["pb"][:, None, :]).sum((1, 2))
        put("public_provision_per_person", prov_val / (pop * K), prov_val.sum() / (pop.sum() * K))
        put("public_share_of_needs", prov_val / np.maximum(need_val, 1e-12), prov_val.sum() / max(need_val.sum(), 1e-12))
        debt = np.maximum(-self.M_gov, 0)
        put("gov_debt", debt)
        put("debt_to_gdp", debt / np.maximum(gdp * 52, 1e-9), debt.sum() / max(gdp.sum() * 52, 1e-9))
        pb = v["pb"]
        basket = c.need_basic + c.need_everyday
        cpi = (pb * basket).sum(1) / basket.sum()
        put("cpi", cpi, (cpi * pop).sum() / pop.sum())
        cpis = h["cpi"]
        infl = cpis[-1] / cpis[max(0, len(cpis) - 53)] - 1                # vs. one year ago (less in the first year)
        put("inflation", infl[:R], infl[R])
        put("rd_spending", v["rd_spent"])
        for k in self.T:
            put(f"tech.{k}", self.T[k], self.T[k].max())
        put("agent_capability", self.phi_a, self.phi_a.max())
        put("robot_capability", self.phi_r, self.phi_r.max())
        ca = v["lab"]["cost_a"]
        put("agent_cost_per_week", ca, (ca * self.agents).sum() / max(self.agents.sum(), 1e-12))
        inv, rdc = np.maximum(v["invest"], 0), v["rd_cap"]
        put("research_share", rdc / np.maximum(inv, 1e-12), rdc.sum() / max(inv.sum(), 1e-12))
        units = self.rd_units_last
        for j, k in enumerate(self.T):
            put(f"research_split.{k}", self.rd_split[:, j], units[:, j].sum() / max(units.sum(), 1e-12))
        b0 = self.bill0 if self.bill0 is not None else self.bill_s
        for j, k in enumerate(("knowledge", "manual", "inputs")):
            put(f"research_bill.{k}", self.bill_s[:, j] / np.maximum(b0[:, j], 1e-12),
                self.bill_s[:, j].sum() / max(b0[:, j].sum(), 1e-12))
        aout = self.qa * c.prod_k * wk
        dep_w = lab["agents_dep"]                   # world: averaged over agents working in each region
        put("agent_output_per_week", aout, (aout * dep_w).sum() / dep_w.sum() if dep_w.sum() > 0 else aout.mean())
        for b, name in enumerate(c.buildings):
            put(f"capacity.{name}", self.cap[:, b])
        for gi, gname in enumerate(c.goods):
            if c.is_labor[gi]:
                continue
            world = self.pg[gi] if c.is_global[gi] else float((pb[:, gi] * pop).sum() / pop.sum())
            put(f"price.{gname}", pb[:, gi], world)
            put(f"supply.{gname}", v["S"][:, gi])
            put(f"demand.{gname}", v["D"][:, gi])
        Fin, Din = v["Fin"], v["Din"]
        for gi, gname in enumerate(c.goods):
            if c.is_labor[gi]:
                continue
            wd = Din[:, gi].sum()
            put(f"producer_fill.{gname}", Fin[:, gi], (Fin[:, gi] * Din[:, gi]).sum() / wd if wd > 0 else 1.0)
        Q = v["Q"]
        for l, (bn, out) in enumerate(c.lines):
            if c.multi_output[l]:
                put(f"output.{bn}.{out}", Q[:, l])
        put("money_check", np.zeros(R), self.total_money() - self.money0)
        if not provisional:
            self._check_events()

    def _check_events(self):
        c = self.cfg
        h = self.history
        if len(h["gdp"]) < 2:
            return
        for ev in self.cfg.events:
            series = h.get(ev["metric"])
            if series is None:
                continue
            cur, prev = series[-1], series[-2]
            targets = []
            if ev["scope"] in ("region", "both"):
                targets += [(i, c.regions[i], f" in {c.region_names[i]}") for i in range(c.R)]
            if ev["scope"] in ("global", "both"):
                targets.append((c.R, None, " worldwide"))
            for idx, region, where in targets:
                for th in ev["thresholds"]:
                    key = (ev["id"], region, th)
                    if key in self._fired:
                        continue
                    up = ev["direction"] == "up"
                    crossed = (prev[idx] < th <= cur[idx]) if up else (prev[idx] > th >= cur[idx])
                    if crossed:
                        self._fired.add(key)
                        msg = ev["message"].format(value=cur[idx], threshold=th, where=where)
                        self.events.append({"tick": self.tick, "date": self.date.isoformat(), "id": ev["id"],
                                            "region": region, "threshold": th, "value": float(cur[idx]),
                                            "message": msg})

    # -------------------------------------------------------------- helpers
    @property
    def date(self):
        return self.cfg.date_of(max(self.tick, 0))

    @property
    def finished(self) -> bool:
        return self.tick > self.cfg.end_tick

    def series(self, metric: str, region: str | None = None) -> np.ndarray:
        idx = self.cfg.R if region is None else self.cfg.ri[region]
        return np.array([x[idx] for x in self.history[metric]])

    def latest(self, metric: str, region: str | None = None) -> float:
        idx = self.cfg.R if region is None else self.cfg.ri[region]
        return float(self.history[metric][-1][idx])
