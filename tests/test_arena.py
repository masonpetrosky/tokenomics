import unittest

import pandas as pd

from tokenomics.arena import score_arena
from tokenomics.diagnostics import slope_trials


class ArenaTests(unittest.TestCase):
    def test_interval_sources_and_leave_one_release_out(self):
        data = pd.DataFrame(
            {"Model": list("AABBCCC"), "Effort": list("lhlhlhm"), "Score": [1, 3, 1, 3, 10, 12, 8]}
        )
        observed = data.iloc[:5].assign(
            Snapshot="2026-12-28", Score=[100, 110, 100, 120, 200], Preliminary=False
        )
        observed["CI Low"] = observed.Score - 1
        observed["CI High"] = observed.Score + 1
        rows = score_arena(data, observed)
        self.assertEqual(rows.Calibrators.unique().tolist(), ["A, B"])
        trials, errors = slope_trials(rows.assign(AAQuality=rows.Score, Score=rows.Arena))
        self.assertEqual(len(errors), 2)
        self.assertEqual(trials["Omit A from slope"].tolist()[-2:], [220, 180])
        self.assertEqual(trials["Omit B from slope"].tolist()[-2:], [210, 190])
        for scores in trials.values():
            self.assertEqual(scores.tolist()[:5], observed.Score.tolist())
        self.assertEqual(rows["Anchor gap"].iloc[-2:].tolist(), [2, 2])
        self.assertEqual(rows["Calibration low"].iloc[-2:].tolist(), [210, 180])
        self.assertEqual(rows["Calibration high"].iloc[-2:].tolist(), [220, 190])
        self.assertTrue(rows.loc[rows.Source == "Extrapolated", "CI Low"].isna().all())
        self.assertTrue(rows.loc[rows.Source == "Measured", "Calibration low"].isna().all())
        with self.assertRaises(ValueError):
            score_arena(data, observed.assign(**{"CI Low": observed.Score + 1}))
        with self.assertRaises(ValueError):
            score_arena(data, observed.drop(columns="CI High"))

    def test_endpoint_propagates_to_estimates(self):
        from tokenomics.diagnostics import endpoint_trials

        data = pd.DataFrame(
            {
                "Model": list("AABB"),
                "Effort": ["low", "high"] * 2,
                "AA ID": list("abcd"),
                "Score": [1, 3, 2, 4],
            }
        )
        obs = data.iloc[:3].assign(Score=[100, 110, 200], Snapshot="2026-12-28", Preliminary=False)
        self.assertFalse(list(endpoint_trials(data, obs)))
        obs["CI Low"] = obs.Score
        obs["CI High"] = [100, 120, 200]
        [(label, scores)] = list(endpoint_trials(data, obs))
        self.assertEqual(scores.at["d"], 220)
        self.assertIn("CI High", label)

    def test_within_model_conversion(self):
        data = pd.DataFrame(
            {
                "Model": list("AAAABBC"),
                "Effort": ["low", "medium", "high", "max", "low", "high", "low"],
                "Score": [1, 2, 3, 4, 10, 12, 1],
                "Cost": [1] * 7,
            }
        )
        observed = data.iloc[[0, 2, 4]].assign(
            Snapshot="2026-12-28", Score=[100, 110, 200], Preliminary=[False, False, True]
        )
        rows = score_arena(data, observed)
        self.assertEqual(rows.Arena.tolist(), [100, 105, 110, 115, 200, 210])
        self.assertEqual(
            rows.Source.tolist(),
            ["Measured", "Interpolated", "Measured", "Extrapolated", "Measured", "Extrapolated"],
        )
        self.assertTrue(rows.Preliminary.iloc[-1])
        self.assertEqual(rows.Calibrators.unique().tolist(), ["A"])
        self.assertFalse(slope_trials(rows.assign(AAQuality=rows.Score, Score=rows.Arena))[1])
        self.assertTrue(rows["Calibration low"].isna().all())
        self.assertTrue(rows.Cost.eq(1).all())
        self.assertEqual(len(score_arena(data, observed.iloc[[0, 2]])), 2)
        with self.assertRaises(ValueError):
            score_arena(data, pd.concat([observed, observed]))
