"""Verify both cost-per-hour fits against a dense log-budget grid."""

import json
import shutil
import subprocess
import unittest

import numpy as np

from tokenomics.config import ROOT
from tokenomics.dashboard import ASSETS
from tokenomics.frontier import compute_pareto_mask


@unittest.skipUnless(shutil.which("node"), "Install Node to check hourly rankings")
class HourlyTests(unittest.TestCase):
    def test_hourly_predictions(self):
        html = (ROOT / "docs/index.html").read_text("utf8")
        market = json.loads(html.split('id="market-data"', 1)[1].split(">", 1)[1].split("</script>", 1)[0])
        script = (
            (ASSETS / "ranking.js").read_text("utf8")
            + """
const {records, hourly, tiers} = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const providers = new Set(records.map(r => r.pgrp));
const result = [null, ...Object.values(tiers)].map(tier =>
  rankMarket(hourlyRecords(records), providers, !!tier, false, tier, hourly.slope, hourly.intercept));
console.log(JSON.stringify(result));
"""
        )
        for source in (market, market["arena"]):
            data = dict(records=source["records"], hourly=source["hourly"], tiers=market["tiers"])
            results = json.loads(
                subprocess.check_output(["node", "-e", script], input=json.dumps(data), text=True)
            )
            for tier, result in zip([None, *market["tiers"].values()], results, strict=True):
                rows = result["rows"]
                price = np.array(
                    [
                        r["usage"]["taskUSD"]
                        * 3600
                        / r["usage"]["seconds"]
                        / (tier[r["family"]] if tier else 1)
                        for r in rows
                    ]
                )
                scores = np.array([r["score"] for r in rows])
                mask = compute_pareto_mask(price, scores)
                np.testing.assert_array_equal(mask, [r["pareto"] for r in rows])
                if tier is None:
                    grid = np.linspace(np.log2(max(1, price.min())), np.log2(100), 250001)
                    order = price.argsort()
                    best = np.maximum.accumulate(scores[order])
                    y = best[np.searchsorted(np.log2(price[order]), grid, side="right") - 1]
                    slope, intercept = np.polyfit(grid, y, 1)
                    self.assertAlmostEqual(sum(r["share"] for r in rows), 1)
                else:
                    intercept = (scores[mask] - slope * np.log2(price[mask])).mean()
                expected = intercept + slope * np.log2(price)
                np.testing.assert_allclose(expected, [r["expected"] for r in rows], atol=0.01)
                np.testing.assert_allclose(scores - expected, [r["sae"] for r in rows], atol=0.01)
                self.assertTrue((np.diff([r["sae"] for r in rows]) <= 0).all())
