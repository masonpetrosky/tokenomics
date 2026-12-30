import json
import unittest

import pandas as pd

from tokenomics.config import ROOT
from tokenomics.usage import usage_data


class UsageTests(unittest.TestCase):
    def test_matched_inputs(self):
        aa = usage_data()
        data = pd.read_csv(ROOT / "data" / "aa_tasks.csv")
        self.assertEqual(set(aa), set(data["AA ID"]))
        for model, effort, price in [("Claude Fable 5.2", "max", 37.88), ("Claude Opus 5.6", "high", 20.80)]:
            usage = aa[data.loc[data.Model.eq(model) & data.Effort.eq(effort), "AA ID"].item()]
            self.assertAlmostEqual(usage["taskUSD"] * 3600 / usage["seconds"], price, places=2)

    def test_switching_scores_keeps_aa_rates(self):
        html = (ROOT / "docs/index.html").read_text("utf8")
        market = json.loads(html.split('id="market-data"', 1)[1].split(">", 1)[1].split("</script>", 1)[0])
        aa = {r["id"]: r for r in market["records"]}
        self.assertNotEqual(market["hourly"], market["arena"]["hourly"])
        for r in market["arena"]["records"]:
            for field in ("usage", "api_cost", "hourCost"):
                self.assertEqual(r[field], aa[r["id"]][field])
