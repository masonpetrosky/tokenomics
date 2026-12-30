"""Subscription eligibility and price scenarios."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import ROOT, TIERS
from .frontier import BudgetFit
from .ranking import rank_settings

SUBSIDY_PATH = ROOT / "data" / "subscription_subsidies.xlsx"
PLAN_IDS = ROOT / "data" / "plan_settings.csv"


def match_subsidy(model_name: str, sub_rules: pd.DataFrame) -> pd.Series:
    matches = sub_rules[sub_rules["Model_Prefix"].apply(lambda pref: model_name.startswith(pref))]
    if matches.empty:
        raise KeyError(f"No subscription subsidy rule matched model: {model_name}")
    return matches.iloc[matches["Model_Prefix"].str.len().argmax()]


def validate_rules(rules: pd.DataFrame) -> None:
    columns = [f"Sub_Mult_{tier}" for tier in TIERS]
    missing = {"Model_Prefix", *columns} - set(rules)
    if missing:
        raise ValueError(f"Missing rule columns: {sorted(missing)}")
    prefixes = rules.Model_Prefix
    if (
        rules.empty
        or prefixes.duplicated().any()
        or not all(isinstance(p, str) and p and p.strip() == p for p in prefixes)
    ):
        raise ValueError("Provide unique, nonempty model prefixes without surrounding spaces")
    for col in columns:
        values = pd.to_numeric(rules[col], errors="coerce")
        invalid = ~np.isfinite(values) | (values <= 0) | values.isna()
        if invalid.any():
            raise ValueError(f"Invalid {col} for {prefixes[invalid].tolist()}")


def plan_pool(
    api: pd.DataFrame,
    rules: pd.DataFrame,
    *,
    include_extra: bool = False,
    settings: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Default plans use the exact published effort list. Model-level matches are opt-in."""
    validate_rules(rules)
    settings = pd.read_csv(PLAN_IDS) if settings is None else settings
    keys = ["AA ID", "Model", "Effort"]
    if (
        settings.empty
        or not set(keys).issubset(settings)
        or settings[keys].isna().any().any()
        or settings["AA ID"].duplicated().any()
    ):
        raise ValueError("Plan settings require unique AA IDs and complete model and effort labels")
    check = settings[keys].merge(api[keys], on=keys, how="left", indicator=True, validate="1:1")
    stale = check.loc[check["_merge"] != "both", "AA ID"].tolist()
    if stale:
        raise ValueError(f"Missing or mismatched plan settings: {stale}")
    allowed = set(settings["AA ID"])
    matched = api.Model.str.startswith(tuple(rules.Model_Prefix))
    primary = api["AA ID"].isin(allowed)
    if (primary & ~matched).any():
        raise ValueError("Missing subsidy for a plan setting")
    df = api.loc[matched & (primary | include_extra)].copy()
    df["Additional"] = ~df["AA ID"].isin(allowed)
    df["API_Rank"] = df.Value.rank(method="min", ascending=False).astype(int)
    return df


def fit_tier(df_sub: pd.DataFrame, rules: pd.DataFrame, tier: int) -> tuple[pd.DataFrame, BudgetFit]:
    """Reuse the API slope even for plan costs below the fitting window."""
    validate_rules(rules)
    df = df_sub.copy()
    if df.empty or tier not in TIERS or df["Score per Doubling"].nunique() != 1:
        raise ValueError("A valid tier and one shared API slope are required")
    df["Subsidy_Multiplier"] = [float(match_subsidy(m, rules)[f"Sub_Mult_{tier}"]) for m in df.Model]
    df["Sub_Cost"] = df.Cost / df.Subsidy_Multiplier
    ranked, fit = rank_settings(df, api_slope=df["Score per Doubling"].iloc[0])
    ranked["Rank_Shift_vs_API"] = ranked.API_Rank - ranked.Sub_Rank
    return ranked, fit


@dataclass(frozen=True)
class PlanAnalysis:
    """One set of eligibility and pricing inputs shared by all renderers."""

    rules: pd.DataFrame
    expanded: pd.DataFrame
    tiers: dict[int, tuple[pd.DataFrame, BudgetFit]]


def analyze_plans(api: pd.DataFrame, rules: pd.DataFrame) -> PlanAnalysis:
    expanded = plan_pool(api, rules, include_extra=True)
    approved = expanded.loc[~expanded.Additional].copy()
    # Compare rank shifts only within the approved market.
    approved["API_Rank"] = approved.Value.rank(method="min", ascending=False).astype(int)
    tiers = {tier: fit_tier(approved, rules, tier) for tier in TIERS}
    return PlanAnalysis(rules, expanded, tiers)
