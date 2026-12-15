"""
Tokenomics: Arena Score vs. Arena Cost Value Analysis.

Reproduces the full 100-configuration dataset (38 observed Arena rows + 62 imputed
rows from Artificial Analysis benchmarks) using:
  1. 50/50 Standardized Composite Within-Model Fixed Effects (FE) combining full
     AA Intelligence Index (`AA Score`, verifiable reasoning) and AA-Briefcase
     `Analytical_Quality_Elo` (non-verifiable analytical quality), calibrated on
     non-micro-model observed anchors (Arena >= 1100 Elo) to eliminate micro-model
     cliff distortions while preserving full float precision.
  2. Iterated inverse-variance Weighted Least Squares (WLS) log-log cost elasticity
     on uncensored rows (> $0.01) accounting for 2-decimal dollar rounding variance.
  3. Exact predictive SE formulas for both Score and log-Cost (including anchor noise
     and parameter uncertainty), validated via zero-leakage leave-one-out CV.
  4. Rubin Multiple Imputation (M = 1,000 correlated Monte Carlo draws using
     small-sample positive-truncated Student-t slope posteriors) combined with
     Akaike-weighted (AICc) model averaging across strictly monotone concave frontier
     families (Semi-Log, Box-Cox Power Law, Shifted Log), reporting honest 95% CIs
     and P(Pareto) for every configuration.

Exports formatted Excel workbook and two-panel figure to ./outputs/.
"""

from dataclasses import dataclass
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
    AkaikeFrontier,
    compute_aicc,
    compute_pareto_mask,
    fit_akaike_frontier,
    fit_boxcox,
    fit_semilog,
    fit_shifted_log,
)

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "Artificial Analysis vs. Arena Score and Cost.xlsx"
BRIEFCASE_PATH = ROOT / "data" / "aa_briefcase_elo.csv"
OUTPUT_DIR = ROOT / "outputs"

# Arena reports costs to $0.01; uniform rounding half-width is $0.005 (SD = 0.005 / sqrt(3))
ARENA_COST_FLOOR = 0.01
ROUNDING_SD_USD = 0.005 / np.sqrt(3.0)

# Score imputation calibration floor: exclude micro-model cliff artifacts (< 1100 Elo,
# e.g. GPT-6 Luna at 1009 Elo / 659 AQ Elo) when calibrating frontier within-model slopes.
CALIBRATION_MIN_ELO = 1100.0
W_AA_BLEND = 0.50
W_AQ_BLEND = 0.50

# Rubin Multiple Imputation settings (shared across API and Subscription pipelines)
MI_DRAWS = 1000
MI_SEED = 42
# Dynamic cohort floor: >= 20% implied Elo win rate vs. current #1 model (S_max - 400*log10(4) ~= S_max - 240.8)
MIN_WIN_RATE = 0.20

# Outdated models superseded by a stronger direct successor (kept in raw Excel for
# historical completeness; excluded from active frontier & ranking cohorts).
# Note: GPT-6.1 Sol is intentionally retained because it outscores its successor GPT-6.2 Sol.
SUPERSEDED_MODELS: frozenset[str] = frozenset(
    {
        "Claude Fable 5.1",   # superseded by Claude Fable 5.2
        "Claude Opus 5",      # superseded by Claude Opus 5.5
        "Gemini 4 Argon",     # superseded by Gemini 4 Neon / Hydrogen
        "GPT-6 Astra",        # superseded by GPT-6.3 Astra
        "GPT-6.2 Astra",      # superseded by GPT-6.3 Astra
        "GPT-6 Sol",          # superseded by GPT-6.1 Sol
        "Gemini 3.8 Flash",   # superseded by Gemini 4 Hydrogen
        "Grok 4.6",           # superseded by Grok 4.7
        "GLM-5.3",            # superseded by GLM-5.4
        "Muse Ember",         # superseded by Muse Ember 1.1
    }
)


def compute_elo_cutoff(scores: np.ndarray, min_win_rate: float = MIN_WIN_RATE) -> float:
    """Return dynamic Elo threshold for min_win_rate against the top-scoring model."""
    s_max = float(np.max(scores))
    delta = 400.0 * np.log10((1.0 - min_win_rate) / min_win_rate)
    return s_max - delta


def compute_cohort_mask(df: pd.DataFrame, elo_cutoff: float) -> np.ndarray:
    """Return boolean mask for active (non-superseded) configs meeting the Elo cutoff."""
    return (df["Arena Score"].values >= elo_cutoff) & (
        ~df["Model"].isin(SUPERSEDED_MODELS).values
    )


@dataclass
class ImputationModel:
    """Fitted within-model imputation parameters and exact unrounded point estimates."""

    beta_score: float
    se_score: float
    sigma_score: float
    df_score: int
    sd_aa_within: float
    sd_aq_within: float
    beta_aa_only: float
    se_aa_only: float
    sigma_aa_only: float
    beta_aq_only: float
    se_aq_only: float
    sigma_aq_only: float
    beta_cost: float
    se_cost: float
    sigma_cost: float
    df_cost: int
    n_uncensored_cost: int
    row_meta: list[dict]
    point_scores: np.ndarray
    point_scores_aa: np.ndarray
    point_scores_aq: np.ndarray
    point_costs: np.ndarray
    sources: list[str]
    score_ses: np.ndarray
    cost_log_ses: np.ndarray


def load_merged_dataset(
    data_path: Path = DATA_PATH, briefcase_path: Path = BRIEFCASE_PATH
) -> pd.DataFrame:
    """Load core Arena/AA workbook and left-merge AA-Briefcase Elo & sub-metrics."""
    df = pd.read_excel(data_path, sheet_name="Sheet1")
    if briefcase_path.exists():
        bc = pd.read_csv(briefcase_path)
        for col in [
            "AA_Briefcase_Elo",
            "Rubric_Pass_Rate",
            "Analytical_Quality_Elo",
            "Presentation_Elo",
        ]:
            if col in bc.columns:
                bc[col] = pd.to_numeric(
                    bc[col]
                    .astype(str)
                    .str.replace("%", "", regex=False)
                    .str.replace(",", "", regex=False),
                    errors="coerce",
                )
        keep_cols = [
            c
            for c in [
                "Model",
                "Effort",
                "AA_Briefcase_Elo",
                "Rubric_Pass_Rate",
                "Analytical_Quality_Elo",
                "Presentation_Elo",
            ]
            if c in bc.columns
        ]
        df = df.merge(bc[keep_cols], on=["Model", "Effort"], how="left", validate="1:1")
    else:
        for col in [
            "AA_Briefcase_Elo",
            "Rubric_Pass_Rate",
            "Analytical_Quality_Elo",
            "Presentation_Elo",
        ]:
            df[col] = np.nan
    return df


def _draw_positive_student_t(
    rng: np.random.Generator, loc: float, scale: float, df: int, size: int
) -> np.ndarray:
    """Draw from a Student-t(df, loc, scale) posterior truncated to strictly positive slopes."""
    out = np.empty(size, dtype=float)
    filled = 0
    while filled < size:
        batch = loc + scale * rng.standard_t(df=df, size=max((size - filled) * 2, 256))
        pos = batch[batch > 0.0]
        take = min(len(pos), size - filled)
        out[filled : filled + take] = pos[:take]
        filled += take
    return out


@dataclass
class MIFrontierResult:
    """Rubin-pooled Multiple Imputation summary across M Akaike-averaged frontiers."""

    n_draws: int
    mi_expected: np.ndarray
    mi_sae: np.ndarray
    sae_sd: np.ndarray
    ci_lo: np.ndarray
    ci_hi: np.ndarray
    p_pareto: np.ndarray
    mean_weights: np.ndarray  # [Semi-Log, Box-Cox, Shifted-Log]
    mean_n_pareto: float
    mean_frontier_rmse: float
    x_grid: np.ndarray
    curve_mean: np.ndarray
    curve_sd: np.ndarray
    curve_lo: np.ndarray
    curve_hi: np.ndarray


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


def _impute_1d_series(
    models: np.ndarray,
    is_obs: np.ndarray,
    raw_scores: np.ndarray,
    feat: np.ndarray,
    beta: float,
    se_beta: float,
    sigma: float,
) -> tuple[np.ndarray, np.ndarray, list[str], list[dict]]:
    """Interpolate/extrapolate Arena scores within each model along a 1D feature."""
    n_rows = len(models)
    preds = np.empty(n_rows, dtype=float)
    ses = np.zeros(n_rows, dtype=float)
    sources: list[str] = []
    infos: list[dict] = []

    for i in range(n_rows):
        if is_obs[i]:
            preds[i] = raw_scores[i]
            ses[i] = 0.0
            sources.append("Observed")
            infos.append({"obs": True, "s_info": None})
            continue

        m = models[i]
        fv = feat[i]
        anc_idx = np.where((models == m) & is_obs & np.isfinite(feat))[0]
        o_s = np.argsort(feat[anc_idx])
        anc_idx_s = anc_idx[o_s]
        anc_f = feat[anc_idx_s]
        anc_s = raw_scores[anc_idx_s]

        if fv > anc_f[0] and fv < anc_f[-1]:
            pos = int(np.searchsorted(anc_f, fv))
            i1, i2 = int(anc_idx_s[pos - 1]), int(anc_idx_s[pos])
            denom = float(anc_f[pos] - anc_f[pos - 1])
            frac_s = float((fv - anc_f[pos - 1]) / denom) if denom > 0 else 0.5
            s_pred = float(anc_s[pos - 1] + frac_s * (anc_s[pos] - anc_s[pos - 1]))
            s_se = float(sigma * np.sqrt(1.0 + (1.0 - frac_s) ** 2 + frac_s ** 2))
            s_info = ("interp", i1, i2, frac_s, s_pred)
            src = "Interpolated"
        else:
            k = int(np.argmin(np.abs(anc_f - fv)))
            ia = int(anc_idx_s[k])
            dfv = float(fv - anc_f[k])
            s_pred = float(anc_s[k] + beta * dfv)
            s_se = float(np.sqrt(2.0 * sigma ** 2 + (se_beta * dfv) ** 2))
            s_info = ("extrap", ia, dfv, s_pred)
            src = "Extrapolated"

        preds[i] = s_pred
        ses[i] = s_se
        sources.append(src)
        infos.append({"obs": False, "s_info": s_info})

    return preds, ses, sources, infos


def fit_imputation_model(df_raw: pd.DataFrame, verbose: bool = True) -> tuple[pd.DataFrame, ImputationModel]:
    """
    Fit 50/50 standardized composite within-model FE score slope (AA Score +
    AA-Briefcase Analytical Quality Elo on non-micro anchors >= 1100 Elo) and
    uncensored WLS log-log cost elasticity, producing full-precision point
    estimates, per-component comparison estimates, and calibrated predictive SEs.
    """
    df = df_raw.copy()
    df["Provider"] = df["Model"].apply(get_provider)
    df["PGrp"] = df["Provider"].where(
        df["Provider"].isin(["Anthropic", "OpenAI", "Google"]), "Other"
    )

    obs = df[df["Arena Score"].notna()].copy()
    obs["log_AA_Cost"] = np.log(obs["AA Cost"])
    obs["log_Arena_Cost"] = np.log(obs["Arena Cost"])

    # 1. Score imputation calibration on non-micro-model anchors (Arena >= 1100 Elo)
    #    combining verifiable reasoning (AA Score) + non-verifiable analytical quality (AQ Elo).
    obs_cal = obs[
        (obs["Arena Score"] >= CALIBRATION_MIN_ELO)
        & obs["Analytical_Quality_Elo"].notna()
    ].copy()
    cal_counts = obs_cal["Model"].value_counts()
    multi_cal = obs_cal[obs_cal["Model"].isin(cal_counts[cal_counts >= 2].index)].copy()

    aa_dm = multi_cal["AA Score"] - multi_cal.groupby("Model")["AA Score"].transform("mean")
    aq_dm = multi_cal["Analytical_Quality_Elo"] - multi_cal.groupby("Model")[
        "Analytical_Quality_Elo"
    ].transform("mean")
    sd_aa_within = float(np.sqrt(np.mean(aa_dm ** 2)))
    sd_aq_within = float(np.sqrt(np.mean(aq_dm ** 2)))

    df["Z_Composite"] = (
        W_AA_BLEND * (df["AA Score"] / sd_aa_within)
        + W_AQ_BLEND * (df["Analytical_Quality_Elo"] / sd_aq_within)
    )
    obs_cal["Z_Composite"] = (
        W_AA_BLEND * (obs_cal["AA Score"] / sd_aa_within)
        + W_AQ_BLEND * (obs_cal["Analytical_Quality_Elo"] / sd_aq_within)
    )

    fe_comp = smf.ols('Q("Arena Score") ~ Z_Composite + C(Model)', data=obs_cal).fit()
    beta_score = float(fe_comp.params["Z_Composite"])
    se_score = float(fe_comp.bse["Z_Composite"])
    sigma_score = float(np.sqrt(fe_comp.mse_resid))
    df_score = int(fe_comp.df_resid)

    # Single-component FE fits on the same calibration cohort (for diagnostics & dashboard toggle)
    fe_aa = smf.ols('Q("Arena Score") ~ Q("AA Score") + C(Model)', data=obs_cal).fit()
    beta_aa_only = float(fe_aa.params['Q("AA Score")'])
    se_aa_only = float(fe_aa.bse['Q("AA Score")'])
    sigma_aa_only = float(np.sqrt(fe_aa.mse_resid))

    fe_aq = smf.ols('Q("Arena Score") ~ Analytical_Quality_Elo + C(Model)', data=obs_cal).fit()
    beta_aq_only = float(fe_aq.params["Analytical_Quality_Elo"])
    se_aq_only = float(fe_aq.bse["Analytical_Quality_Elo"])
    sigma_aq_only = float(np.sqrt(fe_aq.mse_resid))

    # 2. Uncensored WLS log-log cost elasticity (excluding left-censored $0.01 floor)
    obs_uncens = obs[obs["Arena Cost"] > ARENA_COST_FLOOR].copy()
    fe_cost_init = smf.ols("log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens).fit()
    sigma_cost = max(float(np.sqrt(fe_cost_init.mse_resid)), 0.05)
    sig_round = ROUNDING_SD_USD / obs_uncens["Arena Cost"].values
    for _ in range(5):
        weights = 1.0 / (sigma_cost ** 2 + sig_round ** 2)
        wls_cost = smf.wls(
            "log_Arena_Cost ~ log_AA_Cost + C(Model)", data=obs_uncens, weights=weights
        ).fit()
        hi_mask = obs_uncens["Arena Cost"].values >= 0.10
        hi_dof = max(int(hi_mask.sum()) - int(obs_uncens.loc[hi_mask, "Model"].nunique()) - 1, 1)
        sigma_cost = max(float(np.sqrt(np.sum(wls_cost.resid.values[hi_mask] ** 2) / hi_dof)), 0.05)

    beta_cost = float(wls_cost.params["log_AA_Cost"])
    se_cost = float(wls_cost.bse["log_AA_Cost"])
    df_cost = int(wls_cost.df_resid)

    if verbose:
        eff_aa_slope = beta_score * W_AA_BLEND / sd_aa_within
        eff_aq_slope = beta_score * W_AQ_BLEND / sd_aq_within
        print(
            f"Within-model Composite FE (50% AA + 50% Analytical Quality, Arena >= {CALIBRATION_MIN_ELO:.0f}, df={df_score}):\n"
            f"  beta_Z = {beta_score:.4f} +/- {se_score:.4f} Elo/SD, resid SD = {sigma_score:.2f} Elo\n"
            f"  (Effective weights: {eff_aa_slope:.2f} Elo/AA pt + {eff_aq_slope:.3f} Elo/AQ Elo | "
            f"Single-metric FE: AA = {beta_aa_only:.2f} [SD {sigma_aa_only:.2f}], AQ = {beta_aq_only:.3f} [SD {sigma_aq_only:.2f}])"
        )
        print(
            f"Uncensored WLS cost elasticity (> ${ARENA_COST_FLOOR:.2f}, n={len(obs_uncens)}, df={df_cost}): "
            f"beta_cost = {beta_cost:.4f} +/- {se_cost:.4f}, log-cost SD = {sigma_cost:.4f}\n"
        )

    n_rows = len(df)
    is_obs = df["Arena Score"].notna().values
    models = df["Model"].values
    aa_scores = df["AA Score"].values.astype(float)
    aq_scores = df["Analytical_Quality_Elo"].values.astype(float)
    z_scores = df["Z_Composite"].values.astype(float)
    aa_costs = df["AA Cost"].values.astype(float)
    raw_scores = df["Arena Score"].values.astype(float)
    raw_costs = df["Arena Cost"].values.astype(float)

    # Primary composite score imputation + single-component alternatives for sensitivity / dashboard
    point_scores, score_ses, sources, s_infos = _impute_1d_series(
        models, is_obs, raw_scores, z_scores, beta_score, se_score, sigma_score
    )
    point_scores_aa, _, _, _ = _impute_1d_series(
        models, is_obs, raw_scores, aa_scores, beta_aa_only, se_aa_only, sigma_aa_only
    )
    point_scores_aq, _, _, _ = _impute_1d_series(
        models, is_obs, raw_scores, aq_scores, beta_aq_only, se_aq_only, sigma_aq_only
    )

    row_meta: list[dict] = []
    point_costs = np.empty(n_rows, dtype=float)
    cost_log_ses = np.zeros(n_rows, dtype=float)
    anchor_scores = raw_scores.copy()

    for i in range(n_rows):
        if is_obs[i]:
            point_costs[i] = raw_costs[i]
            row_meta.append({"obs": True, "score": raw_scores[i], "cost": raw_costs[i]})
            continue

        m = models[i]
        ac = aa_costs[i]
        anc_idx = np.where((models == m) & is_obs)[0]
        s_info = s_infos[i]["s_info"]
        if s_info[0] == "extrap":
            anchor_scores[i] = raw_scores[s_info[1]]
        else:
            # Interpolated point: store the interpolated value as baseline anchor
            anchor_scores[i] = s_info[4]

        # Cost anchor relation (prefer uncensored anchors > $0.01)
        unc_mask = raw_costs[anc_idx] > ARENA_COST_FLOOR
        c_idx = anc_idx[unc_mask] if np.any(unc_mask) else anc_idx
        o_c = np.argsort(aa_costs[c_idx])
        c_idx = c_idx[o_c]
        anc_ac = aa_costs[c_idx]
        anc_c = raw_costs[c_idx]
        if ac > anc_ac[0] and ac < anc_ac[-1]:
            pos = int(np.searchsorted(anc_ac, ac))
            c1, c2 = int(c_idx[pos - 1]), int(c_idx[pos])
            frac_c = float(
                (np.log(ac) - np.log(anc_ac[pos - 1])) / (np.log(anc_ac[pos]) - np.log(anc_ac[pos - 1]))
            )
            c_pred = float(
                np.exp(np.log(anc_c[pos - 1]) + frac_c * (np.log(anc_c[pos]) - np.log(anc_c[pos - 1])))
            )
            c_lse = float(sigma_cost * np.sqrt(1.0 + (1.0 - frac_c) ** 2 + frac_c ** 2))
            c_info = ("interp", c1, c2, frac_c, c_pred)
        else:
            k = int(np.argmin(np.abs(np.log(anc_ac) - np.log(ac))))
            ca = int(c_idx[k])
            dlnc = float(np.log(ac / anc_ac[k]))
            c_pred = float(anc_c[k] * np.exp(beta_cost * dlnc))
            c_lse = float(np.sqrt(2.0 * sigma_cost ** 2 + (se_cost * dlnc) ** 2))
            c_info = ("extrap", ca, dlnc, c_pred)

        point_costs[i] = c_pred
        cost_log_ses[i] = c_lse
        row_meta.append({"obs": False, "s_info": s_info, "c_info": c_info})

    # Keep full float precision throughout modeling (no premature rounding!)
    df["Arena Score"] = point_scores
    df["Arena Score (AA Only)"] = point_scores_aa
    df["Arena Score (AQ Only)"] = point_scores_aq
    df["Anchor_Score"] = anchor_scores
    df["Arena Cost"] = point_costs
    df["Source"] = sources
    df["Score_SE"] = score_ses
    df["Cost_Log_SE"] = cost_log_ses

    model = ImputationModel(
        beta_score=beta_score,
        se_score=se_score,
        sigma_score=sigma_score,
        df_score=df_score,
        sd_aa_within=sd_aa_within,
        sd_aq_within=sd_aq_within,
        beta_aa_only=beta_aa_only,
        se_aa_only=se_aa_only,
        sigma_aa_only=sigma_aa_only,
        beta_aq_only=beta_aq_only,
        se_aq_only=se_aq_only,
        sigma_aq_only=sigma_aq_only,
        beta_cost=beta_cost,
        se_cost=se_cost,
        sigma_cost=sigma_cost,
        df_cost=df_cost,
        n_uncensored_cost=len(obs_uncens),
        row_meta=row_meta,
        point_scores=point_scores,
        point_scores_aa=point_scores_aa,
        point_scores_aq=point_scores_aq,
        point_costs=point_costs,
        sources=sources,
        score_ses=score_ses,
        cost_log_ses=cost_log_ses,
    )
    return df, model


def run_imputation_loocv(df_raw: pd.DataFrame) -> dict[str, tuple[float, float, int]]:
    """
    Zero-leakage leave-one-out CV on all non-micro multi-anchor observed rows
    (Arena >= 1100 Elo), comparing Composite (50/50 AA+AQ), AA Score only,
    Analytical Quality Elo only, and AA-Briefcase Elo.
    """
    obs = df_raw[
        df_raw["Arena Score"].notna()
        & (df_raw["Arena Score"] >= CALIBRATION_MIN_ELO)
        & df_raw["Analytical_Quality_Elo"].notna()
    ].copy().reset_index(drop=True)
    counts = obs["Model"].value_counts()
    multi_models = counts[counts >= 2].index
    multi_idx = obs[obs["Model"].isin(multi_models)].index.tolist()

    errs: dict[str, list[float]] = {
        "Composite (50/50 AA+AQ)": [],
        "AA Score Only": [],
        "Analytical Quality Only": [],
        "AA-Briefcase Elo": [],
    }
    for idx in multi_idx:
        tr = obs.drop(index=idx).copy()
        te = obs.loc[idx]

        # Recompute within-model SDs strictly inside training fold (zero leakage)
        tr_counts = tr["Model"].value_counts()
        tr_multi = tr[tr["Model"].isin(tr_counts[tr_counts >= 2].index)]
        s_aa = float(np.sqrt(np.mean((tr_multi["AA Score"] - tr_multi.groupby("Model")["AA Score"].transform("mean")) ** 2)))
        s_aq = float(
            np.sqrt(
                np.mean(
                    (
                        tr_multi["Analytical_Quality_Elo"]
                        - tr_multi.groupby("Model")["Analytical_Quality_Elo"].transform("mean")
                    )
                    ** 2
                )
            )
        )
        tr["Z_Composite"] = W_AA_BLEND * (tr["AA Score"] / s_aa) + W_AQ_BLEND * (
            tr["Analytical_Quality_Elo"] / s_aq
        )
        te_z = W_AA_BLEND * (float(te["AA Score"]) / s_aa) + W_AQ_BLEND * (
            float(te["Analytical_Quality_Elo"]) / s_aq
        )

        specs = [
            ("Composite (50/50 AA+AQ)", "Z_Composite", te_z),
            ("AA Score Only", "AA Score", float(te["AA Score"])),
            ("Analytical Quality Only", "Analytical_Quality_Elo", float(te["Analytical_Quality_Elo"])),
            ("AA-Briefcase Elo", "AA_Briefcase_Elo", float(te["AA_Briefcase_Elo"])),
        ]
        for label, col, te_val in specs:
            fe_t = smf.ols(f'Q("Arena Score") ~ Q("{col}") + C(Model)', data=tr).fit()
            b_t = float(fe_t.params[f'Q("{col}")'])
            anc = tr[tr["Model"] == te["Model"]].sort_values(col)
            if te_val > anc[col].min() and te_val < anc[col].max():
                below = anc[anc[col] <= te_val].iloc[-1]
                above = anc[anc[col] >= te_val].iloc[0]
                frac = (te_val - below[col]) / (above[col] - below[col])
                pred = float(below["Arena Score"] + frac * (above["Arena Score"] - below["Arena Score"]))
            else:
                nr = anc.iloc[(anc[col] - te_val).abs().argsort()[:1]].iloc[0]
                pred = float(nr["Arena Score"] + b_t * (te_val - nr[col]))
            errs[label].append(float(te["Arena Score"]) - pred)

    summary: dict[str, tuple[float, float, int]] = {}
    for label, vals in errs.items():
        arr = np.asarray(vals, dtype=float)
        summary[label] = (float(np.sqrt(np.mean(arr ** 2))), float(np.mean(np.abs(arr))), len(arr))
    return summary


def generate_mi_draws(
    model: ImputationModel, n_draws: int = MI_DRAWS, seed: int = MI_SEED
) -> tuple[np.ndarray, np.ndarray]:
    """
    Generate M correlated Rubin Multiple Imputation draws of (Arena Score, Arena Cost).

    Observed rows stay fixed at their observed values; imputed rows share the draw's
    global slope parameters (drawn from exact small-sample positive-truncated
    Student-t posteriors reflecting df_score and df_cost) and anchor-level residuals
    across effort tiers of the same model, plus independent per-config deviations.
    """
    rng = np.random.default_rng(seed)
    n_rows = len(model.row_meta)
    score_draws = np.broadcast_to(model.point_scores, (n_draws, n_rows)).copy()
    cost_draws = np.broadcast_to(model.point_costs, (n_draws, n_rows)).copy()

    b_s_draws = _draw_positive_student_t(
        rng, model.beta_score, model.se_score, model.df_score, n_draws
    )
    b_c_draws = _draw_positive_student_t(
        rng, model.beta_cost, model.se_cost, model.df_cost, n_draws
    )
    eps_s = rng.normal(0.0, model.sigma_score, size=(n_draws, n_rows))
    eps_c = rng.normal(0.0, model.sigma_cost, size=(n_draws, n_rows))

    for i, rm in enumerate(model.row_meta):
        if rm["obs"]:
            continue
        si = rm["s_info"]
        if si[0] == "interp":
            _, i1, i2, f, s_hat = si
            score_draws[:, i] = s_hat + eps_s[:, i] - (1.0 - f) * eps_s[:, i1] - f * eps_s[:, i2]
        else:
            _, ia, dz, _ = si
            score_draws[:, i] = model.point_scores[ia] + b_s_draws * dz + eps_s[:, i] - eps_s[:, ia]

        ci = rm["c_info"]
        if ci[0] == "interp":
            _, c1, c2, f, c_hat = ci
            cost_draws[:, i] = c_hat * np.exp(eps_c[:, i] - (1.0 - f) * eps_c[:, c1] - f * eps_c[:, c2])
        else:
            _, ca, dlnc, _ = ci
            cost_draws[:, i] = model.point_costs[ca] * np.exp(b_c_draws * dlnc + eps_c[:, i] - eps_c[:, ca])

    return score_draws, cost_draws


def evaluate_mi_frontier(
    score_draws: np.ndarray,
    cost_draws: np.ndarray,
    x_grid: np.ndarray,
    row_indices: np.ndarray | None = None,
    cost_divisors: np.ndarray | None = None,
) -> MIFrontierResult:
    """
    Fit the Akaike-weighted monotone-concave frontier on each of M MI draws and
    aggregate Rubin-pooled residuals, 95% CIs, P(Pareto), and frontier curves.
    """
    if row_indices is not None:
        sc_mat = score_draws[:, row_indices]
        co_mat = cost_draws[:, row_indices]
    else:
        sc_mat = score_draws
        co_mat = cost_draws

    if cost_divisors is not None:
        co_mat = co_mat / np.asarray(cost_divisors, dtype=float)[None, :]

    n_draws, n_sub = sc_mat.shape
    exp_draws = np.empty((n_draws, n_sub), dtype=float)
    sae_draws = np.empty((n_draws, n_sub), dtype=float)
    par_draws = np.zeros((n_draws, n_sub), dtype=bool)
    wt_draws = np.zeros((n_draws, 3), dtype=float)
    rmse_draws = np.empty(n_draws, dtype=float)
    curve_draws = np.empty((n_draws, len(x_grid)), dtype=float)

    for d in range(n_draws):
        sc = sc_mat[d]
        co = co_mat[d]
        pm = compute_pareto_mask(co, sc)
        par_draws[d] = pm
        pi = np.where(pm)[0]
        po = pi[np.argsort(co[pi])]
        akaike = fit_akaike_frontier(co[po], sc[po])
        if len(akaike.weights) == 3:
            wt_draws[d] = akaike.weights
        else:
            wt_draws[d, 0] = 1.0
        rmse_draws[d] = akaike.rmse
        exp_d = akaike.predict(co)
        exp_draws[d] = exp_d
        sae_draws[d] = sc - exp_d
        curve_draws[d] = akaike.predict(x_grid)

    return MIFrontierResult(
        n_draws=n_draws,
        mi_expected=exp_draws.mean(axis=0),
        mi_sae=sae_draws.mean(axis=0),
        sae_sd=sae_draws.std(axis=0, ddof=1),
        ci_lo=np.percentile(sae_draws, 2.5, axis=0),
        ci_hi=np.percentile(sae_draws, 97.5, axis=0),
        p_pareto=par_draws.mean(axis=0),
        mean_weights=wt_draws.mean(axis=0),
        mean_n_pareto=float(par_draws.sum(axis=1).mean()),
        mean_frontier_rmse=float(rmse_draws.mean()),
        x_grid=x_grid,
        curve_mean=curve_draws.mean(axis=0),
        curve_sd=curve_draws.std(axis=0, ddof=1),
        curve_lo=np.percentile(curve_draws, 2.5, axis=0),
        curve_hi=np.percentile(curve_draws, 97.5, axis=0),
    )


def evaluate_point_frontier_diagnostics(df: pd.DataFrame) -> tuple[AkaikeFrontier, pd.DataFrame]:
    """Compare candidate functional forms on the point-estimate Pareto frontier (unrounded)."""
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost").copy()
    x = pareto_df["Arena Cost"].values
    lx = np.log(x)
    y = pareto_df["Arena Score"].values
    n = len(y)
    tss = float(np.sum((y - y.mean()) ** 2))

    akaike_fit = fit_akaike_frontier(x, y)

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
    return akaike_fit, diag_df


def observed_sensitivity_check(df: pd.DataFrame) -> pd.DataFrame:
    """Compare Akaike-averaged frontier on observed-only rows vs full MI frontier."""
    obs = df[df["Source"] == "Observed"].copy()
    obs["Obs_Pareto"] = compute_pareto_mask(obs["Arena Cost"].values, obs["Arena Score"].values)
    obs_par = obs[obs["Obs_Pareto"]].sort_values("Arena Cost").copy()

    obs_fit = fit_akaike_frontier(obs_par["Arena Cost"].values, obs_par["Arena Score"].values)

    obs["Full_MI_SAE"] = obs["Score Above Expected"]
    obs["Obs_Frontier_SAE"] = obs["Arena Score"] - obs_fit.predict(obs["Arena Cost"].values)
    rho, _ = spearmanr(obs["Full_MI_SAE"], obs["Obs_Frontier_SAE"])

    print(f"=== Observed-Only Frontier Sensitivity (n = {len(obs)} obs, {len(obs_par)} obs-frontier) ===")
    for c, wt in zip(obs_fit.candidates, obs_fit.weights):
        print(f"  {c.name:16s}: {c.equation:34s} [R2={c.r2:.4f}, RMSE={c.rmse:5.2f}, AICc={c.aicc:6.2f}, w={wt*100:5.1f}%]")
    print(
        f"  Obs-Only {obs_fit.summary_label} (R2={obs_fit.r2:.4f}, RMSE={obs_fit.rmse:.1f} Elo)"
    )
    print(
        f"  Spearman rank correlation (Full MI vs Obs-Only Akaike residuals on n={len(obs)}): {rho:.4f}\n"
    )

    sens = obs.sort_values("Obs_Frontier_SAE", ascending=False)[
        [
            "Model",
            "Provider",
            "Effort",
            "Arena Cost",
            "Arena Score",
            "Full_MI_SAE",
            "Obs_Frontier_SAE",
            "Obs_Pareto",
        ]
    ].copy()
    sens["Full_MI_SAE"] = sens["Full_MI_SAE"].round(1)
    sens["Obs_Frontier_SAE"] = sens["Obs_Frontier_SAE"].round(1)
    sens.insert(0, "Obs_Rank", range(1, len(sens) + 1))
    return sens


def save_chart(
    df: pd.DataFrame, mi_res: MIFrontierResult, out_path: Path, elo_cutoff: float
) -> None:
    pareto_df = df[df["Pareto"]].sort_values("Arena Cost")
    w = mi_res.mean_weights

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16.8, 8.0), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )
    fig.patch.set_facecolor("white")

    colors = {
        "Anthropic": "#D95F02",
        "Google": "#1B78D0",
        "OpenAI": "#1B9E77",
        "Other": "#7570B3",
    }

    ax1.fill_between(
        mi_res.x_grid,
        mi_res.curve_mean - mi_res.curve_sd,
        mi_res.curve_mean + mi_res.curve_sd,
        color="#CBD5E1",
        alpha=0.45,
        label="MI Frontier ±1 SD Band (M=1,000)",
    )
    ax1.plot(
        mi_res.x_grid,
        mi_res.curve_mean,
        color="#1E293B",
        linewidth=2.2,
        label=(
            f"MI AICc-Avg Frontier\n"
            f"(SL {w[0]*100:.0f}% / BC {w[1]*100:.0f}% / ShL {w[2]*100:.0f}%)"
        ),
    )
    ax1.plot(
        pareto_df["Arena Cost"],
        pareto_df["Arena Score"],
        color="#0F766E",
        linestyle="--",
        linewidth=1.4,
        alpha=0.85,
        label=f"Point Pareto ({len(pareto_df)} configs)",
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
        ("GPT-6.3 Astra", "medium", (-14, 14), "right"),
        ("GPT-6.3 Astra", "low", (12, -16), "left"),
        ("GPT-6.3 Astra", "max", (12, -16), "left"),
        ("Claude Fable 5.2", "max", (-2, -26), "center"),
        ("Claude Fable 5.2", "high", (-10, 12), "right"),
        ("Claude Fable 5.2", "medium", (-14, 18), "right"),
        ("Gemini 4 Neon", "xhigh", (10, -2), "left"),
        ("MiniMax-M4", "none given", (12, -10), "left"),
        ("Claude Sonnet 5.5", "max", (10, -14), "left"),
    ]
    for m_name, eff, offset, ha in callouts:
        sub_r = df[(df["Model"] == m_name) & (df["Effort"] == eff)]
        if sub_r.empty:
            continue
        r = sub_r.iloc[0]
        short_label = f"{m_name} ({eff})\n{r['Score Above Expected']:+.0f} ± {r['SAE_SD']:.0f} Elo"
        ax1.annotate(
            short_label,
            xy=(r["Arena Cost"], r["Arena Score"]),
            xytext=offset,
            textcoords="offset points",
            fontsize=7.8,
            fontweight="bold" if abs(r["Score Above Expected"]) > 90 else "normal",
            color="#0F172A",
            ha=ha,
            va="center",
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.75),
        )

    ax1.set_xscale("log")
    ax1.set_xlim(0.22, 18)
    ax1.set_ylim(int(np.floor(elo_cutoff)) - 12, int(np.ceil(df["Arena Score"].max())) + 34)
    ax1.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:g}"))
    ax1.set_xlabel("Arena Cost (USD, log scale)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Arena Score (Elo)", fontsize=11, fontweight="bold")
    ax1.set_title(
        f"Arena Score vs. Cost (≥{elo_cutoff:.0f} Elo / ≥20% Win Rate): Rubin MI Frontier (n = {len(df)}, M = {mi_res.n_draws})",
        fontsize=11.0,
        fontweight="bold",
        pad=10,
    )
    ax1.grid(True, which="major", linestyle=":", alpha=0.55)
    ax1.legend(loc="lower right", fontsize=7.6, ncol=2, framealpha=0.95)

    ranked = df.sort_values("Score Above Expected", ascending=False).reset_index(drop=True)
    comb = pd.concat([ranked.head(15), ranked.tail(10)]).iloc[::-1]

    labels = [
        f"{r['Model']} ({r['Effort']}) [{'O' if r['Source'] == 'Observed' else 'E'}]"
        for _, r in comb.iterrows()
    ]
    vals = comb["Score Above Expected"].values
    sds = comb["SAE_SD"].values
    bar_colors = ["#0D9488" if v >= 0 else "#E11D48" for v in vals]

    y_pos = np.arange(len(comb))
    ax2.barh(
        y_pos,
        vals,
        xerr=sds,
        color=bar_colors,
        height=0.68,
        alpha=0.88,
        error_kw=dict(ecolor="#334155", elinewidth=1.0, capsize=2.2, alpha=0.75),
    )
    ax2.axvline(0, color="#1E293B", linewidth=1.1)
    ax2.axhline(9.5, color="#94A3B8", linestyle="--", linewidth=1.0)
    x_left = min(-210.0, float((vals - sds).min()) - 52.0)
    x_right = max(125.0, float((vals + sds).max()) + 60.0)
    ax2.text(
        x_left + 10, 9.75, "Top 15 vs. Frontier ↑", fontsize=8.2, color="#0F766E", ha="left", va="bottom", fontweight="bold"
    )
    ax2.text(
        x_right - 6, 9.25, "Bottom 10 vs. Frontier ↓", fontsize=8.2, color="#BE123C", ha="right", va="top", fontweight="bold"
    )

    for i, (v, sd) in enumerate(zip(vals, sds)):
        if v >= 0:
            ax2.text(v + sd + 4.0, i, f"+{v:.1f}", va="center", ha="left", fontsize=7.9, color="#0F172A", fontweight="bold")
        else:
            ax2.text(v - sd - 4.0, i, f"{v:.1f}", va="center", ha="right", fontsize=7.9, color="#0F172A", fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.1)
    ax2.set_xlim(x_left, x_right)
    ax2.set_xlabel("MI Mean Elo Above / Below Frontier (±1 SD)", fontsize=10.6, fontweight="bold")
    ax2.set_title(
        "Top 15 & Bottom 10 Relative to Frontier\n[O = Observed, E = Estimated; bars ±1 MI SD]",
        fontsize=11.8,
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
        "Analytical_Quality_Elo": "0",
        "Arena Score": "0.0",
        "Arena Score (AA Only)": "0.0",
        "Arena Score (AQ Only)": "0.0",
        "Score_SE": "0.0",
        "Cost_Log_SE": "0.000",
        "Expected Score": "0.0",
        "Score Above Expected": "+0.0;-0.0;0.0",
        "SAE_SD": "0.0",
        "SAE_CI_Low": "+0.0;-0.0;0.0",
        "SAE_CI_High": "+0.0;-0.0;0.0",
        "P_Pareto": "0.0%",
        "Full_MI_SAE": "+0.0;-0.0;0.0",
        "Obs_Frontier_SAE": "+0.0;-0.0;0.0",
        "SAE_Composite": "+0.0;-0.0;0.0",
        "SAE_AA_Only": "+0.0;-0.0;0.0",
        "SAE_AQ_Only": "+0.0;-0.0;0.0",
        "Mean_SAE": "+0.0;-0.0;0.0",
        "Median_SAE": "+0.0;-0.0;0.0",
        "Max_SAE": "+0.0;-0.0;0.0",
        "Min_SAE": "+0.0;-0.0;0.0",
    }
    cost_cols = {"Arena Cost"}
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
                        cell = ws[f"{col_letter}{r_idx}"]
                        if col_name in cost_cols and isinstance(cell.value, (int, float)) and 0 < cell.value < 0.10:
                            cell.number_format = "$#,##0.0000"
                        elif col_name == "Arena Score" and isinstance(cell.value, (int, float)) and abs(cell.value - round(cell.value)) < 1e-6:
                            cell.number_format = "0"
                        else:
                            cell.number_format = fmt
                max_len = max(
                    len(str(col_name)),
                    frame[col_name].fillna("").astype(str).map(len).max() if len(frame) else 0,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 42)


def imputer_sensitivity_check(df: pd.DataFrame) -> pd.DataFrame:
    """Compare point-estimate frontiers across Composite (50/50 AA+AQ), AA-Only, and AQ-Only."""
    costs = df["Arena Cost"].values
    out = df[
        [
            "Model",
            "Provider",
            "Effort",
            "Source",
            "Arena Cost",
            "Arena Score",
            "Arena Score (AA Only)",
            "Arena Score (AQ Only)",
        ]
    ].copy()

    for col_s, col_sae in [
        ("Arena Score", "SAE_Composite"),
        ("Arena Score (AA Only)", "SAE_AA_Only"),
        ("Arena Score (AQ Only)", "SAE_AQ_Only"),
    ]:
        sc = df[col_s].values
        pm = compute_pareto_mask(costs, sc)
        pi = np.where(pm)[0]
        po = pi[np.argsort(costs[pi])]
        fit = fit_akaike_frontier(costs[po], sc[po])
        out[col_sae] = (sc - fit.predict(costs)).round(1)

    for col_s in ["Arena Score", "Arena Score (AA Only)", "Arena Score (AQ Only)"]:
        out[col_s] = out[col_s].round(1)
    return out.sort_values("SAE_Composite", ascending=False).reset_index(drop=True)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df_raw = load_merged_dataset()
    df_all, imp_model = fit_imputation_model(df_raw, verbose=True)

    loocv_summary = run_imputation_loocv(df_raw)
    print(f"Imputation LOO-CV (zero-leakage within-model FE, Arena >= {CALIBRATION_MIN_ELO:.0f} Elo):")
    for label, (rmse, mae, n_loo) in loocv_summary.items():
        print(f"  {label:26s} (n={n_loo:2d}): RMSE = {rmse:5.2f} Elo, MAE = {mae:5.2f} Elo")
    print()

    # Restrict frontier & ranking analysis to active (non-superseded) models with >= 20% win rate vs. #1
    active_scores = df_all.loc[~df_all["Model"].isin(SUPERSEDED_MODELS), "Arena Score"].values
    elo_cutoff = compute_elo_cutoff(active_scores)
    cohort_mask = compute_cohort_mask(df_all, elo_cutoff)
    cohort_indices = np.where(cohort_mask)[0]
    df = df_all.iloc[cohort_indices].copy().reset_index(drop=True)
    n_excluded_superseded = int(
        ((df_all["Arena Score"].values >= elo_cutoff) & df_all["Model"].isin(SUPERSEDED_MODELS).values).sum()
    )
    print(
        f"Active ≥{MIN_WIN_RATE*100:.0f}% Win-Rate Cohort (≥{elo_cutoff:.1f} Elo vs. top {active_scores.max():.0f}, "
        f"excluding {n_excluded_superseded} superseded configs): "
        f"{len(df)} configs ({df['Model'].nunique()} models, {(df['Source'] == 'Observed').sum()} observed)\n"
    )

    df["Pareto"] = compute_pareto_mask(df["Arena Cost"].values, df["Arena Score"].values)
    evaluate_point_frontier_diagnostics(df)

    # Rubin Multiple Imputation (M = 1,000 draws) with Akaike-weighted monotone-concave frontiers
    score_draws, cost_draws = generate_mi_draws(imp_model, n_draws=MI_DRAWS, seed=MI_SEED)
    x_grid = np.geomspace(0.25, 16.0, 200)
    mi_res = evaluate_mi_frontier(score_draws, cost_draws, x_grid=x_grid, row_indices=cohort_indices)

    w = mi_res.mean_weights
    print(
        f"=== Rubin Multiple Imputation API Frontier (M = {mi_res.n_draws} draws) ===\n"
        f"  Mean Pareto configs per draw: {mi_res.mean_n_pareto:.1f} (Point: {int(df['Pareto'].sum())})\n"
        f"  Mean Frontier RMSE: {mi_res.mean_frontier_rmse:.2f} Elo\n"
        f"  Mean Akaike Weights: Semi-Log {w[0]*100:.1f}%, Box-Cox {w[1]*100:.1f}%, Shifted Log {w[2]*100:.1f}%\n"
    )

    df["Expected Score"] = mi_res.mi_expected
    df["Score Above Expected"] = mi_res.mi_sae
    df["SAE_SD"] = mi_res.sae_sd
    df["SAE_CI_Low"] = mi_res.ci_lo
    df["SAE_CI_High"] = mi_res.ci_hi
    df["P_Pareto"] = mi_res.p_pareto

    obs_sens = observed_sensitivity_check(df)
    imp_sens = imputer_sensitivity_check(df)

    ranked = df.sort_values("Score Above Expected", ascending=False).reset_index(drop=True)
    ranked.insert(0, "Rank", ranked.index + 1)

    print("Top 10 Configurations (Rubin MI Mean Elo vs. Frontier):")
    print(
        ranked[
            ["Rank", "Model", "Effort", "Arena Cost", "Arena Score", "Score Above Expected", "SAE_SD", "SAE_CI_Low", "SAE_CI_High", "P_Pareto", "Source"]
        ]
        .head(10)
        .to_string(index=False, float_format=lambda v: f"{v:.3f}" if abs(v) < 1 else f"{v:.1f}")
    )
    print()

    out_cols = [
        "Rank",
        "Model",
        "Provider",
        "Effort",
        "AA Score",
        "Analytical_Quality_Elo",
        "AA Cost",
        "Arena Cost",
        "Arena Score",
        "Score_SE",
        "Cost_Log_SE",
        "Expected Score",
        "Score Above Expected",
        "SAE_SD",
        "SAE_CI_Low",
        "SAE_CI_High",
        "P_Pareto",
        "Source",
        "Pareto",
    ]
    # Preserve full float precision on Arena Cost & Arena Score so downstream scripts read exact values
    out_df = ranked[out_cols].copy()
    for col in ["Score_SE", "Expected Score", "Score Above Expected", "SAE_SD", "SAE_CI_Low", "SAE_CI_High"]:
        out_df[col] = out_df[col].round(1)
    out_df["Cost_Log_SE"] = out_df["Cost_Log_SE"].round(4)
    out_df["P_Pareto"] = out_df["P_Pareto"].round(4)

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
            "Imputer Sensitivity": imp_sens,
        },
    )

    chart_path = OUTPUT_DIR / "arena_score_vs_cost_ranking.png"
    save_chart(df, mi_res, chart_path, elo_cutoff=elo_cutoff)

    print(f"Wrote {xlsx_path.relative_to(ROOT)}")
    print(f"Wrote {chart_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
