"""Chart rendering for the published reports."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import ticker
from matplotlib.ticker import MaxNLocator

from .config import DEFAULT_TIER, GROUP_COLORS, PLAN_SUBTITLES
from .frontier import BUDGET_HIGH, BUDGET_LOW, BudgetFit
from .ranking import API, PLAN


def _label_efficient(ax: plt.Axes, efficient: pd.DataFrame, cost: str, value: str) -> None:
    """Name each efficient setting up and to its left, where no other setting can sit."""
    points_per_pixel = 72 / ax.figure.dpi
    previous = -np.inf
    for i, (_, r) in enumerate(efficient.sort_values(cost).iterrows()):
        y = ax.transData.transform((r[cost], r["Score"]))[1] * points_per_pixel
        label_y = max(y + 9, previous + 11)
        previous = label_y
        ax.annotate(
            f"{r.Model} ({r.Effort})  {r[value]:+.1f}",
            xy=(r[cost], r["Score"]),
            xytext=(-12, label_y - y),
            textcoords="offset points",
            fontsize=7.8,
            color="#0F172A",
            ha="right",
            va="center",
            zorder=6 - i / 100,  # keep each line behind the labels below it
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8, "alpha": 0.9},
            arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.75, "shrinkA": 1, "shrinkB": 3},
        )


def save_chart(df: pd.DataFrame, fit: BudgetFit, out_path: Path, *, subscription: bool = False) -> None:
    """Show the same point frontier and ranking used in the workbook."""
    columns = PLAN if subscription else API
    cost, value, pareto = columns.cost, columns.residual, columns.pareto
    pareto_df = df[df[pareto]].sort_values(cost)
    label = f"Subscription (${DEFAULT_TIER}/mo)" if subscription else "API"
    x_grid = np.geomspace(df[cost].min() * 0.78, df[cost].max() * 1.32, 200)
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(17.5, max(8.0, 2.2 + 0.18 * len(df))), gridspec_kw={"width_ratios": [1.5, 1.0]}
    )
    fig.patch.set_facecolor("white")

    ax1.plot(x_grid, fit.predict(x_grid), color="#1E293B", linewidth=2.2, label="Fitted frontier")
    ax1.plot(
        pareto_df[cost],
        pareto_df["Score"],
        color="#0F766E",
        linestyle="--",
        drawstyle="steps-post",
        linewidth=1.4,
        alpha=0.85,
        label=f"Pareto ({len(pareto_df)} settings)",
    )

    for pgrp, col in GROUP_COLORS.items():
        group = df[df["PGrp"] == pgrp]
        if group.empty:
            continue
        ax1.scatter(
            group[cost], group["Score"], c=col, s=55, edgecolors="white", linewidth=0.8, zorder=4, label=pgrp
        )
    if not subscription:
        ax1.axvspan(BUDGET_LOW, BUDGET_HIGH, color="#0F766E", alpha=0.05, label="Fit range")

    ax1.set_xscale("log")
    # Leave room on the left for the cheapest setting's label.
    ax1.set_xlim(x_grid[0] / (x_grid[-1] / x_grid[0]) ** 0.47, x_grid[-1] * 1.12)
    ax1.set_ylim(df.Score.min() - 10, df.Score.max() + 25)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}" if v >= x_grid[0] / 3 else ""))
    ax1.set_xlabel(
        "Effective cost per task (USD, log scale)" if subscription else "Mean cost per task (USD, log scale)",
        fontsize=11,
        fontweight="bold",
    )
    ax1.set_ylabel("AA quality (cohort mean = 100)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"{label} value • {len(df)} settings • {df.Snapshot.iloc[0]}",
        fontsize=11,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=8.5, framealpha=0.95)

    ranked = df.sort_values(value, ascending=False).iloc[::-1]
    labels = [f"{r.Model} ({r.Effort})" for _, r in ranked.iterrows()]
    vals = ranked[value].to_numpy()
    y_pos = np.arange(len(ranked))
    bars = ax2.barh(y_pos, vals, color=np.where(vals >= 0, "#0D9488", "#E11D48"), height=0.65)
    ax2.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=7.7)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.set_yticks(y_pos, labels, fontsize=7.8)
    ax2.set_ylim(-0.8, len(ranked) - 0.2)
    pad = max(np.ptp(vals) * 0.18, 0.02)
    ax2.set_xlim(min(0, vals.min()) - pad, max(0, vals.max()) + pad)
    ax2.set_xlabel("Quality points above or below the fitted line", fontsize=10.5, fontweight="bold")
    ax2.set_title("Value ranking • points vs. fit", fontsize=11, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)
    plt.tight_layout()
    _label_efficient(ax1, pareto_df, cost, value)
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_tier_comparison_chart(tier_dfs: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Compare the top ten settings at each monthly price."""
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, axes = plt.subplots(1, len(tier_dfs), figsize=(6 * len(tier_dfs), 6.4), sharey=False)
    fig.patch.set_facecolor("white")

    plan_subtitles = {f"${tier}/mo": name for tier, name in PLAN_SUBTITLES.items()}

    visible_groups = set()
    for ax, (tier_name, df_t) in zip(np.atleast_1d(axes), tier_dfs.items(), strict=True):
        top10 = df_t.head(10).iloc[::-1]
        y_pos = np.arange(len(top10))
        visible_groups.update(top10.PGrp)
        bar_cols = [GROUP_COLORS[p] for p in top10.PGrp]
        vals = top10["Sub_SAE"].values
        labels = [f"{r.Model} ({r.Effort}) [{r.Subsidy_Multiplier:g}x]" for _, r in top10.iterrows()]
        bars = ax.barh(y_pos, vals, color=bar_cols, height=0.66, alpha=0.88)
        ax.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=8.0, fontweight="bold")
        ax.axvline(0, color="#1E293B", linewidth=1.0)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=8.1)
        pad = max(np.ptp(np.append(vals, 0)) * 0.26, 0.01)
        ax.set_xlim(min(0, vals.min()) - (pad if vals.min() < 0 else 0), max(0, vals.max()) + pad)
        ax.set_xlabel("Quality points vs. plan line", fontsize=9.6, fontweight="bold")
        ax.set_title(
            f"{tier_name}\n({plan_subtitles[tier_name]})",
            fontsize=10.0,
            fontweight="bold",
            pad=8,
        )
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.grid(True, axis="x", linestyle=":", alpha=0.55)

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.9, label=prov)
        for prov, col in GROUP_COLORS.items()
        if prov in visible_groups
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=len(handles),
        fontsize=9.5,
        frameon=True,
        bbox_to_anchor=(0.5, -0.06),
    )
    fig.suptitle(
        "Top 10 settings by subscription value • full utilization",
        fontsize=12.8,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
