import json
import unittest
from unittest.mock import patch

import pandas as pd

from tokenomics.config import ROOT
from tokenomics.dashboard import score_market
from tokenomics.frontier import BudgetFit
from tokenomics.usage import usage_data


class UsageTests(unittest.TestCase):
    def test_frozen_agent_rates(self):
        # Fixed arithmetic examples, independent of the live release window.
        agents = pd.DataFrame(
            [
                ["2026-12-30", "One", "high", "Tool A", "a", 900, 1.125, 3600],
                ["2026-12-30", "Two", "low", "Tool B", "b", 1200, 0.5, 4000],
            ],
            columns=[
                "Snapshot",
                "Model",
                "Effort",
                "Variant",
                "Agent ID",
                "Agent seconds/task",
                "Agent USD/task",
                "Agent output/task",
            ],
        )
        with patch("tokenomics.usage.pd.read_csv", return_value=agents):
            rates = usage_data()
        records = [dict(id=name, score=100, usage=row) for (name, _), row in rates.items()]
        result = score_market(records, BudgetFit(0, 0))
        self.assertEqual([r["hourCost"] for r in result["records"]], [4.5, 1.5])
        self.assertEqual([r["hourCost"] * 120 for r in result["records"]], [540, 180])

    def test_same_cost_different_throughput(self):
        records = [
            dict(id=i, score=120, usage=dict(seconds=seconds, taskUSD=1))
            for i, seconds in enumerate([180, 360])
        ]
        a, b = score_market(records, BudgetFit(0, 1))["records"]
        self.assertEqual(a["codingRank"], b["codingRank"])
        self.assertEqual(a["hourCost"], 2 * b["hourCost"])
        self.assertEqual(3600 / a["usage"]["seconds"], 2 * 3600 / b["usage"]["seconds"])

    def test_unavailable_hourly_fit(self):
        for usage in [None, {"seconds": 90, "taskUSD": 3}, {"seconds": 36, "taskUSD": 1}]:
            result = score_market([{"score": 100, "usage": usage}], BudgetFit(1, 2))
            self.assertIsNone(result["hourly"])
            self.assertNotIn("hourCost", result["records"][0])

    def test_invalid_agent_inputs(self):
        frame = pd.read_csv(ROOT / "data" / "aa_coding_agents.csv")
        for invalid in [
            frame.drop(columns="Variant"),
            frame.assign(Variant=" "),
            frame.assign(Snapshot="bad"),
            frame.assign(**{"Agent ID": "duplicate"}),
            frame.assign(**{"Agent USD/task": 0}),
        ]:
            with patch("tokenomics.usage.pd.read_csv", return_value=invalid), self.assertRaises(ValueError):
                usage_data()

    def test_measured_fit_uses_only_direct_scores(self):
        from tokenomics.arena import arena_dataset
        from tokenomics.ranking import load_dataset, rank_settings

        arena, _ = arena_dataset(load_dataset()[0])
        expected, fit = rank_settings(arena[arena.Source == "Measured"])
        html = (ROOT / "docs/index.html").read_text("utf8")
        measured = json.loads(html.split('id="market-data"', 1)[1].split(">", 1)[1].split("</script>", 1)[0])[
            "measured"
        ]
        self.assertAlmostEqual(measured["slope"], fit.slope)
        for trial in measured["stress"]["hour"]:
            self.assertTrue(trial.get("scores") or trial.get("factor") is not None)
        if measured["date"] == "2026-12-28" and len(measured["records"]) == 13:
            self.assertEqual(
                len(measured["stress"]["hour"]), 8 * sum(bool(r["usage"]) for r in measured["records"])
            )
        self.assertEqual([row["id"] for row in measured["records"]], expected["AA ID"].tolist())
        self.assertAlmostEqual(sum(row["hourShare"] for row in measured["records"] if row["usage"]), 1)

    def test_matched_inputs(self):
        aa = usage_data()
        frame = pd.read_csv(ROOT / "data/aa_coding_agents.csv")
        self.assertEqual(set(aa), set(zip(frame.Model, frame.Effort)))
        for _, row in frame.iterrows():
            usage = aa[row.Model, row.Effort]
            self.assertAlmostEqual(
                usage["taskUSD"] * 3600 / usage["seconds"],
                row["Agent USD/task"] * 3600 / row["Agent seconds/task"],
            )

    def test_switching_scores_keeps_aa_rates(self):
        html = (ROOT / "docs/index.html").read_text("utf8")
        market = json.loads(html.split('id="market-data"', 1)[1].split(">", 1)[1].split("</script>", 1)[0])
        aa = {r["id"]: r for r in market["records"]}
        self.assertNotEqual(market["hourly"], market["arena"]["hourly"])
        agents = pd.read_csv(ROOT / "data/aa_coding_agents.csv")
        tasks = pd.read_csv(ROOT / "data/aa_tasks.csv")
        matches = tasks.merge(agents, on=["Model", "Effort"])
        self.assertEqual(sum("hourCost" in r for r in aa.values()), len(matches))
        self.assertEqual(
            sum("hourCost" in r for r in market["arena"]["records"]),
            matches["AA ID"].isin([r["id"] for r in market["arena"]["records"]]).sum(),
        )
        for r in market["arena"]["records"]:
            self.assertEqual("hourCost" in r, r["usage"] is not None)
            for field in ("usage", "api_cost", "hourCost"):
                self.assertEqual(r.get(field), aa[r["id"]].get(field))
