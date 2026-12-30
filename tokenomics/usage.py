"""Matched task cost, duration and output counts for sustained-use estimates."""

import numpy as np
import pandas as pd

from .config import ROOT

FIELDS = ["Seconds/task", "USD/task", "Output tokens/task"]


def validate(frame):
    values = frame[FIELDS].to_numpy(float)
    if not (np.isfinite(values) & (values > 0)).all():
        raise ValueError("Expected positive task durations, costs and output tokens")


def usage_data():
    """Both score sources use the same cache-inclusive AA workload for each effort."""
    aa = pd.read_csv(ROOT / "data" / "aa_timing.csv")
    if aa["AA ID"].isna().any() or not aa["AA ID"].is_unique:
        raise ValueError("Expected one timing per AA ID")
    validate(aa)
    return {
        r["AA ID"]: dict(seconds=r["Seconds/task"], taskUSD=r["USD/task"], output=r["Output tokens/task"])
        for _, r in aa.iterrows()
    }
