import unittest

import numpy as np
import pandas as pd

from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.sensitivity import balanced_scores, sensitivity
from tokenomics.snapshot import COSTS, TESTS, load_snapshot


class SensitivityTests(unittest.TestCase):
    def test_refits_by_identity(self):
        snapshot = load_snapshot()
        data, _ = load_dataset(snapshot)
        ranked, _ = rank_settings(data)
        report = sensitivity(snapshot.iloc[::-1], ranked)
        matrix = report.ranks.set_index("AA ID")
        self.assertEqual(len(report.scenarios), len(TESTS) + 8)
        self.assertEqual(matrix.Published.to_dict(), ranked.set_index("AA ID").Rank.to_dict())
        for omitted in [None, *TESTS]:
            names = [t for t in TESTS if t != omitted]
            costs = snapshot[[f"{t} USD/task" for t in names]].to_numpy()
            result = snapshot[names].to_numpy()
            relative = result / result.mean(axis=0)
            if "AA-Briefcase" in names:
                i = names.index("AA-Briefcase")
                relative[:, i] = 1 + (result[:, i] - result[:, i].mean()) / 1500
            score = np.average(relative, axis=1, weights=costs.mean(axis=0) if omitted else None)
            expected, _ = rank_settings(data.assign(Score=100 * score, Cost=costs.mean(axis=1)))
            label = f"Without {omitted}" if omitted else "Equal weights"
            self.assertEqual(matrix[label].to_dict(), expected.set_index("AA ID").Rank.to_dict())

    def test_release_duplication(self):
        df = load_snapshot()
        copies = df[df.Model == df.Model.iloc[0]].copy()
        copies["AA ID"] += "-copy"
        copies["Effort"] += "-copy"
        repeated = pd.concat([df, copies], ignore_index=True)
        np.testing.assert_allclose(
            balanced_scores(df, "Model"), balanced_scores(repeated, "Model")[: len(df)]
        )

    def test_elo_translation(self):
        snapshot = load_snapshot()
        baseline, _ = rank_settings(load_dataset(snapshot)[0])
        for offset in [-1000, -2500, 500]:
            translated = snapshot.copy()
            translated["AA-Briefcase"] += offset
            reranked, _ = rank_settings(load_dataset(translated)[0])
            self.assertEqual(baseline["AA ID"].tolist(), reranked["AA ID"].tolist())
            np.testing.assert_allclose(baseline.Score, reranked.Score)
            np.testing.assert_allclose(baseline.Value, reranked.Value)

    def test_ties_and_skipped_range(self):
        snapshot = load_snapshot().iloc[:2].copy()
        snapshot[TESTS] = 50.0
        snapshot[COSTS] = 2.0
        ranked, _ = rank_settings(load_dataset(snapshot)[0])
        report = sensitivity(snapshot, ranked)
        self.assertTrue((report.ranks["Alternative wins"] == len(TESTS) + 6).all())
        self.assertTrue((report.ranks.Worst == 1).all())
        self.assertEqual(report.scenarios["Original leader rank"].isna().sum(), 1)
