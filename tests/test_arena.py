import unittest

import pandas as pd

from tokenomics.arena import score_arena


class ArenaTests(unittest.TestCase):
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
        self.assertTrue(rows.Cost.eq(1).all())
        self.assertEqual(len(score_arena(data, observed.iloc[[0, 2]])), 2)
        with self.assertRaises(ValueError):
            score_arena(data, pd.concat([observed, observed]))
