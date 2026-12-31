"""Offline hourly-rate audit. Run with python research/hourly_audit.py.

AA token prices are USD per million. Itemized costs are USD per weighted
Intelligence Index task, from the public AA profiles on 2026-12-30.
Use reported cache charges rather than assuming a TTL or inferring a hit rate.
Arena publishes separate task medians. Ratios of these are proxies only.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
from tokenomics.snapshot import BENCHMARKS, COSTS, iso_date  # noqa: E402 - direct script also runs from checkout


def cost_comparison(aa):
    index_cost = aa[COSTS].to_numpy() @ np.array([benchmark[3] for benchmark in BENCHMARKS])
    relative = index_cost / aa["USD/task"] - 1
    return pd.DataFrame(
        {
            "Ranking date": aa.Snapshot,
            "Timing date": aa.Retrieved,
            "Ranking index USD/task": index_cost,
            "Timing index USD/task": aa["USD/task"],
            "Relative change vs timing": relative,
            "Review over 0.1%": relative.abs() > 0.001,
        }
    )


def audit():
    aa = pd.read_csv(DATA / "aa_tasks.csv")[["Model", "Effort", "AA ID", "Profile", "Snapshot", *COSTS]]
    for filename in ("aa_timing.csv", "aa_token_costs.csv"):
        aa = aa.merge(pd.read_csv(DATA / filename), how="left", on="AA ID", validate="1:1")
    required = [
        "Seconds/task",
        "USD/task",
        "Output tokens/task",
        "Input tokens/task",
        "Output tok/s",
        "Output price",
        "Uncached USD",
        "Read USD",
        "Write USD",
        "Output USD",
    ]
    if not np.isfinite(aa[required]).all(axis=None) or (aa[required[:5]] <= 0).any(axis=None):
        raise ValueError("Incomplete timing or token cost coverage for AA settings")
    for col in ("Snapshot", "Retrieved"):
        for value in aa[col].unique():
            iso_date(value)
    speed = aa["Output tok/s"]
    output = aa["Output tokens/task"]
    factor = 3600 * speed / output
    result = aa[["Model", "Effort"]].join(cost_comparison(aa))
    result["AA USD/h"] = 3600 * aa["USD/task"] / aa["Seconds/task"]
    result["AA tok/s"] = speed
    for component in ["Uncached", "Read", "Write", "Output"]:
        result[f"AA {component.lower()} USD/h"] = factor * aa[f"{component} USD"]
    charges = aa[["Uncached USD", "Read USD", "Write USD", "Output USD"]]
    result["AA reconstructed USD/h"] = charges.sum(axis=1, skipna=False) * factor
    np.testing.assert_allclose(result["AA reconstructed USD/h"], result["AA USD/h"], rtol=1e-9)
    np.testing.assert_allclose(speed, output / aa["Seconds/task"], rtol=1e-9)
    result["AA input tokens per output"] = aa["Input tokens/task"] / output
    result["AA effective input USD/M"] = charges.iloc[:, :3].sum(axis=1) * 1e6 / aa["Input tokens/task"]
    result["AA profile"] = aa.Profile

    arena = pd.read_csv(DATA / "agent_arena.csv").merge(
        pd.read_csv(DATA / "arena_timing.csv"), on="Model page", validate="1:1", how="left"
    )
    if not (arena[["Minutes/task", "Output tokens/task"]] > 0).all(axis=None):
        raise ValueError("Each Arena observation needs timing and output tokens")
    arena = aa[["Model", "Effort"]].merge(arena, on=["Model", "Effort"], how="left", validate="1:1")
    pace = arena["Output tokens/task"] / (60 * arena["Minutes/task"])
    result["Arena P50 ratio USD/h"] = arena.Cost * 60 / arena["Minutes/task"]
    result["Arena implied tok/s"] = pace
    result["Arena pace with AA charges USD/h"] = result["AA reconstructed USD/h"] * pace / speed
    # A separate sensitivity check. List output prices can differ from effective charges.
    result["Arena pace with list output and AA input USD/h"] = (
        3600 * pace * aa["Output price"] / 1e6 + charges.iloc[:, :3].sum(axis=1) * 3600 * pace / output
    )
    result["Arena residual after list output USD/h"] = (
        result["Arena P50 ratio USD/h"] - 3600 * pace * aa["Output price"] / 1e6
    )
    result["Arena profile"] = "https://arena.ai/leaderboard/agent/models/" + arena["Model page"]
    return result


if __name__ == "__main__":
    report = audit()
    report.to_csv(ROOT / "outputs" / "hourly_audit.csv", index=False, float_format="%.6f")
    matched = report.dropna(subset=["Arena implied tok/s"])
    print(matched.drop(columns=["AA profile", "Arena profile"]).round(2).to_string(index=False))
