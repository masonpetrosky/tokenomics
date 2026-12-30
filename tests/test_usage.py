import unittest

import numpy as np

from tokenomics.ranking import load_dataset
from tokenomics.usage import scale_usage, usage_data


class UsageTests(unittest.TestCase):
    def test_log_interpolation_and_endpoint_ratios(self):
        actual = scale_usage(np.array([1, 4, 16]), [8, 2], [32, 2])
        np.testing.assert_allclose(actual, [1, 8, 64])

    def test_matched_inputs(self):
        data = load_dataset()[0]
        aa, arena = usage_data(data)
        self.assertEqual(len(aa), len(data))
        self.assertEqual(sum(not row["estimated"] for row in arena.values()), 13)
        astra = data[data.Model.eq("GPT-6.3 Astra")].set_index("Effort")["AA ID"]
        self.assertEqual(arena[astra.medium]["seconds"], 126)
        self.assertEqual(arena[astra.medium]["taskUSD"], 0.8)
        self.assertTrue(arena[astra.high]["estimated"])
        self.assertTrue(126 < arena[astra.high]["seconds"] < 624)
        self.assertAlmostEqual(
            arena[astra.low]["seconds"] / aa[astra.low]["seconds"], 126 / aa[astra.medium]["seconds"]
        )
