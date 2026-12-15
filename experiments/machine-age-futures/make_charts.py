#!/usr/bin/env python3
"""Generate publication-grade dark-theme PNG charts for README.md and fallback."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = Path(__file__).resolve().parent
CHART_DIR = OUT_DIR / "charts"
CHART_DIR.mkdir(exist_ok=True)

BG = "#0e1116"
CARD = "#141922"
LINE = "#263041"
TEXT = "#e7ebf1"
MUTED = "#8b96a8"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": CARD,
    "axes.edgecolor": LINE,
    "axes.labelcolor": TEXT,
    "axes.titlecolor": TEXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TEXT,
    "grid.color": LINE,
    "grid.alpha": 0.55,
    "font.family": "DejaVu Sans",
    "font.size": 10,
})


def load_data():
    return json.loads((OUT_DIR / "data.json").read_text(encoding="utf-8"))


def chart_pareto(data):
    scenarios = data["scenarios"]
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=160)

    for s in scenarios:
        sm = s["summary"]
        x = sm["real_gdp_growth_x"]
        y = sm["hardship_deaths_total_m"]
        size = max(140, np.sqrt(max(sm["robots_2050_m"], 10)) * 11)
        ax.scatter(
            x, y, s=size, color=s["color"], alpha=0.88,
            edgecolors="#ffffff", linewidths=1.2, zorder=4
        )

    # Carefully placed non-overlapping label offsets
    offsets = {
        "philanthropists": (12, 10),
        "sequenced_dividend": (12, -16),
        "baseline": (-15, 16),
        "empire_builders": (-110, -24),
        "market_clearing": (14, -8),
        "regional_tax_war": (14, 6),
        "robot_tax_ubi": (14, -18),
        "abundance_dividend": (14, 10),
    }
    for s in scenarios:
        sm = s["summary"]
        x = sm["real_gdp_growth_x"]
        y = sm["hardship_deaths_total_m"]
        dx, dy = offsets.get(s["id"], (10, 8))
        label = f"{s['short']}\n({x:.2f}× GDP, {y:.0f}M deaths, LE {sm['life_expectancy_2050']:.0f})"
        ax.annotate(
            label, (x, y), xytext=(dx, dy), textcoords="offset points",
            fontsize=8.5, fontweight="bold", color=TEXT,
            bbox=dict(boxstyle="round,pad=0.3", fc="#0b0f15", ec=s["color"], alpha=0.92, lw=1.0),
            arrowprops=dict(arrowstyle="-", color=s["color"], alpha=0.6, lw=0.9),
            zorder=5,
        )

    ax.set_xscale("log")
    ax.axvline(1.0, color="#64748b", ls="--", lw=1.0, alpha=0.7)
    ax.text(1.03, 760, "2026 Real GDP (1.0×)", color=MUTED, fontsize=8.5, va="top")

    ax.set_xlim(0.32, 22)
    ax.set_ylim(-30, 800)
    ax.invert_yaxis()
    ax.grid(True, which="major", ls="-", alpha=0.4)
    ax.grid(True, which="minor", ls=":", alpha=0.2)
    ax.set_xlabel("2050 Real GDP Multiple vs. 2026 (log scale) →", fontsize=11, labelpad=8)
    ax.set_ylabel("← Fewer Cumulative Hardship Deaths 2026–2050 (Millions)", fontsize=11, labelpad=8)
    ax.set_title(
        "The Prosperity vs. Survival Frontier (2050)\n"
        "Bubble area = 2050 global robot fleet  •  Top-right is ideal (high abundance, low mortality)",
        fontsize=13, fontweight="bold", pad=14,
    )
    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_pareto_frontier.png", dpi=160)
    plt.close(fig)


def chart_trajectories(data):
    years = np.array(data["meta"]["years"])
    scenarios = data["scenarios"]
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.2), dpi=160)

    panels = [
        ("real_gdp", "World Real GDP (2026 prices, log scale)", "log", None),
        ("hardship_deaths_total", "Cumulative Hardship Deaths (Millions)", "linear", None),
        ("wellbeing", "Average Global Wellbeing (0–1)", "linear", (0.58, 1.0)),
        ("gov_tax_scale", "Auto-Balance Tax Multiplier (3.0 = Max Cap)", "linear", (0.0, 3.2)),
    ]

    for ax, (metric, title, scale, ylim) in zip(axes.ravel(), panels):
        for s in scenarios:
            y = np.array(s["world_ts"][metric])
            lw = 2.6 if s["id"] in ("philanthropists", "sequenced_dividend", "baseline", "empire_builders") else 1.8
            ls = "--" if s["id"] == "baseline" else "-"
            ax.plot(years, y, label=s["short"], color=s["color"], lw=lw, ls=ls, alpha=0.93)
        if scale == "log":
            ax.set_yscale("log")
        if ylim:
            ax.set_ylim(*ylim)
        if metric == "gov_tax_scale":
            ax.axhline(3.0, color="#ef4444", ls=":", lw=1.1, alpha=0.8)
            ax.text(2026.5, 3.04, "3.0× tax cap (90% owner income tax)", color="#fca5a5", fontsize=8)
        ax.set_title(title, fontsize=11.5, fontweight="bold", pad=8)
        ax.grid(True, alpha=0.45)
        ax.set_xlim(2026, 2050)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="lower center", ncol=4, frameon=True,
        facecolor=CARD, edgecolor=LINE, fontsize=9.5, bbox_to_anchor=(0.5, 0.01)
    )
    fig.suptitle(
        "Macroeconomic & Humanitarian Trajectories (2026–2050)",
        fontsize=14, fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0.09, 1, 0.94])
    fig.savefig(CHART_DIR / "02_trajectories.png", dpi=160)
    plt.close(fig)


def chart_regional_heatmap(data):
    regions = data["meta"]["regions"]
    scenarios = data["scenarios"]

    r_ids = [r["id"] for r in regions]
    r_names = [r["name"].replace("Middle East & North Africa", "MENA") for r in regions]
    s_names = [s["short"] for s in scenarios]

    le_mat = np.zeros((len(regions), len(scenarios)))
    d_mat = np.zeros((len(regions), len(scenarios)))
    for ci, s in enumerate(scenarios):
        for ri, r in enumerate(r_ids):
            le_mat[ri, ci] = s["regions_2050"][r]["life_expectancy_2050"]
            d_mat[ri, ci] = s["regions_2050"][r]["hardship_deaths_m"]

    fig, ax = plt.subplots(figsize=(12.5, 5.8), dpi=160)
    im = ax.imshow(le_mat, cmap="RdYlGn", vmin=30, vmax=82, aspect="auto")

    ax.set_xticks(range(len(scenarios)))
    ax.set_xticklabels(s_names, rotation=20, ha="right", fontsize=9.5, fontweight="bold")
    ax.set_yticks(range(len(regions)))
    ax.set_yticklabels(r_names, fontsize=10, fontweight="bold")

    for ri in range(len(regions)):
        for ci in range(len(scenarios)):
            le = le_mat[ri, ci]
            deaths = d_mat[ri, ci]
            txt_color = "#0b0f15" if 48 <= le <= 76 else "#ffffff"
            d_str = f"{deaths:.1f}M" if deaths < 10 else f"{deaths:.0f}M"
            ax.text(
                ci, ri, f"LE {le:.1f}\n({d_str})",
                ha="center", va="center", fontsize=8.3, fontweight="bold", color=txt_color
            )

    cbar = fig.colorbar(im, ax=ax, pad=0.02, shrink=0.9)
    cbar.set_label("2050 Life Expectancy (years)", color=TEXT)
    cbar.ax.yaxis.set_tick_params(color=MUTED)
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color=MUTED)

    ax.set_title(
        "The Geography of Survival: 2050 Life Expectancy & Cumulative Hardship Deaths by Region\n"
        "Notice how Sequenced Dividend saves 5 regions but leaves Africa behind — only global sharing lifts all 7",
        fontsize=12, fontweight="bold", pad=12,
    )
    fig.tight_layout()
    fig.savefig(CHART_DIR / "03_regional_heatmap.png", dpi=160)
    plt.close(fig)


def chart_artisans(data):
    scenarios = data["scenarios"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=160)

    # Panel 1: Artisan headcount 2050 vs 2026 baseline (70M)
    names = [s["short"] for s in scenarios]
    artisans = [s["world_ts"]["workers.artisans"][-1] for s in scenarios]
    colors = [s["color"] for s in scenarios]
    y_pos = np.arange(len(scenarios))
    bars = ax1.barh(y_pos, artisans, color=colors, alpha=0.9, edgecolor="#ffffff22")
    ax1.axvline(70.0, color="#fbbf24", ls="--", lw=1.3)
    ax1.text(82, len(scenarios) - 0.65, "2026 start (70M)", color="#fbbf24", fontsize=8.5, fontweight="bold")
    for bar, val in zip(bars, artisans):
        ax1.text(val + 18, bar.get_y() + bar.get_height() / 2, f"{val:,.0f}M", va="center", fontsize=9, fontweight="bold")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(names, fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(artisans) * 1.18)
    ax1.set_xlabel("2050 Global Artisan Workforce (Millions)")
    ax1.set_title("The Artisan Escape Valve (Human-Only Luxury Work)", fontsize=11.5, fontweight="bold", pad=8)
    ax1.grid(axis="x", alpha=0.4)

    # Panel 2: 2050 Wellbeing by Pop across 5 illustrative scenarios
    pick_ids = ["baseline", "empire_builders", "market_clearing", "sequenced_dividend", "philanthropists"]
    pick_map = {s["id"]: s for s in scenarios}
    pops = [
        ("capitalists", "Owners"),
        ("artisans", "Artisans"),
        ("researchers", "Researchers"),
        ("service_workers", "Service"),
        ("manual_workers", "Manual"),
        ("knowledge_workers", "Knowledge"),
    ]
    x = np.arange(len(pops))
    w = 0.16
    for idx, sid in enumerate(pick_ids):
        s = pick_map[sid]
        vals = [s["world_ts"][f"wellbeing.{p}"][-1] for p, _ in pops]
        ax2.bar(x + (idx - 2) * w, vals, width=w, label=s["short"], color=s["color"], alpha=0.9)

    ax2.set_xticks(x)
    ax2.set_xticklabels([lbl for _, lbl in pops], fontsize=9.5)
    ax2.set_ylim(0.35, 1.04)
    ax2.set_ylabel("2050 Average Wellbeing (0–1)")
    ax2.set_title("2050 Wellbeing by Social Class", fontsize=11.5, fontweight="bold", pad=8)
    ax2.grid(axis="y", alpha=0.4)
    ax2.legend(fontsize=8.2, frameon=True, facecolor=CARD, edgecolor=LINE, loc="lower left")

    fig.suptitle(
        "Human-Only Work & Class Outcomes in 2050",
        fontsize=13.5, fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(CHART_DIR / "04_artisan_escape_valve.png", dpi=160)
    plt.close(fig)


def main():
    data = load_data()
    chart_pareto(data)
    chart_trajectories(data)
    chart_regional_heatmap(data)
    chart_artisans(data)
    print(f"Generated 4 charts in {CHART_DIR}/")


if __name__ == "__main__":
    main()
