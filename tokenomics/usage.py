"""Matched task cost, duration and output counts for sustained-use estimates."""

import numpy as np
import pandas as pd

from .config import ROOT

FIELDS = ["Seconds/task", "USD/task", "Output tokens/task"]


def validate(frame):
    values = frame[FIELDS].to_numpy(float)
    if not (np.isfinite(values) & (values > 0)).all():
        raise ValueError("Expected positive task durations, costs and output tokens")


def scale_usage(target, reference, observed):
    """Interpolate in log space. Outside the range, keep the nearest Arena/AA ratio."""
    order = np.argsort(reference)
    x = np.log(np.asarray(reference)[order])
    y = np.log(np.asarray(observed)[order])
    if (np.diff(x) == 0).any():
        raise ValueError("Ambiguous AA usage anchors")
    return target * np.exp(np.interp(np.log(target), x, y - x))


def usage_data(settings):
    folder = ROOT / "data"
    aa = pd.read_csv(folder / "aa_timing.csv").set_index("AA ID")
    validate(aa)
    arena = pd.read_csv(folder / "agent_arena.csv").merge(
        pd.read_csv(folder / "arena_timing.csv"), on="Model page", validate="1:1"
    )
    arena["Seconds/task"] = arena["Minutes/task"] * 60
    arena["USD/task"] = arena.Cost
    validate(arena)
    rows = settings[["AA ID", "Model", "Effort"]].merge(aa, on="AA ID", validate="1:1")
    rows = rows.merge(
        arena[["Model", "Effort", *FIELDS]],
        how="left",
        on=["Model", "Effort"],
        suffixes=("", "_arena"),
        validate="1:1",
    )
    measured = rows["Seconds/task_arena"].notna()
    for model, group in rows[measured].groupby("Model"):
        missing = rows.Model.eq(model) & ~measured
        for field in FIELDS:
            rows.loc[missing, field + "_arena"] = scale_usage(
                rows.loc[missing, field].to_numpy(),
                group[field].to_numpy(),
                group[field + "_arena"].to_numpy(),
            )
    rows["estimated"] = ~measured

    def records(suffix):
        return {
            r["AA ID"]: dict(
                seconds=r["Seconds/task" + suffix],
                taskUSD=r["USD/task" + suffix],
                output=r["Output tokens/task" + suffix],
                estimated=bool(suffix and r.estimated),
            )
            for _, r in rows.dropna(subset=["Seconds/task" + suffix]).iterrows()
        }

    return records(""), records("_arena")
