"""Compare the actual explorer calculation with the Python market for every setting."""

import json
import shutil
import subprocess
import unittest

import numpy as np
import pandas as pd

from tokenomics.config import TIERS
from tokenomics.dashboard import ASSETS, market_data
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.subscriptions import SUBSIDY_PATH, analyze_plans, fit_tier, plan_pool


@unittest.skipUnless(shutil.which("node"), "Install Node to check JavaScript parity")
class ExplorerTests(unittest.TestCase):
    def test_switching_threshold(self):
        script = (
            (ASSETS / "ranking.js").read_text("utf8")
            + """
const tier = "sub100";
const rows = [100,99,90].map((score,i) => ({
    score, api_cost:1, family:i===2?"b":"a", fees:{sub100:100}, plan:true,pgrp:"test"
}));
const run = a => rankMarket(rows,new Set(["test"]),true,false,{a,b:10},10,0,tier).rows;
const cross = planCrossover(run(8),10,tier);
console.log(JSON.stringify([cross.threshold,cross.rival.family,run(cross.threshold-.1)[0].family,
  run(cross.threshold+.1)[0].family,planCrossover(run(8),0,tier)]));
"""
        )
        result = json.loads(subprocess.check_output(["node", "-e", script], text=True))
        self.assertAlmostEqual(result[0], 5)
        self.assertEqual(result[1:], ["b", "b", "a", None])

    def test_all_markets(self):
        ranked, fit = rank_settings(load_dataset()[0])
        rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
        market, _ = market_data(ranked, fit, analyze_plans(ranked, rules))
        script = (
            (ASSETS / "ranking.js").read_text("utf8")
            + """
const m = JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const providers = new Set(m.records.map(r=>r.pgrp));
function run(active,subs,extra,key) {
    return rankMarket(m.records,active,!!subs,extra,subs,m.slope,m.intercept,key).rows;
}
const result = {api:run(providers),empty:run(new Set())};
for (const [key,subs] of Object.entries(m.tiers)) {
    result[key] = run(providers,subs,false,key);
    result[key+"extra"] = run(providers,subs,true,key);
}
console.log(JSON.stringify(result));
"""
        )
        result = json.loads(
            subprocess.check_output(["node", "-e", script], input=json.dumps(market), encoding="utf8")
        )
        self.assertEqual(result["empty"], [])
        self.compare(result["api"], ranked, False)
        for extra in [False, True]:
            plans = plan_pool(ranked, rules, include_extra=extra)
            for tier in TIERS:
                with self.subTest(tier=tier, extra=extra):
                    data, _ = fit_tier(plans, rules, tier)
                    self.compare(result[f"sub{tier}" + ("extra" if extra else "")], data, True)

    def compare(self, rows, data, subscription):
        prefix = "Sub_" if subscription else ""
        columns = [prefix + c for c in ("Rank", "Pareto", "Cost", "Value")]
        columns.append("Sub_SAE" if subscription else "Score Above Expected")
        actual = pd.DataFrame(rows).set_index("id").sort_index()
        expected = data.set_index("AA ID").sort_index()
        self.assertEqual(actual.index.tolist(), expected.index.tolist())
        np.testing.assert_allclose(
            actual[["rank", "pareto", "eff_cost", "value", "sae"]].to_numpy(float),
            expected[columns].to_numpy(float),
            atol=1e-10,
            rtol=1e-12,
        )
