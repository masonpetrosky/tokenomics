"""Estimate missing Agent Arena efforts from within-model changes in weighted AA quality."""

import numpy as np
import pandas as pd

from .config import ROOT
from .snapshot import iso_date, validate_labels

KEYS = ["Model", "Effort"]


def within_slope(centered):
    x = centered.Score
    return (x @ centered.Arena) / (x @ x) if x @ x else None


def score_arena(data: pd.DataFrame, observations: pd.DataFrame) -> pd.DataFrame:
    if observations.Snapshot.nunique(dropna=False) != 1 or observations.Snapshot.isna().any():
        raise ValueError("Expected one dated Arena snapshot")
    iso_date(observations.Snapshot.iloc[0])
    validate_labels(observations, KEYS)
    if not np.isfinite(observations.Score).all():
        raise ValueError("Incomplete Arena measurement")
    if not observations.Preliminary.isin([True, False]).all():
        raise ValueError("Invalid Arena preliminary flag")

    measured = observations[[*KEYS, "Score", "Preliminary"]].rename(columns={"Score": "Arena"})
    bounds = ["CI Low", "CI High"]
    if set(bounds).intersection(observations):
        if not set(bounds).issubset(observations) or not np.isfinite(observations[bounds]).all(axis=None):
            raise ValueError("Expected both Arena interval endpoints")
        if not observations.Score.between(observations["CI Low"], observations["CI High"]).all():
            raise ValueError("Arena score outside its reported interval")
        measured[bounds] = observations[bounds]
    else:
        measured[bounds] = np.nan
    rows = data.merge(measured, on=KEYS, how="left", validate="one_to_one")
    anchors = rows.dropna(subset=["Arena"])
    rows = rows[rows.Model.isin(anchors.Model)].copy()
    rows["Source"] = "Measured"
    rows["Calibration low"] = rows["Calibration high"] = np.nan
    counts = anchors.groupby("Model").Score.nunique()
    rows["Calibrators"] = ", ".join(counts[counts.gt(1)].index)
    rows["Anchor gap"] = 0.0
    rows["Signed gap"] = 0.0
    rows["Anchor score"] = rows.Arena.astype(float)
    # Remove model-specific levels before fitting the common extrapolation rate.
    values = anchors[["Score", "Arena"]]
    centered = values - values.groupby(anchors.Model).transform("mean")
    x = centered.Score
    rate = within_slope(centered)
    if rate is None:
        return rows.dropna(subset=["Arena"])
    # Hold every measured anchor fixed. Vary only the slope by omitting
    # each informative release from the pooled within-model regression.
    rates = []
    for excluded in anchors.loc[x.ne(0), "Model"].unique():
        remaining = centered.loc[anchors.Model.ne(excluded)]
        other = within_slope(remaining)
        if other is not None:
            rates.append(other)
    for model, group in anchors.groupby("Model"):
        ordered = group.sort_values("Score")
        xs, ys = ordered.Score.to_numpy(), ordered.Arena.to_numpy()
        if (np.diff(xs) == 0).any():
            raise ValueError(f"Ambiguous weighted AA anchors for {model}")
        missing = rows.Model.eq(model) & rows.Arena.isna()
        for i, score in rows.loc[missing, "Score"].items():
            if xs[0] <= score <= xs[-1]:
                rows.at[i, "Arena"] = np.interp(score, xs, ys)
                rows.at[i, "Source"] = "Interpolated"
            else:
                k = 0 if score < xs[0] else -1
                rows.at[i, "Arena"] = ys[k] + rate * (score - xs[k])
                rows.at[i, "Source"] = "Extrapolated"
                rows.at[i, "Anchor gap"] = abs(score - xs[k])
                rows.at[i, "Signed gap"] = score - xs[k]
                rows.at[i, "Anchor score"] = ys[k]
                if rates:
                    estimates = ys[k] + np.array(rates) * (score - xs[k])
                    rows.at[i, "Calibration low"] = estimates.min()
                    rows.at[i, "Calibration high"] = estimates.max()
            rows.at[i, "Preliminary"] = group.Preliminary.any()
    return rows


def arena_dataset(data: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    observations = pd.read_csv(ROOT / "data" / "agent_arena.csv")
    rows = score_arena(data, observations)
    day = observations.Snapshot.iloc[0]
    return rows.assign(AAQuality=rows.Score, Score=rows.Arena), day
