import json
import unittest

from tokenomics.config import ROOT
from tokenomics.usage import usage_data


class UsageTests(unittest.TestCase):
    def test_matched_inputs(self):
        aa = usage_data()
        self.assertEqual(len(aa), 48)
        self.assertNotIn(("GPT-6.3 Astra", "persistent"), aa)
        for model, effort, price in [
            ("Claude Fable 5.2", "max", 20.50),
            ("Claude Opus 5.6", "high", 6.80),
            ("GPT-6.2 Sol", "high", 4.33),
        ]:
            usage = aa[model, effort]
            self.assertAlmostEqual(usage["taskUSD"] * 3600 / usage["seconds"], price, places=2)

    def test_switching_scores_keeps_aa_rates(self):
        html = (ROOT / "docs/index.html").read_text("utf8")
        market = json.loads(html.split('id="market-data"', 1)[1].split(">", 1)[1].split("</script>", 1)[0])
        aa = {r["id"]: r for r in market["records"]}
        self.assertNotEqual(market["hourly"], market["arena"]["hourly"])
        self.assertEqual(sum("hourCost" in r for r in aa.values()), 48)
        self.assertEqual(sum("hourCost" in r for r in market["arena"]["records"]), 35)
        for r in market["arena"]["records"]:
            self.assertEqual("hourCost" in r, r["usage"] is not None)
            for field in ("usage", "api_cost", "hourCost"):
                self.assertEqual(r.get(field), aa[r["id"]].get(field))
