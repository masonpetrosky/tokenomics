# Tokenomics · Model value per task

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription rankings](SUBSCRIPTIONS.md) · [Benchmark data](data/aa_tasks.csv)

**GPT-6.3 Astra Medium** leads the December 29, 2026 API ranking with **168.37 quality** at **`$1.1023` per task**. Its value of 165.46 is 2.42 points ahead of Muse Ember 1.1 xHigh. Astra Max has the highest quality at 204.76 for `$7.6152`.

The [explorer](https://masonpetrosky.github.io/tokenomics/#ranking) covers 91 settings from 36 releases. All have results on nine [Artificial Analysis benchmarks](https://artificialanalysis.ai/evaluations). Each setting combines a model release with a reasoning effort. Unspecified effort indicates that the profile supplies no effort label.

## Explorer score options

The explorer defaults to the weighted Artificial Analysis score used in the reports. [Switch to Arena.ai](https://masonpetrosky.github.io/tokenomics/?score=arena) for Agent Arena points at the same AA prices. Each option fits its own API cost penalty and budget shares. The selector also applies to subscription tiers.

The [Arena snapshot](data/agent_arena.csv) supplies exact model and effort matches. For other efforts of a measured model, we interpolate between observations in weighted AA score space. Beyond the measured range we apply a pooled slope to the AA score difference from the nearest observation. We fit that slope by least squares after centering each score within its model. Only two releases have multiple matched observations in this snapshot, so extrapolations are especially uncertain. Models without a match are omitted.

## Methodology

### Quality and task cost

We use non-deprecated settings released after September 29 and through December 29, 2026. Each needs all nine results and a positive cost per task on every benchmark. The three-month window moves with each new snapshot. Score and price come directly from the same effort’s benchmark data.

1. Divide each benchmark result by its mean across all eligible settings and multiply by 100. Each setting counts once, including those off the frontier.
2. Weight each test by its mean dollar cost per task divided by the sum of the nine mean costs. A longer test gains no weight from having more questions. The weighted mean gives the setting’s quality. The cohort averages 100.
3. Average the nine task prices with equal weight for the API price. This is the cost of one task drawn uniformly from the tests. Caching is already reflected in the inputs.

| Benchmark | Mean result | Mean $/task | Weight |
| --- | ---: | ---: | ---: |
| Terminal-Bench-Science | 38.01 | $7.3748 | 29.15% |
| FrontierPhysics | 10.89 | $6.0215 | 23.80% |
| AA-Briefcase | 1,508.28 | $4.1865 | 16.55% |
| Terminal-Bench 4.1 | 44.78 | $3.4843 | 13.77% |
| FrontierCode-AA | 31.55 | $3.0237 | 11.95% |
| AutomationBench-AA | 66.03 | $0.6097 | 2.41% |
| GDP.pdf | 38.58 | $0.3282 | 1.30% |
| HLE-Diamond | 42.30 | $0.2388 | 0.94% |
| AA-Omniscience | 26.90 | $0.0293 | 0.12% |

Scores use percentage points except for AA-Briefcase (overall Elo) and AA-Omniscience (native points). The importer removes AA’s v5.1.1 index weights from the individual weighted costs once and checks their sum against the profile total. The [input file](data/aa_tasks.csv) contains unweighted task costs and the AA ID and profile link for each setting. On refresh, both the means and weights change with the cohort. Compare quality within a snapshot.

### Fitting the price tradeoff

At every budget between **`$0.10` and `$10` per task**, find the highest affordable quality. Fit a line to that staircase using log₂ of the budget. Each doubling gets the same weight. The limits are a modeling choice and are independent of the most expensive efficient model. Unserved budgets below the cheapest setting are skipped. We still rank every setting, including the five below the floor and three above the ceiling.

The [fit](frontier.py) integrates squared errors over each constant interval exactly. It uses the variance of the full continuous log-budget interval. Identical best choices split their shared interval. The **budget share** column gives the proportion of log budgets where a setting is best. Its influence on the slope also depends on where the interval falls.

For example, Terra xHigh leads from `$0.41052` until Sol Medium becomes affordable at `$0.42882`, for 0.95% of log budgets. Astra Max serves the final 5.92%. Ember xHigh is efficient below the floor and receives zero share, while still ranking second for value.

### Reading the results

- **Value** = quality − 20.65243 × log₂(price in dollars). Doubling the price costs 20.65 points. At `$1` the value equals the quality.
- **Vs. fit** = value − 145.60588 in the API view. This is the quality margin over the line at the setting’s price. Both columns give the same ordering within a view.
- **★ Pareto efficient** means no cheaper option scores as high and no option at the same price scores higher. Changing providers updates visible ranks and efficiency while preserving the full API fit. Search and Pareto-only filtering preserve those ranks.
- **Sensitivity** matters. Astra Medium leads for penalties between about 13.38 and 21.26 points per doubling. A tighter `$0.10` to `$5` fit would give 22.90 and put Ember xHigh first. The workbook includes the exact switching points.

## API ranking

| Rank | Setting | API $/task | Quality | Value | Vs. fit | Budget share |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $1.1023 | 168.37 | 165.46 | +19.86 | 12.67% |
| 2 ★ | Muse Ember 1.1 xHigh | $0.0706 | 84.05 | 163.04 | +17.44 | 0.00% |
| 3 ★ | GPT-6.2 Sol High | $0.5748 | 146.41 | 162.91 | +17.31 | 11.92% |
| 4 ★ | Muse Ember 1.1 Max | $0.0821 | 87.13 | 161.60 | +15.99 | 16.00% |
| 5 ★ | Muse Ember 1.1 High | $0.0583 | 76.52 | 161.18 | +15.57 | 0.00% |
| 6 ★ | GPT-6.2 Sol Medium | $0.4288 | 133.74 | 158.97 | +13.36 | 6.36% |
| 7 ★ | GPT-6.3 Astra High | $2.1494 | 181.26 | 158.46 | +12.85 | 7.31% |
| 8 ★ | GPT-6.2 Sol Max | $0.9952 | 158.12 | 158.26 | +12.66 | 2.22% |
| 9 | Claude Opus 5.6 Low | $1.3190 | 165.71 | 157.46 | +11.85 | 0.00% |
| 10 | GPT-6.2 Sol xHigh | $0.6505 | 143.56 | 156.38 | +10.77 | 0.00% |

[All 91 settings and effort comparisons](https://masonpetrosky.github.io/tokenomics/#ranking) · [Download the full ranking and benchmark inputs](outputs/aa_score_vs_cost_ranking.xlsx)

![Quality versus mean cost and points above the fitted line](outputs/aa_score_vs_cost_ranking.png)

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

The build reads the committed snapshot, the [subscription settings](data/plan_settings.csv) and the [multipliers](data/subscription_subsidies.xlsx). It regenerates both Excel workbooks, three charts and the [Pages dashboard](docs/index.html) offline. The browser loads Plotly for the chart. Rankings and controls also work without the chart library.

To refresh, run `python aa.py /path/to/aa_profiles.jsonl.gz --as-of YYYY-MM-DD` with the AA model profiles from that date. Check benchmark units and index weights if the feed changes. Review the exact effort IDs included in the plan table, run the tests and build again, and update the dated examples in both reports. Earlier Arena data, outputs and research tests are historical and do not feed these rankings.
