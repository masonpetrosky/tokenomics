"""Reproduce the independent hourly comparisons without publishing files."""

import unittest

import numpy as np
import pandas as pd

from research.coding_agent_rates import compare, summarize_runs
from research.hourly_audit import audit, cost_comparison
from tokenomics.config import ROOT
from tokenomics.snapshot import COSTS


class AuditTests(unittest.TestCase):
    def test_missing_expenditure_and_unequal_durations(self):
        runs = pd.read_csv(ROOT / "data/vulcan_sol_runs.csv").iloc[:2].copy()
        runs["estimated_usd"] = [1.0, 3.0]
        summary = summarize_runs(runs)
        self.assertEqual(summary.estimated_usd.iloc[0], 4)
        self.assertEqual(summary.count_runs.iloc[0], 2)
        self.assertAlmostEqual(summary.duration_s.iloc[0], runs.duration_s.sum())
        for kwargs in [
            {"estimated_usd": [1, np.nan]},
            {"estimated_usd": np.nan},
            {"estimated_usd": -1},
            {"estimated_usd": np.inf},
            {"duration_s": np.inf},
            {"effort": " "},
            {"run_id": None},
            {"run_id": "dup"},
        ]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                summarize_runs(runs.assign(**kwargs))
        data = compare()
        arena = pd.read_csv(ROOT / "data/agent_arena.csv")
        self.assertEqual(data["Arena model match"].sum(), data.Model.isin(arena.Model).sum())
        self.assertEqual(data["Arena direct match"].sum(), len(data.merge(arena, on=["Model", "Effort"])))

    def test_price_dates(self):
        sample = pd.DataFrame(
            {"USD/task": [1.0, 1.0], "Snapshot": ["2026-12-29"] * 2, "Retrieved": ["2026-12-30"] * 2}
        )
        for key in COSTS:
            sample[key] = [1.0, 1.45]
        report = cost_comparison(sample)
        np.testing.assert_allclose(report["Relative change vs timing"], [0, 0.45], atol=1e-10)
        self.assertEqual(report["Review over 0.1%"].tolist(), [False, True])
        self.assertFalse(report["Ranking date"].equals(report["Timing date"]))

    def test_published_research(self):
        for filename, calculate in [("hourly_audit", audit), ("coding_agent_rates", compare)]:
            with self.subTest(report=filename):
                expected = (ROOT / "outputs" / f"{filename}.csv").read_text("utf8")
                actual = calculate().to_csv(index=False, float_format="%.6f", lineterminator="\n")
                # Roundoff in weighted costs can change the sign of a six-decimal zero.
                self.assertEqual(
                    actual.replace(",-0.000000,", ",0.000000,"),
                    expected.replace(",-0.000000,", ",0.000000,"),
                )
