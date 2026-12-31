"""Compare inference and active coding-agent API rates. Run from the checkout.

Sources retrieved 2026-12-30:
https://artificialanalysis.ai/agents/coding-agents
https://artificialanalysis.ai/methodology/coding-agents-benchmarking
https://vulcanbench.com/assets/data/swe-v4-gpt62-sol-v331/runs.csv

aa_coding_agents.csv contains exact release and effort matches from the AA
Coding Agent Index. Use the published means for the same three-benchmark mix.
vulcan_sol_runs.csv contains selected columns from the 115 Codex Sol runs.
These are list-price equivalents. Use the ratio of totals, not the mean of
per-run rates. No personal bills enter the fit or the benchmark rates.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def summarize_runs(runs):
    for field in ("run_id", "effort"):
        if not runs[field].map(lambda x: pd.notna(x) and bool(str(x).strip())).all():
            raise ValueError(f"Missing {field}")
    if (
        runs.empty
        or runs.run_id.duplicated().any()
        or not np.isfinite(runs[["estimated_usd", "duration_s"]]).all(axis=None)
        or runs.estimated_usd.lt(0).any()
        or runs.duration_s.le(0).any()
    ):
        raise ValueError("Expected unique runs, finite nonnegative spend and positive duration")
    elapsed = pd.to_datetime(runs.finished_at) - pd.to_datetime(runs.started_at)
    np.testing.assert_allclose(elapsed.dt.total_seconds(), runs.duration_s, atol=0.05, rtol=0)
    return (
        runs.assign(effort=runs.effort.replace("extra-high", "xhigh"))
        .groupby("effort")
        .agg(
            estimated_usd=("estimated_usd", "sum"),
            duration_s=("duration_s", "sum"),
            count_runs=("run_id", "size"),
        )
    )


def compare():
    settings = pd.read_csv(DATA / "aa_tasks.csv")[["Model", "Effort", "AA ID"]]
    settings = settings.merge(pd.read_csv(DATA / "aa_timing.csv"), on="AA ID", validate="1:1", how="left")
    if not (settings[["Seconds/task", "USD/task", "Output tokens/task"]] > 0).all(axis=None):
        raise ValueError("Missing positive timing or cost measurements")
    agents = pd.read_csv(DATA / "aa_coding_agents.csv")
    rows = settings.merge(agents, on=["Model", "Effort"], validate="1:1")
    if len(rows) != len(agents) or not (
        rows[["Agent seconds/task", "Agent USD/task", "Agent output/task"]] > 0
    ).all(axis=None):
        raise ValueError("Every coding agent must match one AA setting and have positive measurements")
    runs = pd.read_csv(DATA / "vulcan_sol_runs.csv")
    totals = summarize_runs(runs)
    rates = totals.estimated_usd * 3600 / totals.duration_s
    out = rows[["Model", "Effort", "Variant"]].copy()
    out["Inference USD/h"] = 3600 * rows["USD/task"] / rows["Seconds/task"]
    out["Agent USD/h"] = 3600 * rows["Agent USD/task"] / rows["Agent seconds/task"]
    out["Vulcan USD/h"] = rows.Effort.map(rates).where(rows.Model.eq("GPT-6.2 Sol"))
    if out.loc[rows.Model.eq("GPT-6.2 Sol"), "Vulcan USD/h"].isna().any():
        raise ValueError("Missing Vulcan comparison for Sol effort")
    out["Agent USD per 120 h"] = 120 * out["Agent USD/h"]
    out["Agent to inference cost ratio"] = out["Agent USD/h"] / out["Inference USD/h"]
    out["Agent USD/task"] = rows["Agent USD/task"]
    out["Agent min/task"] = rows["Agent seconds/task"] / 60
    out["Agent mean cache hit rate"] = rows["Mean cache hit rate"]
    out["Agent output tok/s"] = rows["Agent output/task"] / rows["Agent seconds/task"]
    out["Inference output tok/s"] = rows["Output tokens/task"] / rows["Seconds/task"]
    for col in totals:
        out["Vulcan " + col] = rows.Effort.map(totals[col]).where(rows.Model.eq("GPT-6.2 Sol"))
    arena = pd.read_csv(DATA / "agent_arena.csv")
    out["Arena model match"] = rows.Model.isin(arena.Model)
    out["Arena direct match"] = rows.set_index(["Model", "Effort"]).index.isin(
        arena.set_index(["Model", "Effort"]).index
    )
    return out


if __name__ == "__main__":
    result = compare()
    result.to_csv(ROOT / "outputs" / "coding_agent_rates.csv", index=False, float_format="%.6f")
    print(result.loc[result.Model.str.contains("Sol|Astra"), :].round(3).to_string(index=False))
