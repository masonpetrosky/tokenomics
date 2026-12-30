"""Estimate missing Agent Arena efforts from within-model changes in weighted AA quality."""

import numpy as np
import pandas as pd

from .config import ROOT

KEYS = ["Model", "Effort"]


def score_arena(data: pd.DataFrame, observations: pd.DataFrame) -> pd.DataFrame:
    if observations.Snapshot.nunique(dropna=False) != 1 or observations.Snapshot.isna().any():
        raise ValueError("Expected one dated Arena snapshot")
    if observations[KEYS].isna().any(axis=None) or not np.isfinite(observations.Score).all():
        raise ValueError("Incomplete Arena measurement")
    if not observations.Preliminary.isin([True, False]).all():
        raise ValueError("Invalid Arena preliminary flag")

    measured = observations[[*KEYS, "Score", "Preliminary"]].rename(columns={"Score": "Arena"})
    rows = data.merge(measured, on=KEYS, how="left", validate="one_to_one")
    anchors = rows.dropna(subset=["Arena"])
    rows = rows[rows.Model.isin(anchors.Model)].copy()
    rows["Source"] = "Measured"
    # Remove model-specific levels before fitting the common extrapolation rate.
    values = anchors[["Score", "Arena"]]
    centered = values - values.groupby(anchors.Model).transform("mean")
    x = centered.Score
    if not (x @ x):
        return rows.dropna(subset=["Arena"])
    rate = (x @ centered.Arena) / (x @ x)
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
            rows.at[i, "Preliminary"] = group.Preliminary.any()
    return rows


def arena_dataset(data: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    observations = pd.read_csv(ROOT / "data" / "agent_arena.csv", parse_dates=["Snapshot"])
    rows = score_arena(data, observations)
    return rows.assign(Score=rows.Arena), observations.Snapshot.iloc[0].date().isoformat()
