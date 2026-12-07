"""
Tokenomics: Arena Score vs. Arena Cost Value Analysis.

Reproduces the full 93-configuration dataset (36 observed + 57 imputed from
Artificial Analysis benchmarks), evaluates candidate cost-to-score curves,
computes Score Above Expected (Elo residual) and the Pareto frontier, and
writes ranked outputs and charts to ./outputs/.
"""

from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.model_selection import KFold
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Artificial Analysis vs. Arena Score and Cost.xlsx"
OUTPUT_DIR = ROOT / "outputs"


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


def power_law(cost: np.ndarray, a: float, b: float, p: float) -> np.ndarray:
    return a + b * (cost ** p)


def impute_missing_arena_values(df: pd.DataFrame) -> pd.DataFrame:
    """Impute missing Arena Score and Arena Cost from Artificial Analysis anchors."""
    df = df.copy()
    df["Provider"] = df["Model"].apply(get_provider)
    df["PGrp"] = df["Provider"].where(
        df["Provider"].isin(["Anthropic", "OpenAI", "Google"]), "Other"
    )

    obs = df[df["Arena Score"].notna()].copy()
    obs["log_AA_Cost"] = np.log(obs["AA Cost"])
    obs["log_Arena_Cost"] = np.log(obs["Arena Cost"])

    # 1. Within-model fixed-effects slope + shrunk LMM slopes by provider group
    col_key = 'Q("AA Score")'
    fe_score = smf.ols('Q("Arena Score") ~ Q("AA Score") + C(Model)', data=obs).fit()
    beta_fe = fe_score.params[col_key]

    lmm_score = smf.mixedlm(
        'Q("Arena Score") ~ Q("AA Score") * C(PGrp)', data=obs, groups=obs["Model"]
    ).fit()
    b_anth_lmm = lmm_score.params[col_key]
    b_goog_lmm = b_anth_lmm + lmm_score.params['Q("AA Score"):C(PGrp)[T.Google]']
    b_oai_lmm = b_anth_lmm + lmm_score.params['Q("AA Score"):C(PGrp)[T.OpenAI]']

    n_anth = (obs["Provider"] == "Anthropic").sum()
    n_goog = (obs["Provider"] == "Google").sum()
    n_oai = (obs["Provider"] == "OpenAI").sum()

    slopes = {
        "Anthropic": (n_anth / (n_anth + 4)) * b_anth_lmm + (4 / (n_anth + 4)) * beta_fe,
        "Google": (n_goog / (n_goog + 4)) * b_goog_lmm + (4 / (n_goog + 4)) * beta_fe,
        "OpenAI": (n_oai / (n_oai + 4)) * b_oai_lmm + (4 / (n_oai + 4)) * beta_fe,
        "Other": beta_fe,
    }

    # 2. Within-model log-log cost elasticity (excluding Arena Cost < $0.04)
    obs_clean = obs[obs["Arena Cost"] >= 0.04].copy()
    fe_cost = smf.ols("log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_clean).fit()
    beta_cost = fe_cost.params["log_AA_Cost"]

    print("Imputation slopes (Elo per AA point):", {k: round(v, 3) for k, v in slopes.items()})
    print(f"Imputation cost elasticity (beta_cost): {beta_cost:.4f}\n")

    est_scores, est_costs, sources = [], [], []
    for _, row in df.iterrows():
        if pd.notna(row["Arena Score"]):
            est_scores.append(row["Arena Score"])
            est_costs.append(row["Arena Cost"])
            sources.append("Observed")
            continue

        model = row["Model"]
        slope = slopes[row["PGrp"]]
        aa = row["AA Score"]
        aa_cost = row["AA Cost"]

        anc = obs[obs["Model"] == model].sort_values("AA Score")
        if aa > anc["AA Score"].min() and aa < anc["AA Score"].max():
            below = anc[anc["AA Score"] <= aa].iloc[-1]
            above = anc[anc["AA Score"] >= aa].iloc[0]
            frac = (aa - below["AA Score"]) / (above["AA Score"] - below["AA Score"])
            s_pred = below["Arena Score"] + frac * (above["Arena Score"] - below["Arena Score"])
            src = "Interpolated"
        else:
            nearest = anc.iloc[(anc["AA Score"] - aa).abs().argsort()[:1]].iloc[0]
            s_pred = nearest["Arena Score"] + slope * (aa - nearest["AA Score"])
            src = "Extrapolated"

        anc_c = anc[anc["Arena Cost"] >= 0.04].sort_values("AA Cost")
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

    df["Arena Score"] = est_scores
    df["Arena Cost"] = est_costs
    df["Source"] = sources
    return df


def evaluate_models(df: pd.DataFrame) -> tuple[np.ndarray, pd.DataFrame]:
    """Compare candidate functional forms and return the fitted Power-Law parameters."""
    x = df["Arena Cost"].values
    lx = np.log(x)
    y = df["Arena Score"].values
    n = len(y)

    results = []
    # Linear
    results.append(("Linear (Cost)", 2, np.polyval(np.polyfit(x, y, 1), x)))
    # Semi-Log
    results.append(("Semi-Log: a + b*ln(C)", 2, np.polyval(np.polyfit(lx, y, 1), lx)))
    # Log-Quadratic
    results.append(("Log-Quadratic: poly2(ln C)", 3, np.polyval(np.polyfit(lx, y, 2), lx)))
    # Log-Cubic
    results.append(("Log-Cubic: poly3(ln C)", 4, np.polyval(np.polyfit(lx, y, 3), lx)))
    # Shifted Log
    def shifted_log(c, a, b, shift):
        return a + b * np.log(c + shift)
    popt_sl, _ = curve_fit(
        shifted_log, x, y, p0=[1180, 70, 0.05], bounds=([-np.inf, 0, 1e-6], [np.inf, np.inf, 10])
    )
    results.append((f"Shifted Log: a + b*ln(C+{popt_sl[2]:.3f})", 3, shifted_log(x, *popt_sl)))
    # Power Law
    popt_pow, pcov_pow = curve_fit(
        power_law, x, y, p0=[885, 300, 0.16], bounds=([-np.inf, 0, 0.01], [np.inf, np.inf, 1.5])
    )
    results.append((f"Power Law: a + b*C^{popt_pow[2]:.3f}", 3, power_law(x, *popt_pow)))
    # Huber Robust Semi-Log
    rlm_lin = sm.RLM(y, sm.add_constant(lx), M=sm.robust.norms.HuberT()).fit()
    results.append(("Huber Robust Semi-Log", 2, rlm_lin.predict(sm.add_constant(lx))))

    # 10-fold CV for top candidates
    kf = KFold(n_splits=10, shuffle=True, random_state=42)
    cv_err = {"Semi-Log": [], "Log-Quad": [], "Power-Law": []}
    for tr, te in kf.split(x):
        cv_err["Semi-Log"].extend((y[te] - np.polyval(np.polyfit(lx[tr], y[tr], 1), lx[te])) ** 2)
        cv_err["Log-Quad"].extend((y[te] - np.polyval(np.polyfit(lx[tr], y[tr], 2), lx[te])) ** 2)
        pp, _ = curve_fit(
            power_law,
            x[tr],
            y[tr],
            p0=[900, 300, 0.16],
            bounds=([-np.inf, 0, 0.01], [np.inf, np.inf, 1.5]),
        )
        cv_err["Power-Law"].extend((y[te] - power_law(x[te], *pp)) ** 2)

    rows = []
    tss = np.sum((y - y.mean()) ** 2)
    for name, k, yh in results:
        rss = np.sum((y - yh) ** 2)
        r2 = 1 - rss / tss
        adj_r2 = 1 - (1 - r2) * (n - 1) / (n - k)
        rmse = np.sqrt(rss / n)
        mae = np.mean(np.abs(y - yh))
        aic = n * np.log(rss / n) + 2 * k
        rows.append(
            {"Model": name, "k": k, "R2": r2, "AdjR2": adj_r2, "RMSE": rmse, "MAE": mae, "AIC": aic}
        )

    diag_df = pd.DataFrame(rows)
    print("=== Candidate Functional Forms (n = 93) ===")
    print(diag_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n10-Fold CV RMSE:")
    for k, v in cv_err.items():
        print(f"  {k:12s}: {np.sqrt(np.mean(v)):.2f}")

    perr = np.sqrt(np.diag(pcov_pow))
    print(
        f"\nPower-Law Fit: Expected Score = {popt_pow[0]:.2f} + "
        f"{popt_pow[1]:.2f} * Cost^{popt_pow[2]:.4f}"
    )
    print(f"Std Errors: a +/- {perr[0]:.2f}, b +/- {perr[1]:.2f}, p +/- {perr[2]:.4f}\n")
    return popt_pow, diag_df


def compute_pareto(df: pd.DataFrame) -> pd.Series:
    df_sorted = df.sort_values(["Arena Cost", "Arena Score"], ascending=[True, False])
    pareto_idx = []
    best_score = -np.inf
    for idx, row in df_sorted.iterrows():
        if row["Arena Score"] > best_score:
            pareto_idx.append(idx)
            best_score = row["Arena Score"]
    return df.index.isin(pareto_idx)


def save_chart(df: pd.DataFrame, popt: np.ndarray, out_path: Path) -> None:
    rmse = np.sqrt(np.mean(df["Score Above Expected"] ** 2))
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost")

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

    # --- Panel 1: Arena Score vs Arena Cost ---
    x_grid = np.geomspace(0.009, 22, 300)
    y_grid = power_law(x_grid, *popt)
    ax1.fill_between(
        x_grid,
        y_grid - rmse,
        y_grid + rmse,
        color="#CBD5E1",
        alpha=0.35,
        label=f"±1 RMSE Band (±{rmse:.0f} Elo)",
    )
    ax1.plot(
        x_grid,
        y_grid,
        color="#1E293B",
        linewidth=2.2,
        label=f"Power-Law Expected\n({popt[0]:.1f} + {popt[1]:.1f}·C^{popt[2]:.3f})",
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
        ("Claude Fable 5.2", "max", (-10, 10), "right"),
        ("Claude Fable 5.2", "high", (-10, 8), "right"),
        ("Claude Fable 5.2", "medium", (-10, 8), "right"),
        ("Gemini 4 Neon", "medium", (-10, 10), "right"),
        ("Gemini 4 Neon", "xhigh", (10, -2), "left"),
        ("GPT-6.1 Sol", "medium", (-12, 10), "right"),
        ("Muse Ember", "max", (4, 22), "left"),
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
        "Arena Score vs. Cost: Power-Law Expected Curve (n = 93)",
        fontsize=12.5,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.8, ncol=2, framealpha=0.95)

    # --- Panel 2: Top 15 & Bottom 10 ---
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
    ax2.text(
        -168, 9.75, "Top 15 Outperformers ↑", fontsize=8.2, color="#0F766E", ha="left", va="bottom", fontweight="bold"
    )
    ax2.text(
        155, 9.25, "Bottom 10 Underperformers ↓", fontsize=8.2, color="#BE123C", ha="right", va="top", fontweight="bold"
    )

    for i, v in enumerate(vals):
        if v >= 0:
            ax2.text(v + 3.5, i, f"+{v:.1f}", va="center", ha="left", fontsize=8.0, color="#0F172A", fontweight="bold")
        else:
            ax2.text(v - 3.5, i, f"{v:.1f}", va="center", ha="right", fontsize=8.0, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.2)
    ax2.set_xlim(-175, 162)
    ax2.set_xlabel("Score Above Expected (Elo)", fontsize=11, fontweight="bold")
    ax2.set_title(
        "Top 15 & Bottom 10 by Value Residual\n[O = Observed, E = Estimated]",
        fontsize=12.5,
        fontweight="bold",
        pad=10,
    )
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55)

    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_excel(DATA_PATH, sheet_name="Sheet1")
    df = impute_missing_arena_values(df)
    popt, _ = evaluate_models(df)

    df["Expected Score"] = power_law(df["Arena Cost"].values, *popt)
    df["Score Above Expected"] = df["Arena Score"] - df["Expected Score"]
    df["Pareto"] = compute_pareto(df)

    ranked = df.sort_values("Score Above Expected", ascending=False).reset_index(drop=True)
    ranked.insert(0, "Rank", ranked.index + 1)

    csv_cols = [
        "Rank",
        "Model",
        "Provider",
        "Effort",
        "AA Score",
        "AA Cost",
        "Arena Cost",
        "Arena Score",
        "Expected Score",
        "Score Above Expected",
        "Source",
        "Pareto",
    ]
    csv_out = ranked[csv_cols].copy()
    csv_out["Expected Score"] = csv_out["Expected Score"].round(1)
    csv_out["Score Above Expected"] = csv_out["Score Above Expected"].round(1)

    pareto_out = csv_out[csv_out["Pareto"]].sort_values("Arena Cost").reset_index(drop=True)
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
            "Ranking": csv_out,
            "Pareto Frontier": pareto_out,
            "Provider Summary": prov_out,
        },
    )

    chart_path = OUTPUT_DIR / "arena_score_vs_cost_ranking.png"
    save_chart(df, popt, chart_path)

    print(f"Wrote {xlsx_path.relative_to(ROOT)}")
    print(f"Wrote {chart_path.relative_to(ROOT)}")


def write_formatted_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(bold=True, color="FFFFFF")
    num_formats = {
        "AA Cost": "$#,##0.00",
        "Arena Cost": "$#,##0.00",
        "Arena Score": "0",
        "Expected Score": "0.0",
        "Score Above Expected": "+0.0;-0.0;0.0",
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
                ws.column_dimensions[col_letter].width = min(max_len + 4, 40)


if __name__ == "__main__":
    main()
