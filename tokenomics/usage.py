"""Matched AA Coding Agent Index means for active agent-hour estimates."""

import numpy as np
import pandas as pd

from .config import ROOT
from .snapshot import iso_date, validate_labels

FIELDS = ["Agent seconds/task", "Agent USD/task", "Agent output/task"]
KEYS = ["Model", "Effort"]


def usage_data():
    """Match exact release and effort. Missing runs stay out of hourly fits."""
    agents = pd.read_csv(ROOT / "data" / "aa_coding_agents.csv")
    labels = [*KEYS, "Variant", "Agent ID"]
    missing = {"Snapshot", *labels, *FIELDS} - set(agents)
    if missing:
        raise ValueError(f"Missing coding agent fields: {sorted(missing)}")
    if agents.empty or agents.Snapshot.nunique(dropna=False) != 1:
        raise ValueError("Expected one dated coding agent snapshot")
    date = iso_date(agents.Snapshot.iloc[0]).date().isoformat()
    validate_labels(agents, labels)
    if agents["Agent ID"].duplicated().any() or agents.duplicated(KEYS).any():
        raise ValueError("Expected one coding agent per model and effort")
    values = agents[FIELDS].to_numpy(float)
    if not (np.isfinite(values) & (values > 0)).all():
        raise ValueError("Expected positive agent wall times, costs and output tokens")
    return {
        (r.Model, r.Effort): dict(
            snapshot=date,
            variant=r.Variant,
            agentId=r["Agent ID"],
            seconds=r["Agent seconds/task"],
            taskUSD=r["Agent USD/task"],
            output=r["Agent output/task"],
            agent=r.Variant.split(" - ", 1)[0],
        )
        for _, r in agents.iterrows()
    }
