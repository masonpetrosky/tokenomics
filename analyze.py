"""
Tokenomics: Arena Score vs. Arena Cost Value Analysis.

Reproduces the full configuration dataset (observed Arena rows + imputed rows
from Artificial Analysis benchmarks), computes imputation uncertainty (SE) and
prompt-cached coding-agent cost estimates, fits the Pareto-frontier curve via
AICc selection across strictly monotone concave families (plus an observed-only
sensitivity check), and exports formatted Excel workbooks and charts to ./outputs/.
"""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import KFold
import statsmodels.formula.api as smf

from frontier import (
    FrontierFit,
    compute_aicc,
    fit_boxcox,
    fit_semilog,
    fit_shifted_log,
    select_best_frontier,
)

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Artificial Analysis vs. Arena Score and Cost.xlsx"
OUTPUT_DIR = ROOT / "outputs"

# Coding-agent prompt-caching assumptions (85% input / 15% output tokens, 5:1 out/in price ratio)
INPUT_COST_SHARE = 0.85 / (0.85 + 5.0 * 0.15)  # 0.53125
OUTPUT_COST_SHARE = 1.0 - INPUT_COST_SHARE     # 0.46875
DEFAULT_CACHE_HIT_RATE = 0.90
PROVIDER_CACHE_DISCOUNT = {
    "Anthropic": 0.95,
    "Google": 0.95,
    "OpenAI": 0.95,
    "DeepSeek": 0.90,
    "xAI": 0.90,
    "Muse": 0.90,
    "GLM": 0.90,
    "Other": 0.90,
}

# Arena reports costs to $0.01; uniform rounding half-width is $0.005 (SD = 0.005 / sqrt(3))
ARENA_COST_FLOOR = 0.01
ROUNDING_SD_USD = 0.005 / np.sqrt(3.0)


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


def compute_cached_cost(api_cost: float, provider: str, hit_rate: float = DEFAULT_CACHE_HIT_RATE) -> float:
    disc = PROVIDER_CACHE_DISCOUNT.get(provider, 0.90)
    mult = OUTPUT_COST_SHARE + INPUT_COST_SHARE * ((1.0 - hit_rate) + hit_rate * (1.0 - disc))
    return api_cost * mult


def impute_missing_arena_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Impute missing Arena Score, Arena Cost, and score uncertainty (SE).

    Score imputation:
      - Interpolated linearly by AA Score between flanking observed anchors of the same model.
      - Extrapolated otherwise from the nearest same-model anchor using inverse-variance
        precision-weighted Empirical Bayes pooling of each provider group's LMM slope
        with the pure within-model fixed-effects slope (guarding against between-model
        confounding while capturing provider-level scaling heterogeneity).

    Cost imputation:
      - Log-linearly interpolated between flanking uncensored same-model anchors (> $0.01).
      - Extrapolated otherwise via within-model log-log cost elasticity estimated by
        iterated inverse-variance Weighted Least Squares (WLS) on uncensored rows (> $0.01),
        weighting each row by 1 / (sigma_model^2 + sigma_round^2) where sigma_round =
        (0.005 / sqrt(3)) / Arena_Cost captures 2-decimal dollar rounding variance.
    """
    df = df.copy()
    df["Provider"] = df["Model"].apply(get_provider)
    df["PGrp"] = df["Provider"].where(
        df["Provider"].isin(["Anthropic", "OpenAI", "Google"]), "Other"
    )

    obs = df[df["Arena Score"].notna()].copy()
    obs["log_AA_Cost"] = np.log(obs["AA Cost"])
    obs["log_Arena_Cost"] = np.log(obs["Arena Cost"])

    # 1. Within-model FE slope + precision-weighted EB pooling with provider-group LMM slopes
    col_key = 'Q("AA Score")'
    fe_score = smf.ols('Q("Arena Score") ~ Q("AA Score") + C(Model)', data=obs).fit()
    beta_fe = float(fe_score.params[col_key])
    var_fe = float(fe_score.bse[col_key] ** 2)
    fe_resid_sd = float(np.sqrt(fe_score.mse_resid))

    lmm_score = smf.mixedlm(
        'Q("Arena Score") ~ Q("AA Score") * C(PGrp)', data=obs, groups=obs["Model"]
    ).fit()
    cov = lmm_score.cov_params()

    slopes: dict[str, float] = {}
    slope_ses: dict[str, float] = {}
    shrink_weights: dict[str, float] = {}
    for pg in ["Anthropic", "Google", "OpenAI", "Other"]:
        if pg == "Other":
            # 'Other' aggregates heterogeneous labs; use pure within-model FE slope
            slopes[pg] = beta_fe
            slope_ses[pg] = float(np.sqrt(var_fe))
            shrink_weights[pg] = 0.0
            continue
        if pg == "Anthropic":
            b_lmm = float(lmm_score.params[col_key])
            var_lmm = float(cov.loc[col_key, col_key])
        else:
            inter = f'Q("AA Score"):C(PGrp)[T.{pg}]'
            b_lmm = float(lmm_score.params[col_key] + lmm_score.params[inter])
            var_lmm = float(
                cov.loc[col_key, col_key]
                + cov.loc[inter, inter]
                + 2.0 * cov.loc[col_key, inter]
            )
        # Inverse-variance precision weighting between provider LMM and within-model FE
        w_lmm = (1.0 / var_lmm) / (1.0 / var_lmm + 1.0 / var_fe)
        slopes[pg] = w_lmm * b_lmm + (1.0 - w_lmm) * beta_fe
        # Conservative SE (weighted variance without assuming FE/LMM independence)
        slope_ses[pg] = float(np.sqrt(w_lmm * var_lmm + (1.0 - w_lmm) * var_fe))
        shrink_weights[pg] = w_lmm

    # 2. Uncensored WLS log-log cost elasticity (excluding left-censored $0.01 display floor)
    obs_uncens = obs[obs["Arena Cost"] > ARENA_COST_FLOOR].copy()
    fe_cost_init = smf.ols("log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens).fit()
    sigma_model = max(float(np.sqrt(fe_cost_init.mse_resid)), 0.05)
    sig_round = ROUNDING_SD_USD / obs_uncens["Arena Cost"].values
    for _ in range(5):
        weights = 1.0 / (sigma_model ** 2 + sig_round ** 2)
        wls_cost = smf.wls(
            "log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens, weights=weights
        ).fit()
        hi_mask = obs_uncens["Arena Cost"].values >= 0.10
        hi_dof = max(int(hi_mask.sum()) - int(obs_uncens.loc[hi_mask, "Model"].nunique()) - 1, 1)
        sigma_model = max(float(np.sqrt(np.sum(wls_cost.resid.values[hi_mask] ** 2) / hi_dof)), 0.05)

    beta_cost = float(wls_cost.params["log_AA_Cost"])
    beta_cost_se = float(wls_cost.bse["log_AA_Cost"])

    print("Imputation slopes (precision-weighted EB, Elo per AA point):", {k: round(v, 3) for k, v in slopes.items()})
    print("  LMM shrinkage weights:", {k: round(v, 3) for k, v in shrink_weights.items()})
    print(f"  Within-model FE slope: {beta_fe:.3f} +/- {np.sqrt(var_fe):.3f} Elo/AA, resid SD: {fe_resid_sd:.2f} Elo")
    print(
        f"Uncensored WLS cost elasticity (> ${ARENA_COST_FLOOR:.2f}, n={len(obs_uncens)}): "
        f"beta_cost = {beta_cost:.4f} +/- {beta_cost_se:.4f}\n"
    )

    est_scores, est_costs, sources, score_ses = [], [], [], []
    for _, row in df.iterrows():
        if pd.notna(row["Arena Score"]):
            est_scores.append(row["Arena Score"])
            est_costs.append(row["Arena Cost"])
            sources.append("Observed")
            score_ses.append(0.0)
            continue

        model = row["Model"]
        slope = slopes[row["PGrp"]]
        slope_se = slope_ses[row["PGrp"]]
        aa = row["AA Score"]
        aa_cost = row["AA Cost"]

        anc = obs[obs["Model"] == model].sort_values("AA Score")
        if aa > anc["AA Score"].min() and aa < anc["AA Score"].max():
            below = anc[anc["AA Score"] <= aa].iloc[-1]
            above = anc[anc["AA Score"] >= aa].iloc[0]
            frac = (aa - below["AA Score"]) / (above["AA Score"] - below["AA Score"])
            s_pred = below["Arena Score"] + frac * (above["Arena Score"] - below["Arena Score"])
            src = "Interpolated"
            se = fe_resid_sd * np.sqrt(max(frac * (1.0 - frac), 0.1))
        else:
            nearest = anc.iloc[(anc["AA Score"] - aa).abs().argsort()[:1]].iloc[0]
            delta_aa = aa - nearest["AA Score"]
            s_pred = nearest["Arena Score"] + slope * delta_aa
            src = "Extrapolated"
            se = np.sqrt(fe_resid_sd ** 2 + (slope_se * abs(delta_aa)) ** 2)

        anc_c = anc[anc["Arena Cost"] > ARENA_COST_FLOOR].sort_values("AA Cost")
        if len(anc_c) == 0:
            anc_c = anc.sort_values("AA Cost")

        if aa_cost > anc_c["AA Cost"].min() and aa_cost < anc_c["AA Cost"].max():
            below = anc_c[anc_c["AA Cost"] <= aa_cost].iloc[-1]
            above = anc_c[anc_c["AA Cost"] >= aa_cost].iloc[0]
            frac = (np.log(aa_cost) - np.log(below["AA Cost"])) / (
                np.log(above["AA Cost"]) - np.log(below["AA Cost"])
            )
            c_pred = np.exp(
                np.log(below["Arena Cost"])
                + frac * (np.log(above["Arena Cost"]) - np.log(below["Arena Cost"]))
            )
        else:
            nearest = anc_c.iloc[
                (np.log(anc_c["AA Cost"]) - np.log(aa_cost)).abs().argsort()[:1]
            ].iloc[0]
            c_pred = nearest["Arena Cost"] * (aa_cost / nearest["AA Cost"]) ** beta_cost

        est_scores.append(round(s_pred))
        est_costs.append(round(c_pred, 2))
        sources.append(src)
        score_ses.append(round(float(se), 1))

    df["Arena Score"] = est_scores
    df["Arena Cost"] = est_costs
    df["Source"] = sources
    df["Score_SE"] = score_ses
    df["Cached Cost (90% Hit)"] = [
        round(compute_cached_cost(c, p), 2) for c, p in zip(df["Arena Cost"], df["Provider"])
    ]
    return df


def compute_pareto(df: pd.DataFrame) -> pd.Series:
    df_sorted = df.sort_values(["Arena Cost", "Arena Score"], ascending=[True, False])
    pareto_idx = []
    best_score = -np.inf
    for idx, row in df_sorted.iterrows():
        if row["Arena Score"] > best_score:
            pareto_idx.append(idx)
            best_score = row["Arena Score"]
    return df.index.isin(pareto_idx)


def evaluate_models(df: pd.DataFrame) -> tuple[FrontierFit, pd.DataFrame]:
    """Compare candidate functional forms on the Pareto frontier and select the best monotone-concave fit via AICc."""
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost").copy()
    x = pareto_df["Arena Cost"].values
    lx = np.log(x)
    y = pareto_df["Arena Score"].values
    n = len(y)
    tss = float(np.sum((y - y.mean()) ** 2))

    best_fit, monotone_cands = select_best_frontier(x, y)

    # Diagnostic baselines (Linear + unconstrained polynomials for comparison only)
    diag_rows = []
    for cand in monotone_cands:
        diag_rows.append(
            {
                "Model": f"{cand.name}: {cand.equation}",
                "k_reg": cand.k_reg,
                "Monotone": "Yes",
                "R2": cand.r2,
                "AdjR2": cand.adj_r2,
                "RMSE": cand.rmse,
                "MAE": cand.mae,
                "AIC": cand.aic,
                "AICc": cand.aicc,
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
        aic, aicc = compute_aicc(rss, n, k_reg)
        diag_rows.append(
            {
                "Model": name,
                "k_reg": k_reg,
                "Monotone": mono,
                "R2": r2,
                "AdjR2": adj_r2,
                "RMSE": float(np.sqrt(rss / n)),
                "MAE": float(np.mean(np.abs(y - yh))),
                "AIC": aic,
                "AICc": aicc,
            }
        )

    diag_df = pd.DataFrame(diag_rows).sort_values("AICc").reset_index(drop=True)

    # Leave-One-Out CV RMSE across monotone-concave candidates
    kf = KFold(n_splits=n)
    cv_err = {"Semi-Log": [], "Box-Cox": [], "Shifted-Log": [], "Log-Quad": []}
    for tr, te in kf.split(x):
        cv_err["Semi-Log"].extend((y[te] - fit_semilog(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Box-Cox"].extend((y[te] - fit_boxcox(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Shifted-Log"].extend((y[te] - fit_shifted_log(x[tr], y[tr]).predict(x[te])) ** 2)
        cv_err["Log-Quad"].extend((y[te] - np.polyval(np.polyfit(lx[tr], y[tr], 2), lx[te])) ** 2)

    print(f"=== Candidate Functional Forms on Pareto Frontier (n = {n}) ===")
    print(diag_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\nLeave-One-Out CV RMSE (Frontier):")
    for k, v in cv_err.items():
        print(f"  {k:12s}: {np.sqrt(np.mean(v)):.2f}")

    print(
        f"\nSelected Frontier Model (min AICc among monotone concave): "
        f"{best_fit.name} [{best_fit.equation}] "
        f"(R2 = {best_fit.r2:.4f}, RMSE = {best_fit.rmse:.2f}, AICc = {best_fit.aicc:.2f})\n"
    )
    return best_fit, diag_df


def observed_sensitivity_check(df: pd.DataFrame, full_fit: FrontierFit) -> pd.DataFrame:
    """Compare AICc-selected frontier fit on observed-only rows vs full dataset frontier."""
    obs = df[df["Source"] == "Observed"].copy()
    obs["Obs_Pareto"] = compute_pareto(obs)
    obs_par = obs[obs["Obs_Pareto"]].sort_values("Arena Cost").copy()

    obs_fit, obs_cands = select_best_frontier(
        obs_par["Arena Cost"].values, obs_par["Arena Score"].values
    )

    obs["Full_Frontier_SAE"] = obs["Arena Score"] - full_fit.predict(obs["Arena Cost"].values)
    obs["Obs_Frontier_SAE"] = obs["Arena Score"] - obs_fit.predict(obs["Arena Cost"].values)
    rho, _ = spearmanr(obs["Full_Frontier_SAE"], obs["Obs_Frontier_SAE"])

    print(f"=== Observed-Only Frontier Sensitivity (n = {len(obs)} obs, {len(obs_par)} obs-frontier) ===")
    for c in obs_cands:
        tag = " <-- selected" if c.kind == obs_fit.kind else ""
        print(f"  {c.name:16s}: {c.equation} [R2={c.r2:.4f}, RMSE={c.rmse:.1f}, AICc={c.aicc:.2f}]{tag}")
    print(f"  Spearman rank correlation (Full vs Obs-Only Frontier residuals on n={len(obs)}): {rho:.4f}\n")

    sens = obs.sort_values("Obs_Frontier_SAE", ascending=False)[
        [
            "Model",
            "Provider",
            "Effort",
            "Arena Cost",
            "Arena Score",
            "Full_Frontier_SAE",
            "Obs_Frontier_SAE",
            "Obs_Pareto",
        ]
    ].copy()
    sens["Full_Frontier_SAE"] = sens["Full_Frontier_SAE"].round(1)
    sens["Obs_Frontier_SAE"] = sens["Obs_Frontier_SAE"].round(1)
    sens.insert(0, "Obs_Rank", range(1, len(sens) + 1))
    return sens


def save_chart(df: pd.DataFrame, fit: FrontierFit, out_path: Path) -> None:
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost")
    frontier_rmse = fit.rmse

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16.5, 7.8), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("white")

    colors = {
        "Anthropic": "#D95F02",
        "Google": "#1B78D0",
        "OpenAI": "#1B9E77",
        "Other": "#7570B3",
    }

    x_grid = np.geomspace(0.009, 22, 300)
    y_grid = fit.predict(x_grid)
    ax1.fill_between(
        x_grid,
        y_grid - frontier_rmse,
        y_grid + frontier_rmse,
        color="#CBD5E1",
        alpha=0.35,
        label=f"±1 Frontier RMSE (±{frontier_rmse:.0f} Elo)",
    )
    ax1.plot(
        x_grid,
        y_grid,
        color="#1E293B",
        linewidth=2.2,
        label=f"Frontier {fit.name}\n({fit.equation})",
    )
    ax1.plot(
        pareto_df["Arena Cost"],
        pareto_df["Arena Score"],
        color="#0F766E",
        linestyle="--",
        linewidth=1.4,
        alpha=0.85,
        label=f"Pareto Frontier ({len(pareto_df)} configs)",
    )

    for pgrp, col in colors.items():
        sub_obs = df[(df["PGrp"] == pgrp) & (df["Source"] == "Observed")]
        sub_est = df[(df["PGrp"] == pgrp) & (df["Source"] != "Observed")]
        ax1.scatter(
            sub_obs["Arena Cost"],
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
            sub_est["Arena Cost"],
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

    callouts = [
        ("Claude Fable 5.2", "max", (-2, -36), "center"),
        ("Claude Fable 5.2", "high", (-10, 8), "right"),
        ("Claude Fable 5.2", "medium", (-10, 8), "right"),
        ("Gemini 4 Neon", "medium", (-10, 10), "right"),
        ("Gemini 4 Neon", "xhigh", (10, -2), "left"),
        ("GPT-6.1 Sol", "medium", (-12, 10), "right"),
        ("Muse Ember 1.1", "max", (6, 20), "left"),
        ("Claude Opus 5", "max", (-10, -14), "right"),
        ("Grok 4.7", "xhigh", (10, -2), "left"),
    ]
    for m_name, eff, offset, ha in callouts:
        r = df[(df["Model"] == m_name) & (df["Effort"] == eff)].iloc[0]
        short_label = f"{m_name} ({eff})\n{r['Score Above Expected']:+.0f} Elo"
        ax1.annotate(
            short_label,
            xy=(r["Arena Cost"], r["Arena Score"]),
            xytext=offset,
            textcoords="offset points",
            fontsize=8.0,
            fontweight="bold" if abs(r["Score Above Expected"]) > 90 else "normal",
            color="#0F172A",
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.75),
        )

    ax1.set_xscale("log")
    ax1.set_xlim(0.008, 25)
    ax1.set_ylim(985, 1468)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}"))
    ax1.set_xlabel("Arena Cost (USD, log scale)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Arena Score (Elo)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"Arena Score vs. Cost: Pareto-Frontier Curve (n = {len(df)}, {len(pareto_df)} Frontier)",
        fontsize=12.2,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.8, ncol=2, framealpha=0.95)

    ranked = df.sort_values("Score Above Expected", ascending=False).reset_index(drop=True)
    comb = pd.concat([ranked.head(15), ranked.tail(10)]).iloc[::-1]

    labels = [
        f"{r['Model']} ({r['Effort']}) [{'O' if r['Source'] == 'Observed' else 'E'}]"
        for _, r in comb.iterrows()
    ]
    vals = comb["Score Above Expected"].values
    bar_colors = ["#0D9488" if v >= 0 else "#E11D48" for v in vals]

    y_pos = np.arange(len(comb))
    ax2.barh(y_pos, vals, color=bar_colors, height=0.70, alpha=0.9)
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.axhline(9.5, color="#94A3B8", linestyle="--", linewidth=1.0)
    x_left = min(-300.0, float(vals.min()) - 56.0)
    x_right = max(118.0, float(vals.max()) + 65.0)
    ax2.text(
        x_left + 10, 9.75, "Top 15 vs. Frontier ↑", fontsize=8.2, color="#0F766E", ha="left", va="bottom", fontweight="bold"
    )
    ax2.text(
        x_right - 6, 9.25, "Bottom 10 vs. Frontier ↓", fontsize=8.2, color="#BE123C", ha="right", va="top", fontweight="bold"
    )

    for i, v in enumerate(vals):
        if v >= 0:
            ax2.text(v + 3.5, i, f"+{v:.1f}", va="center", ha="left", fontsize=8.0, color="#0F172A", fontweight="bold")
        else:
            ax2.text(v - 3.5, i, f"{v:.1f}", va="center", ha="right", fontsize=8.0, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.2)
    ax2.set_xlim(x_left, x_right)
    ax2.set_xlabel("Elo Above / Below Frontier Curve", fontsize=11, fontweight="bold")
    ax2.set_title(
        "Top 15 & Bottom 10 Relative to Frontier\n[O = Observed, E = Estimated]",
        fontsize=12.2,
        fontweight="bold",
        pad=10,
    )
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    num_formats = {
        "AA Cost": "$#,##0.00",
        "Arena Cost": "$#,##0.00",
        "Cached Cost (90% Hit)": "$#,##0.00",
        "Arena Score": "0",
        "Score_SE": "0.0",
        "Expected Score": "0.0",
        "Score Above Expected": "+0.0;-0.0;0.0",
        "Full_Frontier_SAE": "+0.0;-0.0;0.0",
        "Obs_Frontier_SAE": "+0.0;-0.0;0.0",
        "Mean_SAE": "+0.0;-0.0;0.0",
        "Median_SAE": "+0.0;-0.0;0.0",
        "Max_SAE": "+0.0;-0.0;0.0",
        "Min_SAE": "+0.0;-0.0;0.0",
    }
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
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
                        ws[f"{col_letter}{r_idx}"].number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    frame[col_name].astype(str).map(len).max() if len(frame) else 0,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_excel(DATA_PATH, sheet_name="Sheet1")
    df = impute_missing_arena_values(df)
    df["Pareto"] = compute_pareto(df)
    best_fit, _ = evaluate_models(df)

    df["Expected Score"] = best_fit.predict(df["Arena Cost"].values)
    df["Score Above Expected"] = df["Arena Score"] - df["Expected Score"]

    obs_sens = observed_sensitivity_check(df, best_fit)

    ranked = df.sort_values("Score Above Expected", ascending=False).reset_index(drop=True)
    ranked.insert(0, "Rank", ranked.index + 1)

    out_cols = [
        "Rank",
        "Model",
        "Provider",
        "Effort",
        "AA Score",
        "AA Cost",
        "Arena Cost",
        "Cached Cost (90% Hit)",
        "Arena Score",
        "Score_SE",
        "Expected Score",
        "Score Above Expected",
        "Source",
        "Pareto",
    ]
    out_df = ranked[out_cols].copy()
    out_df["Expected Score"] = out_df["Expected Score"].round(1)
    out_df["Score Above Expected"] = out_df["Score Above Expected"].round(1)

    pareto_out = out_df[out_df["Pareto"]].sort_values("Arena Cost").reset_index(drop=True)
    prov_out = (
        df.groupby("Provider")
        .agg(
            Configs=("Score Above Expected", "count"),
            Mean_SAE=("Score Above Expected", "mean"),
            Median_SAE=("Score Above Expected", "median"),
            Max_SAE=("Score Above Expected", "max"),
            Min_SAE=("Score Above Expected", "min"),
        )
        .sort_values("Mean_SAE", ascending=False)
        .round(1)
        .reset_index()
    )

    xlsx_path = OUTPUT_DIR / "arena_score_vs_cost_ranking.xlsx"
    write_formatted_workbook(
        xlsx_path,
        {
            "Ranking": out_df,
            "Pareto Frontier": pareto_out,
            "Provider Summary": prov_out,
            "Observed Sensitivity": obs_sens,
        },
    )

    chart_path = OUTPUT_DIR / "arena_score_vs_cost_ranking.png"
    save_chart(df, best_fit, chart_path)

    print(f"Wrote {xlsx_path.relative_to(ROOT)}")
    print(f"Wrote {chart_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
