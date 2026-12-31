"""Matched AA Coding Agent Index means for active agent-hour estimates."""

import numpy as np
import pandas as pd

from .config import ROOT

FIELDS = ["Agent seconds/task", "Agent USD/task", "Agent output/task"]
KEYS = ["Model", "Effort"]


def usage_data():
    """Match exact release and effort. Missing runs stay out of hourly fits."""
    agents = pd.read_csv(ROOT / "data" / "aa_coding_agents.csv")
    if agents[KEYS].isna().any(axis=None) or agents.duplicated(KEYS).any():
        raise ValueError("Expected one coding agent per model and effort")
    values = agents[FIELDS].to_numpy(float)
    if not (np.isfinite(values) & (values > 0)).all():
        raise ValueError("Expected positive agent wall times, costs and output tokens")
    return {
        (r.Model, r.Effort): dict(
            seconds=r["Agent seconds/task"],
            taskUSD=r["Agent USD/task"],
            output=r["Agent output/task"],
            agent=r.Variant.split(" - ", 1)[0],
        )
        for _, r in agents.iterrows()
    }
