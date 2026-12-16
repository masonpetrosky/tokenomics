"""Fit one score and cost per setting and rank it against the API frontier."""

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from matplotlib import ticker
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from scipy.stats import spearmanr
from sklearn.model_selection import KFold

from frontier import (
    AkaikeFrontier,
    compute_aicc,
    compute_pareto_mask,
    fit_akaike_frontier,
    fit_boxcox,
    fit_semilog,
    fit_shifted_log,
)

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Artificial Analysis vs. Arena Score and Cost.xlsx"
BRIEFCASE_PATH = ROOT / "data" / "aa_briefcase_elo.csv"
OUTPUT_DIR = ROOT / "outputs"

# Arena reports costs to $0.01; uniform rounding half-width is $0.005 (SD = 0.005 / sqrt(3))
ARENA_COST_FLOOR = 0.01
ROUNDING_SD_USD = 0.005 / np.sqrt(3.0)

# Score imputation calibration floor: exclude micro-model cliff artifacts (< 1100 Elo,
# e.g. GPT-6 Luna at low effort) when calibrating frontier within-model slopes.
CALIBRATION_MIN_ELO = 1100.0
# Dynamic cohort floor: >= 20% implied Elo win rate vs. current #1 model (S_max - 400*log10(4) ~= S_max - 240.8)
MIN_WIN_RATE = 0.20

# Outdated models superseded by a stronger direct successor (kept in raw Excel for
# historical completeness; excluded from active frontier & ranking cohorts).
# Note: GPT-6.1 Sol is intentionally retained because it outscores its successor GPT-6.2 Sol.
SUPERSEDED_MODELS: frozenset[str] = frozenset(
    {
        "Claude Fable 5.1",  # superseded by Claude Fable 5.2
        "Claude Opus 5",  # superseded by Claude Opus 5.5
        "Gemini 4 Argon",  # superseded by Gemini 4 Neon / Hydrogen
        "GPT-6 Astra",  # superseded by GPT-6.3 Astra
        "GPT-6.2 Astra",  # superseded by GPT-6.3 Astra
        "GPT-6 Sol",  # superseded by GPT-6.1 Sol
        "Gemini 3.8 Flash",  # superseded by Gemini 4 Hydrogen
        "Grok 4.6",  # superseded by Grok 4.7
        "GLM-5.3",  # superseded by GLM-5.4
        "Muse Ember",  # superseded by Muse Ember 1.1
    }
)


def compute_elo_cutoff(scores: np.ndarray, min_win_rate: float = MIN_WIN_RATE) -> float:
    """Return dynamic Elo threshold for min_win_rate against the top-scoring model."""
    s_max = float(np.max(scores))
    delta = 400.0 * np.log10((1.0 - min_win_rate) / min_win_rate)
    return s_max - delta


def compute_cohort_mask(df: pd.DataFrame, elo_cutoff: float) -> np.ndarray:
    """Return boolean mask for active (non-superseded) configs meeting the Elo cutoff."""
    return (df["Arena Score"].values >= elo_cutoff) & (~df["Model"].isin(SUPERSEDED_MODELS).values)


@dataclass(frozen=True)
class ImputationModel:
    """Within-model slopes for scores and log costs."""

    beta_score: float
    beta_cost: float


def load_merged_dataset(
    data_path: Path = DATA_PATH,
    briefcase_path: Path = BRIEFCASE_PATH,
) -> pd.DataFrame:
    """Match the two Briefcase inputs by exact model and effort."""
    keys = ["Model", "Effort"]
    features = ["Analytical_Quality_Elo", "Presentation_Elo"]
    df = pd.read_excel(
        data_path, sheet_name="Sheet1", usecols=keys + ["Arena Cost", "Arena Score", "AA Cost"]
    )
    bc = pd.read_csv(briefcase_path, usecols=keys + features, thousands=",")
    df = df.merge(bc, on=keys, how="left", validate="1:1")
    return df


def get_provider(model_name: str) -> str:
    if model_name.startswith("Claude"):
        return "Anthropic"
    if model_name.startswith("GPT"):
        return "OpenAI"
    if model_name.startswith("Gemini"):
        return "Google"
    if model_name.startswith("Grok"):
        return "xAI"
    if model_name.startswith("Muse"):
        return "Muse"
    if model_name.startswith("GLM"):
        return "GLM"
    if model_name.startswith("DeepSeek"):
        return "DeepSeek"
    return "Other"


def briefcase_score(df: pd.DataFrame) -> pd.Series:
    """Require both components. A missing component cannot receive a different weight."""
    return (df["Analytical_Quality_Elo"] + df["Presentation_Elo"]) / 2


def _estimate(target: float, features: np.ndarray, values: np.ndarray, slope: float) -> tuple[float, str]:
    """Interpolate inside the anchors. Extend the closest anchor elsewhere."""
    valid = np.isfinite(features) & np.isfinite(values)
    if not valid.any() or not np.isfinite(target):
        raise ValueError("Missing feature or same-model observation for estimation")
    x, y = features[valid], values[valid]
    if x.min() < target < x.max():
        order = np.argsort(x)
        return float(np.interp(target, x[order], y[order])), "Interpolated"
    nearest = np.argmin(np.abs(x - target))
    return float(y[nearest] + slope * (target - x[nearest])), "Extrapolated"


def _score_slope(observed: pd.DataFrame) -> float:
    calibration = observed[
        (observed["Arena Score"] >= CALIBRATION_MIN_ELO) & observed.Pairwise_Elo_Avg.notna()
    ]
    fit = smf.ols('Q("Arena Score") ~ Pairwise_Elo_Avg + C(Model)', data=calibration).fit()
    return float(fit.params["Pairwise_Elo_Avg"])


def _cost_slope(observed: pd.DataFrame) -> float:
    """Fit the log-log cost elasticity with rounding-aware weights above the price floor."""
    obs = observed.copy()
    obs["log_AA_Cost"] = np.log(obs["AA Cost"])
    obs["log_Arena_Cost"] = np.log(obs["Arena Cost"])

    obs_uncens = obs[obs["Arena Cost"] > ARENA_COST_FLOOR].copy()
    fe_cost_init = smf.ols("log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens).fit()
    sigma_cost = max(float(np.sqrt(fe_cost_init.mse_resid)), 0.05)
    sig_round = ROUNDING_SD_USD / obs_uncens["Arena Cost"].values
    for _ in range(5):
        weights = 1.0 / (sigma_cost**2 + sig_round**2)
        wls_cost = smf.wls("log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens, weights=weights).fit()
        hi_mask = obs_uncens["Arena Cost"].values >= 0.10
        hi_dof = max(int(hi_mask.sum()) - int(obs_uncens.loc[hi_mask, "Model"].nunique()) - 1, 1)
        sigma_cost = max(float(np.sqrt(np.sum(wls_cost.resid.values[hi_mask] ** 2) / hi_dof)), 0.05)

    return float(wls_cost.params["log_AA_Cost"])


def fit_imputation_model(df_raw: pd.DataFrame, verbose: bool = True) -> tuple[pd.DataFrame, ImputationModel]:
    """Preserve measurements and fill each missing score and cost independently."""
    df = df_raw.copy().reset_index(drop=True)
    df["Provider"] = df.Model.map(get_provider)
    df["PGrp"] = df.Provider.where(df.Provider.isin(["Anthropic", "OpenAI", "Google"]), "Other")
    df["Pairwise_Elo_Avg"] = briefcase_score(df)
    df["Source"] = "Observed"
    df["Cost Source"] = "Observed"
    df[["Arena Score", "Arena Cost"]] = df[["Arena Score", "Arena Cost"]].astype(float)
    scores = df[df["Arena Score"].notna()].copy()
    costs = df[df["Arena Cost"].notna()].copy()
    model = ImputationModel(_score_slope(scores), _cost_slope(costs))
    if verbose:
        print(f"50/50 Briefcase slope {model.beta_score:.4f}, cost elasticity {model.beta_cost:.4f}")

    for idx, row in df.iterrows():
        if pd.isna(row["Arena Score"]):
            anchors = scores[scores.Model == row.Model]
            df.at[idx, "Arena Score"], df.at[idx, "Source"] = _estimate(
                row.Pairwise_Elo_Avg,
                anchors.Pairwise_Elo_Avg.to_numpy(),
                anchors["Arena Score"].to_numpy(),
                model.beta_score,
            )
        if pd.isna(row["Arena Cost"]):
            anchors = costs[costs.Model == row.Model]
            uncensored = anchors[anchors["Arena Cost"] > ARENA_COST_FLOOR]
            if not uncensored.empty:
                anchors = uncensored
            prediction, source = _estimate(
                np.log(row["AA Cost"]),
                np.log(anchors["AA Cost"].to_numpy()),
                np.log(anchors["Arena Cost"].to_numpy()),
                model.beta_cost,
            )
            df.at[idx, "Arena Cost"] = np.exp(prediction)
            df.at[idx, "Cost Source"] = source
    return df, model


def run_imputation_loocv(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Hide one effort before fitting the slope and selecting same-model anchors."""
    data = df_raw[df_raw["Arena Score"].notna()].copy()
    data["Pairwise_Elo_Avg"] = briefcase_score(data)
    eligible = data[(data["Arena Score"] >= CALIBRATION_MIN_ELO) & data.Pairwise_Elo_Avg.notna()]
    rows = []
    for idx, row in eligible[eligible.Model.duplicated(keep=False)].iterrows():
        train = data.drop(idx)
        anchors = train[train.Model == row.Model]
        prediction, source = _estimate(
            row.Pairwise_Elo_Avg,
            anchors.Pairwise_Elo_Avg.to_numpy(),
            anchors["Arena Score"].to_numpy(),
            _score_slope(train),
        )
        rows.append(
            {
                "Model": row.Model,
                "Effort": row.Effort,
                "Arena Score": row["Arena Score"],
                "Prediction": prediction,
                "Error": prediction - row["Arena Score"],
                "Source": source,
            }
        )
    return pd.DataFrame(rows)


def active_cohort(df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    active = df.loc[~df.Model.isin(SUPERSEDED_MODELS), "Arena Score"]
    cutoff = compute_elo_cutoff(active.to_numpy())
    return df.loc[compute_cohort_mask(df, cutoff)].reset_index(drop=True), cutoff


def rank_settings(data: pd.DataFrame, *, subscription: bool = False) -> tuple[pd.DataFrame, AkaikeFrontier]:
    """Use the same unrounded prices and scores for membership, fit and value."""
    df = data.copy()
    if subscription:
        cost, pareto, expected, value, rank = (
            "Sub_Cost",
            "Sub_Pareto",
            "Sub_Expected_Score",
            "Sub_SAE",
            "Sub_Rank",
        )
    else:
        cost, pareto, expected, value, rank = (
            "Arena Cost",
            "Pareto",
            "Expected Score",
            "Score Above Expected",
            "Rank",
        )

    df[pareto] = compute_pareto_mask(df[cost].to_numpy(), df["Arena Score"].to_numpy())
    efficient = df[df[pareto]].sort_values(cost).drop_duplicates([cost, "Arena Score"])
    fit = fit_akaike_frontier(efficient[cost].to_numpy(), efficient["Arena Score"].to_numpy())
    df[expected] = fit.predict(df[cost].to_numpy())
    df[value] = df["Arena Score"] - df[expected]
    ranked = df.sort_values(value, ascending=False, kind="stable").reset_index(drop=True)
    ranked[rank] = ranked.index + 1
    return ranked, fit


def evaluate_point_frontier_diagnostics(df: pd.DataFrame, akaike_fit: AkaikeFrontier) -> None:
    """Compare candidate functional forms on the point-estimate Pareto frontier (unrounded)."""
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost").copy()
    x = pareto_df["Arena Cost"].values
    lx = np.log(x)
    y = pareto_df["Arena Score"].values
    n = len(y)
    tss = float(np.sum((y - y.mean()) ** 2))

    diag_rows = []
    for cand, wt in zip(akaike_fit.candidates, akaike_fit.weights):
        diag_rows.append(
            {
                "Model": f"{cand.name}: {cand.equation}",
                "k_reg": cand.k_reg,
                "Monotone": "Yes",
                "R2": cand.r2,
                "AdjR2": cand.adj_r2,
                "RMSE": cand.rmse,
                "MAE": cand.mae,
                "AICc": cand.aicc,
                "Akaike_Wt": f"{wt * 100:.1f}%",
            }
        )

    for name, k_reg, yh, mono in [
        ("Log-Quadratic: poly2(ln C)", 3, np.polyval(np.polyfit(lx, y, 2), lx), "No"),
        ("Log-Cubic: poly3(ln C)", 4, np.polyval(np.polyfit(lx, y, 3), lx), "No"),
        ("Linear: a + b·C", 2, np.polyval(np.polyfit(x, y, 1), x), "Yes"),
    ]:
        rss = float(np.sum((y - yh) ** 2))
        r2 = 1.0 - rss / tss
        adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / (n - k_reg)
        _, aicc = compute_aicc(rss, n, k_reg)
        diag_rows.append(
            {
                "Model": name,
                "k_reg": k_reg,
                "Monotone": mono,
                "R2": r2,
                "AdjR2": adj_r2,
                "RMSE": float(np.sqrt(rss / n)),
                "MAE": float(np.mean(np.abs(y - yh))),
                "AICc": aicc,
                "Akaike_Wt": "—",
            }
        )

    diag_df = pd.DataFrame(diag_rows).sort_values("AICc").reset_index(drop=True)

    # Leave-One-Out CV RMSE across monotone-concave candidates + Akaike average
    kf = KFold(n_splits=n)
    cv_err = {"Semi-Log": [], "Box-Cox": [], "Shifted-Log": [], "AICc-Avg": [], "Log-Quad": []}
    for tr, te in kf.split(x):
        cv_err["Semi-Log"].extend((y[te] - fit_semilog(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Box-Cox"].extend((y[te] - fit_boxcox(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Shifted-Log"].extend((y[te] - fit_shifted_log(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["AICc-Avg"].extend((y[te] - fit_akaike_frontier(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Log-Quad"].extend((y[te] - np.polyval(np.polyfit(lx[tr], y[tr], 2), lx[te])) ** 2)

    print(f"=== Candidate Functional Forms on Point-Estimate Pareto Frontier (n = {n}) ===")
    print(diag_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nLeave-One-Out CV RMSE (Frontier):")
    for k, v in cv_err.items():
        print(f"  {k:12s}: {np.sqrt(np.mean(v)):.2f}")
    print(
        f"\nPoint-Estimate {akaike_fit.summary_label} "
        f"(R2 = {akaike_fit.r2:.4f}, RMSE = {akaike_fit.rmse:.2f} Elo)\n"
    )


def observed_sensitivity_check(df: pd.DataFrame) -> pd.DataFrame:
    """Refit the curve using only measured scores and costs."""
    observed = df[(df.Source == "Observed") & (df["Cost Source"] == "Observed")]
    base = observed.rename(columns={"Score Above Expected": "Full_SAE"})
    ranked, _ = rank_settings(base)
    rho = spearmanr(ranked.Full_SAE, ranked["Score Above Expected"]).statistic
    print(f"Full vs. observed-only value rank correlation {rho:.4f}")
    return ranked.rename(
        columns={"Rank": "Obs_Rank", "Pareto": "Obs_Pareto", "Score Above Expected": "Obs_Frontier_SAE"}
    )[
        [
            "Obs_Rank",
            "Model",
            "Provider",
            "Effort",
            "Arena Cost",
            "Arena Score",
            "Full_SAE",
            "Expected Score",
            "Obs_Frontier_SAE",
            "Obs_Pareto",
        ]
    ]


def save_chart(
    df: pd.DataFrame,
    fit: AkaikeFrontier,
    out_path: Path,
    elo_cutoff: float,
    *,
    subscription: bool = False,
) -> None:
    """Show the same point frontier and ranking used in the workbook."""
    cost = "Sub_Cost" if subscription else "Arena Cost"
    value = "Sub_SAE" if subscription else "Score Above Expected"
    pareto = "Sub_Pareto" if subscription else "Pareto"
    pareto_df = df[df[pareto]].sort_values(cost)
    label = "Subscription ($100/mo)" if subscription else "API"
    x_grid = np.geomspace(df[cost].min() * 0.78, df[cost].max() * 1.32, 200)
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.8, 8.0), gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("white")

    colors = {
        "Anthropic": "#D95F02",
        "Google": "#1B78D0",
        "OpenAI": "#1B9E77",
        "Other": "#7570B3",
    }

    ax1.plot(x_grid, fit.predict(x_grid), color="#1E293B", linewidth=2.2, label="Fitted frontier")
    ax1.plot(
        pareto_df[cost],
        pareto_df["Arena Score"],
        color="#0F766E",
        linestyle="--",
        linewidth=1.4,
        alpha=0.85,
        label=f"Pareto ({len(pareto_df)} configs)",
    )

    for pgrp, col in colors.items():
        sub_obs = df[(df["PGrp"] == pgrp) & (df["Source"] == "Observed")]
        sub_est = df[(df["PGrp"] == pgrp) & (df["Source"] != "Observed")]
        if sub_obs.empty and sub_est.empty:
            continue
        ax1.scatter(
            sub_obs[cost],
            sub_obs["Arena Score"],
            c=col,
            s=62,
            marker="o",
            edgecolors="white",
            linewidth=0.8,
            zorder=4,
            label=f"{pgrp} (Obs)",
        )
        ax1.scatter(
            sub_est[cost],
            sub_est["Arena Score"],
            facecolors="none",
            edgecolors=col,
            s=46,
            marker="o",
            linewidth=1.4,
            alpha=0.85,
            zorder=3,
            label=f"{pgrp} (Est)",
        )

    callouts = (
        [
            ("GPT-6.3 Astra", "medium", (7, -9), "left"),
            ("GPT-6.3 Astra", "low", (12, -14), "left"),
            ("GPT-6.3 Astra", "high", (-26, 20), "right"),
            ("GPT-6.3 Astra", "xhigh", (-33, 33), "right"),
            ("GPT-6.3 Astra", "max", (-23, 46), "right"),
            ("Claude Fable 5.2", "max", (-8, 20), "right"),
            ("Claude Fable 5.2", "high", (-30, 30), "right"),
            ("Claude Fable 5.2", "medium", (14, -14), "left"),
            ("Claude Opus 5.5", "xhigh", (10, -34), "left"),
            ("Gemini 4 Neon", "xhigh", (21, -5), "left"),
            ("Gemini 4 Carbon", "high", (12, -12), "left"),
            ("Claude Sonnet 5.5", "max", (12, -14), "left"),
            ("GPT-6.1 Sol", "medium", (10, -14), "left"),
        ]
        if subscription
        else [
            ("GPT-6.3 Astra", "medium", (-46, 18), "right"),
            ("GPT-6.3 Astra", "low", (12, -16), "left"),
            ("GPT-6.3 Astra", "max", (24, 5), "left"),
            ("Claude Fable 5.2", "max", (-2, -32), "center"),
            ("Claude Fable 5.2", "high", (-21, 30), "right"),
            ("Claude Fable 5.2", "xhigh", (-14, 43), "right"),
            ("Claude Fable 5.2", "medium", (-14, 18), "right"),
            ("Claude Fable 5.2", "low", (-20, -6), "right"),
            ("Gemini 4 Neon", "xhigh", (15, -24), "left"),
            ("MiniMax-M4", "none given", (12, -10), "left"),
            ("Claude Sonnet 5.5", "max", (10, -14), "left"),
        ]
    )
    for m_name, eff, offset, ha in callouts:
        sub_r = df[(df["Model"] == m_name) & (df["Effort"] == eff)]
        if sub_r.empty:
            continue
        r = sub_r.iloc[0]
        short_label = f"{m_name} ({eff})\n{r[value]:+.1f} Elo"
        ax1.annotate(
            short_label,
            xy=(r[cost], r["Arena Score"]),
            xytext=offset,
            textcoords="offset points",
            fontsize=7.8,
            fontweight="bold" if abs(r[value]) > 90 else "normal",
            color="#0F172A",
            ha=ha,
            va="center",
            arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.75},
        )

    ax1.set_xscale("log")
    ax1.set_xlim(x_grid[0] * 0.85, x_grid[-1] * 1.18)
    ax1.set_ylim(int(np.floor(elo_cutoff)) - 12, int(np.ceil(df["Arena Score"].max())) + 34)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}"))
    ax1.set_xlabel("Cost per task (USD, log scale)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Arena score (Elo)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"{label} value • ≥{elo_cutoff:.1f} Elo • {len(df)} settings", fontsize=11, fontweight="bold", pad=10
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.6, ncol=2, framealpha=0.95)

    ranked = df.sort_values(value, ascending=False).iloc[::-1]
    labels = [
        f"{r.Model} ({r.Effort}) [{'O' if r.Source == 'Observed' else 'E'}]" for _, r in ranked.iterrows()
    ]
    vals = ranked[value].to_numpy()
    y_pos = np.arange(len(ranked))
    bars = ax2.barh(y_pos, vals, color=np.where(vals >= 0, "#0D9488", "#E11D48"), height=0.65)
    ax2.bar_label(bars, labels=[f"{v:+.1f}" for v in vals], padding=4, fontsize=7.7)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.set_yticks(y_pos, labels, fontsize=7.8)
    pad = max(np.ptp(vals) * 0.18, 5)
    ax2.set_xlim(min(0, vals.min()) - pad, max(0, vals.max()) + pad)
    ax2.set_xlabel("Elo above or below the fitted frontier", fontsize=10.5, fontweight="bold")
    ax2.set_title("Value ranking   •   O = Observed   E = Estimated", fontsize=11, fontweight="bold", pad=10)
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    signed = "+0.0;-0.0;0.0"
    num_formats = {
        "AA Cost": "$#,##0.00",
        "Arena Cost": "$#,##0.00",
        "Sub_Cost": "$#,##0.0000",
        "Rank_Shift_vs_API": "+0;-0;0",
        "Subsidy_Multiplier": '0.0"x"',
        **{f"Sub_Mult_{t}": '0.0"x"' for t in [20, 100, 200]},
        **{
            col: "0.0"
            for col in (
                "Pairwise_Elo_Avg",
                "Arena Score",
                "Expected Score",
                "Prediction",
                "Sub_Expected_Score",
            )
        },
        **{
            col: signed
            for col in (
                "Score Above Expected",
                "Full_SAE",
                "Obs_Frontier_SAE",
                "Error",
                "Mean_SAE",
                "Median_SAE",
                "Max_SAE",
                "Min_SAE",
                "Sub_SAE",
                "SAE_20",
                "SAE_100",
                "SAE_200",
                "API_Mean_SAE",
                "Sub_Mean_SAE",
                "Sub_Median_SAE",
                "Sub_Max_SAE",
            )
        },
    }
    cost_cols = {"Arena Cost"}
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        writer.book.calculation.calcMode = "autoNoTable"
        writer.book.calculation.iterate = True
        writer.book.calculation.iterateCount = 100
        writer.book.calculation.iterateDelta = 0.001
        writer.book.calculation.fullCalcOnLoad = True
        for sheet_name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=sheet_name, index=False)
            ws = writer.sheets[sheet_name]
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            for col_idx, col_name in enumerate(frame.columns, start=1):
                col_letter = get_column_letter(col_idx)
                fmt = num_formats.get(col_name)
                if fmt:
                    for r_idx in range(2, len(frame) + 2):
                        cell = ws[f"{col_letter}{r_idx}"]
                        if (
                            col_name in cost_cols
                            and isinstance(cell.value, (int, float))
                            and 0 < cell.value < 0.10
                        ):
                            cell.number_format = "$#,##0.0000"
                        elif (
                            col_name == "Arena Score"
                            and isinstance(cell.value, (int, float))
                            and abs(cell.value - round(cell.value)) < 1e-6
                        ):
                            cell.number_format = "0"
                        else:
                            cell.number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    frame[col_name].fillna("").astype(str).map(len).max() if len(frame) else 0,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = load_merged_dataset()
    df, _ = fit_imputation_model(raw)
    holdouts = run_imputation_loocv(raw)
    errors = holdouts["Error"]
    print(
        f"{len(errors)} holdouts across {holdouts.Model.nunique()} models, "
        f"RMSE {np.sqrt((errors**2).mean()):.2f}, MAE {errors.abs().mean():.2f}"
    )

    cohort, cutoff = active_cohort(df)
    ranked, fit = rank_settings(cohort)
    print(f"{len(ranked)} settings at ≥{cutoff:.1f} Elo")
    evaluate_point_frontier_diagnostics(ranked, fit)
    cols = [
        "Rank",
        "Model",
        "Effort",
        "Arena Cost",
        "Arena Score",
        "Expected Score",
        "Score Above Expected",
        "Pareto",
        "Source",
        "Cost Source",
        "Provider",
        "Analytical_Quality_Elo",
        "Presentation_Elo",
        "Pairwise_Elo_Avg",
        "AA Cost",
    ]
    out = ranked[cols]
    print(out.iloc[:10, :8].round(3).to_string(index=False))
    providers = (
        ranked.groupby("Provider")["Score Above Expected"]
        .agg(Configs="count", Mean_SAE="mean", Median_SAE="median", Max_SAE="max", Min_SAE="min")
        .sort_values("Mean_SAE", ascending=False)
        .reset_index()
    )
    write_formatted_workbook(
        OUTPUT_DIR / "arena_score_vs_cost_ranking.xlsx",
        {
            "Ranking": out,
            "Pareto Frontier": out[out.Pareto].sort_values("Arena Cost"),
            "Provider Summary": providers,
            "Observed Sensitivity": observed_sensitivity_check(ranked),
            "Effort Holdouts": holdouts,
        },
    )
    save_chart(ranked, fit, OUTPUT_DIR / "arena_score_vs_cost_ranking.png", cutoff)


if __name__ == "__main__":
    main()
