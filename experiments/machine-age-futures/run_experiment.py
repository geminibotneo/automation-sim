#!/usr/bin/env python3
"""Eight Futures of the Machine Age (2026-2050).

Runs eight contrasting policy / owner-archetype / regional-fragmentation
scenarios in parallel using Automation Sim, and exports compact JSON, JS,
and CSV summaries for analysis and browser visualization.
"""
from __future__ import annotations

import concurrent.futures
import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

# Allow running from repo root or from experiments/seven-futures/
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sim.config import Config
from sim.levers import LeverChange
from sim.world import World

OUT_DIR = Path(__file__).resolve().parent

SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "baseline",
        "name": "Laissez-Faire Drift",
        "short": "Baseline",
        "category": "Control",
        "color": "#94a3b8",
        "tagline": "No policy changes. Default owners (η = 0.7, 10% surplus given) and auto-balanced income taxes.",
        "scenario": None,
        "schedule": [],
    },
    {
        "id": "market_clearing",
        "name": "Zero-Floor Market Clearing",
        "short": "Zero Floor",
        "category": "Policy",
        "color": "#f59e0b",
        "tagline": "Abolish minimum wage and unemployment benefits (0.0) from 2026; let wages fall freely so humans compete with machines.",
        "scenario": None,
        "schedule": [
            (
                "2026-01-08",
                [
                    {"lever": "minimum_wage", "value": 0.0},
                    {"lever": "unemployment_benefit", "value": 0.0},
                    {"lever": "retraining_subsidy", "value": 0.5},
                ],
            ),
        ],
    },
    {
        "id": "empire_builders",
        "name": "The Empire Builders",
        "short": "Empire Builders",
        "category": "Owner Archetype",
        "color": "#ef4444",
        "tagline": "Default levers, but owners cap luxury at 2026 levels (η = 0), give nothing away, and reinvest all spare cash.",
        "scenario": "empire_builders",
        "schedule": [],
    },
    {
        "id": "philanthropists",
        "name": "Billionaire Philanthropy",
        "short": "Philanthropists",
        "category": "Owner Archetype",
        "color": "#a855f7",
        "tagline": "Default levers, but owners give away 100% of weekly surplus + 10%/yr spare cash as private UBI (50% local, 50% global).",
        "scenario": "philanthropists",
        "schedule": [],
    },
    {
        "id": "robot_tax_ubi",
        "name": "Global Robot Tax & UBI",
        "short": "Robot Tax + UBI",
        "category": "Policy",
        "color": "#3b82f6",
        "tagline": "Phased global automation tax (25% → 55% on agents & robots) funding universal basic income (0.25 → 0.65) and retraining.",
        "scenario": None,
        "schedule": [
            (
                "2028-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.25},
                    {"lever": "automation_tax", "key": "robots", "value": 0.25},
                    {"lever": "unemployment_benefit", "value": 0.40},
                    {"lever": "retraining_subsidy", "value": 0.75},
                ],
            ),
            (
                "2032-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.45},
                    {"lever": "automation_tax", "key": "robots", "value": 0.45},
                    {"lever": "basic_income", "value": 0.25},
                ],
            ),
            (
                "2036-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.55},
                    {"lever": "automation_tax", "key": "robots", "value": 0.55},
                    {"lever": "basic_income", "value": 0.50},
                    {"lever": "unemployment_benefit", "value": 0.50},
                ],
            ),
            (
                "2040-01-01",
                [
                    {"lever": "basic_income", "value": 0.65},
                ],
            ),
        ],
    },
    {
        "id": "sequenced_dividend",
        "name": "Sequenced Dividend (Harvest After Buildout)",
        "short": "Sequenced Dividend",
        "category": "Policy",
        "color": "#06b6d4",
        "tagline": "Delay automation taxes until 2036 so the robot buildout scales first; then phase automation tax (20% → 45%) and UBI (0.15 → 0.45).",
        "scenario": None,
        "schedule": [
            (
                "2026-01-08",
                [
                    {"lever": "retraining_subsidy", "value": 0.8},
                ],
            ),
            (
                "2036-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.20},
                    {"lever": "automation_tax", "key": "robots", "value": 0.20},
                    {"lever": "basic_income", "value": 0.15},
                    {"lever": "unemployment_benefit", "value": 0.35},
                ],
            ),
            (
                "2040-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.35},
                    {"lever": "automation_tax", "key": "robots", "value": 0.35},
                    {"lever": "basic_income", "value": 0.30},
                ],
            ),
            (
                "2044-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.45},
                    {"lever": "automation_tax", "key": "robots", "value": 0.45},
                    {"lever": "basic_income", "value": 0.45},
                ],
            ),
        ],
    },
    {
        "id": "abundance_dividend",
        "name": "Abundance & Public Dividend",
        "short": "Abundance",
        "category": "Policy",
        "color": "#10b981",
        "tagline": "High public R&D (15% of rev), max retraining, expanded public healthcare/services (1.75×), moderate automation tax (45%) & UBI (0.70).",
        "scenario": None,
        "schedule": [
            (
                "2026-01-08",
                [
                    {"lever": "rd_funding", "value": 0.15},
                    {"lever": "retraining_subsidy", "value": 1.0},
                    {"lever": "public_spending", "value": 1.25},
                ],
            ),
            (
                "2030-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.35},
                    {"lever": "automation_tax", "key": "robots", "value": 0.35},
                    {"lever": "basic_income", "value": 0.20},
                    {"lever": "unemployment_benefit", "value": 0.45},
                ],
            ),
            (
                "2035-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.45},
                    {"lever": "automation_tax", "key": "robots", "value": 0.45},
                    {"lever": "basic_income", "value": 0.45},
                    {"lever": "public_spending", "value": 1.50},
                ],
            ),
            (
                "2040-01-01",
                [
                    {"lever": "basic_income", "value": 0.70},
                    {"lever": "public_spending", "value": 1.75},
                ],
            ),
        ],
    },
    {
        "id": "regional_tax_war",
        "name": "The Tax-Haven Split (West vs. Rest)",
        "short": "Tax-Haven Split",
        "category": "Fragmentation",
        "color": "#ec4899",
        "tagline": "North America & Europe enact a 60% automation tax + 0.60 UBI + 1.35× public services; the rest of the world stays at 0% automation tax.",
        "scenario": None,
        "schedule": [
            (
                "2028-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.35, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "automation_tax", "key": "robots", "value": 0.35, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "unemployment_benefit", "value": 0.50, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "retraining_subsidy", "value": 0.75, "region": r}
                    for r in ("north_america", "europe")
                ],
            ),
            (
                "2030-01-01",
                [
                    {"lever": "basic_income", "value": 0.30, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "public_spending", "value": 1.25, "region": r}
                    for r in ("north_america", "europe")
                ],
            ),
            (
                "2033-01-01",
                [
                    {"lever": "automation_tax", "key": "agents", "value": 0.60, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "automation_tax", "key": "robots", "value": 0.60, "region": r}
                    for r in ("north_america", "europe")
                ],
            ),
            (
                "2036-01-01",
                [
                    {"lever": "basic_income", "value": 0.60, "region": r}
                    for r in ("north_america", "europe")
                ]
                + [
                    {"lever": "public_spending", "value": 1.35, "region": r}
                    for r in ("north_america", "europe")
                ],
            ),
        ],
    },
]

# World + Regional time-series metrics to sample annually (end of each year 2026..2050)
TS_METRICS = [
    "real_gdp",
    "real_consumption",
    "gdp",
    "gdp_per_capita",
    "cpi",
    "unemployment_rate",
    "wellbeing",
    "life_expectancy",
    "hardship_deaths_total",
    "deaths_from_hardship",
    "going_without",
    "going_without_severe",
    "going_without.employed",
    "going_without.jobless",
    "gini",
    "discontent",
    "wage_share",
    "owner_income_share",
    "owner_cash_to_gdp",
    "philanthropy",
    "agents",
    "robots",
    "population",
    "tech.agent",
    "tech.robot",
    "tech.production",
    "gov_tax_scale",
    "debt_to_gdp",
    "gov_agent_tax",
    "gov_robot_tax",
    "gov_actual.basic_income",
    "gov_requested.basic_income",
    "public_share_of_needs",
    "machine_share.knowledge_work",
    "machine_share.manual_work",
    "machine_share.service_work",
    "machine_share.research_work",
    "machine_share.artisan_work",
    "wellbeing.capitalists",
    "wellbeing.knowledge_workers",
    "wellbeing.manual_workers",
    "wellbeing.researchers",
    "wellbeing.service_workers",
    "wellbeing.artisans",
    "workers.knowledge_workers",
    "workers.manual_workers",
    "workers.researchers",
    "workers.service_workers",
    "workers.artisans",
]


def _round(v: float) -> float:
    if not np.isfinite(v):
        return 0.0
    if abs(v) >= 1000:
        return round(float(v), 1)
    if abs(v) >= 10:
        return round(float(v), 2)
    return round(float(v), 4)


def run_one(spec: dict[str, Any], seed: int = 1) -> dict[str, Any]:
    t0 = time.time()
    cfg = Config(scenario=spec["scenario"])
    plan: dict[int, list[LeverChange]] = {}
    for date_str, changes in spec["schedule"]:
        d = dt.date.fromisoformat(date_str)
        tick = max(0, (d - cfg.start_date).days // 7)
        plan.setdefault(tick, []).extend(LeverChange.from_dict(ch) for ch in changes)

    w = World(cfg, seed=seed)
    end = min(cfg.end_tick, (dt.date(2050, 12, 31) - cfg.start_date).days // 7)
    while w.tick <= end:
        w.step(plan.get(w.tick, ()))

    n = len(w.history["gdp"])
    # Pick last tick of each year 2026..2050
    year_idx: dict[int, int] = {}
    for t in range(n):
        year_idx[cfg.date_of(t).year] = t
    years = sorted(year_idx.keys())
    idxs = [year_idx[y] for y in years]

    world_ts: dict[str, list[float]] = {}
    regional_ts: dict[str, dict[str, list[float]]] = {r: {} for r in cfg.regions}

    for m in TS_METRICS:
        if m not in w.history:
            continue
        arr = w.history[m]
        world_ts[m] = [_round(arr[i][-1]) for i in idxs]
        for ri, r in enumerate(cfg.regions):
            regional_ts[r][m] = [_round(arr[i][ri]) for i in idxs]

    # Headline 2050 summary
    last = idxs[-1]
    first = idxs[0]
    summary = {
        "real_gdp_2026": _round(w.history["real_gdp"][first][-1]),
        "real_gdp_2050": _round(w.history["real_gdp"][last][-1]),
        "real_gdp_growth_x": _round(
            w.history["real_gdp"][last][-1] / max(w.history["real_gdp"][first][-1], 1e-9)
        ),
        "real_consumption_2050": _round(w.history["real_consumption"][last][-1]),
        "wellbeing_2050": _round(w.history["wellbeing"][last][-1]),
        "wellbeing_min": _round(min(w.history["wellbeing"][i][-1] for i in idxs)),
        "life_expectancy_2050": _round(w.history["life_expectancy"][last][-1]),
        "hardship_deaths_total_m": _round(w.history["hardship_deaths_total"][last][-1]),
        "unemployment_2050": _round(w.history["unemployment_rate"][last][-1]),
        "going_without_2050": _round(w.history["going_without"][last][-1]),
        "going_without_severe_2050": _round(w.history["going_without_severe"][last][-1]),
        "gini_2050": _round(w.history["gini"][last][-1]),
        "owner_income_share_2050": _round(w.history["owner_income_share"][last][-1]),
        "wage_share_2050": _round(w.history["wage_share"][last][-1]),
        "owner_cash_to_gdp_2050": _round(w.history["owner_cash_to_gdp"][last][-1]),
        "agents_2050_m": _round(w.history["agents"][last][-1]),
        "robots_2050_m": _round(w.history["robots"][last][-1]),
        "population_2050_m": _round(w.history["population"][last][-1]),
        "tech_agent_2050": _round(w.history["tech.agent"][last][-1]),
        "tech_robot_2050": _round(w.history["tech.robot"][last][-1]),
        "tech_production_2050": _round(w.history["tech.production"][last][-1]),
        "cpi_2050": _round(w.history["cpi"][last][-1]),
        "debt_to_gdp_2050": _round(w.history["debt_to_gdp"][last][-1]),
        "gov_tax_scale_2050": _round(w.history["gov_tax_scale"][last][-1]),
        "events_count": len(w.events),
    }

    # Regional 2050 snapshot
    regions_2050: dict[str, dict[str, float]] = {}
    for ri, r in enumerate(cfg.regions):
        regions_2050[r] = {
            "real_gdp_2050": _round(w.history["real_gdp"][last][ri]),
            "real_gdp_growth_x": _round(
                w.history["real_gdp"][last][ri] / max(w.history["real_gdp"][first][ri], 1e-9)
            ),
            "wellbeing_2050": _round(w.history["wellbeing"][last][ri]),
            "life_expectancy_2050": _round(w.history["life_expectancy"][last][ri]),
            "hardship_deaths_m": _round(w.history["hardship_deaths_total"][last][ri]),
            "unemployment_2050": _round(w.history["unemployment_rate"][last][ri]),
            "going_without_2050": _round(w.history["going_without"][last][ri]),
            "going_without_severe_2050": _round(w.history["going_without_severe"][last][ri]),
            "agents_2050_m": _round(w.history["agents"][last][ri]),
            "robots_2050_m": _round(w.history["robots"][last][ri]),
            "owner_cash_to_gdp_2050": _round(w.history["owner_cash_to_gdp"][last][ri]),
            "gov_tax_scale_2050": _round(w.history["gov_tax_scale"][last][ri]),
            "population_2050_m": _round(w.history["population"][last][ri]),
        }

    elapsed = round(time.time() - t0, 1)
    print(
        f"[{spec['id']:18s}] done in {elapsed:4.1f}s | "
        f"RealGDP={summary['real_gdp_2050']:7.1f} ({summary['real_gdp_growth_x']:.2f}x) | "
        f"WB={summary['wellbeing_2050']:.3f} | "
        f"LE={summary['life_expectancy_2050']:.1f} | "
        f"Deaths={summary['hardship_deaths_total_m']:6.1f}M | "
        f"Unemp={summary['unemployment_2050']*100:4.1f}% | "
        f"Gini={summary['gini_2050']:.3f}",
        flush=True,
    )

    return {
        "id": spec["id"],
        "name": spec["name"],
        "short": spec["short"],
        "category": spec["category"],
        "color": spec["color"],
        "tagline": spec["tagline"],
        "scenario": spec["scenario"],
        "schedule": spec["schedule"],
        "elapsed_s": elapsed,
        "summary": summary,
        "regions_2050": regions_2050,
        "world_ts": world_ts,
        "regional_ts": regional_ts,
        "events_sample": w.events[:35],
    }


def main() -> None:
    t_start = time.time()
    cfg = Config()
    results_by_id: dict[str, dict[str, Any]] = {}

    print(f"Running {len(SCENARIOS)} scenarios (2026-2050, seed=1) in parallel...", flush=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(len(SCENARIOS), 7)) as ex:
        fut_map = {ex.submit(run_one, spec, 1): spec["id"] for spec in SCENARIOS}
        for fut in concurrent.futures.as_completed(fut_map):
            res = fut.result()
            results_by_id[res["id"]] = res

    ordered = [results_by_id[s["id"]] for s in SCENARIOS]
    years = list(range(2026, 2051))

    payload = {
        "meta": {
            "title": "Eight Futures of the Machine Age (2026–2050)",
            "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "seed": 1,
            "years": years,
            "regions": [
                {"id": r, "name": n} for r, n in zip(cfg.regions, cfg.region_names)
            ],
            "worker_pops": list(cfg.worker_pops),
            "all_pops": list(cfg.pop_types),
            "total_elapsed_s": round(time.time() - t_start, 1),
        },
        "scenarios": ordered,
    }

    json_path = OUT_DIR / "data.json"
    json_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    # Also write data.js so index.html works seamlessly via file:// without CORS errors
    js_path = OUT_DIR / "data.js"
    js_path.write_text(
        "window.EXPERIMENT_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )

    # Write clean CSV summary table
    csv_path = OUT_DIR / "summary.csv"
    fieldnames = ["id", "name", "category"] + list(ordered[0]["summary"].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=fieldnames)
        wr.writeheader()
        for s in ordered:
            row = {"id": s["id"], "name": s["name"], "category": s["category"], **s["summary"]}
            wr.writerow(row)

    print(f"\nAll {len(SCENARIOS)} scenarios finished in {time.time() - t_start:.1f}s.")
    print(f"Wrote {json_path} ({json_path.stat().st_size / 1024:.1f} KB), {js_path}, {csv_path}")


if __name__ == "__main__":
    main()
