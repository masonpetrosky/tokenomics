# Tokenomics · Benchmark quality and API cost

This compares **51 settings across 11 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded on **December 21, 2026**. A setting is one model at one effort level. **Claude Opus 5.6 Max** scores highest at **1.550**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**GPT-6.2 Sol Medium** leads. It scores 1.084 for `$324.08`, which is 0.098 above the fitted curve. **GPT-6.2 Sol Low** is second, scoring 0.786 for `$150.11`.

For higher scores, **Claude Opus 5.6 Low** is the best value of any setting above 1.2. It ranks fourth overall, scoring 1.362 for `$1,028.85`. Opus 5.6 Max adds 0.189 to that score at 7.6 times the cost.

Claude Fable 5.2 Max costs the most at `$23,286.55` and scores 1.490. Opus 5.6 Max scores higher for about a third of that. All 17 settings on the API Pareto frontier are from OpenAI (12) or Anthropic (5, all Opus 5.6).

![API scores, costs, Pareto settings and value ranking](outputs/aa_score_vs_cost_ranking.png)

## Reading the rankings

- **Score** combines the nine benchmarks. A score of 1.2 is 20% above the average setting. The weights are our own, so scores differ from the [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/methodology/intelligence-benchmarking), which uses the same benchmarks.
- **Cost** is the total in USD to run all nine benchmarks once with that setting.
- **Pareto efficiency** means no alternative costs less for equal or better quality, or scores higher at the same price.
- **Value** is the setting’s score minus the fitted score at its cost. The curve follows the efficient settings and smooths over individual price differences. An efficient setting can sit below that curve.
- Provider selections in the [explorer](https://masonpetrosky.github.io/tokenomics/) refit the frontier for the selected group. Search, sorting and the Pareto filter preserve the ranks within that group.

## API Pareto frontier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 10 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.124 | -0.003 |
| 15 ★ | GPT-6 Luna Medium | $35.11 | 0.278 | 0.304 | -0.026 |
| 5 ★ | GPT-6.1 Terra Low | $62.58 | 0.463 | 0.430 | +0.033 |
| 11 ★ | GPT-6.1 Terra Medium | $148.52 | 0.691 | 0.701 | -0.010 |
| 2 ★ | GPT-6.2 Sol Low | $150.11 | 0.786 | 0.705 | +0.081 |
| 20 ★ | GPT-6.1 Terra High | $228.91 | 0.797 | 0.859 | -0.063 |
| 30 ★ | GPT-6.3 Astra Low | $320.62 | 0.801 | 0.982 | -0.181 |
| 1 ★ | GPT-6.2 Sol Medium | $324.08 | 1.084 | 0.986 | +0.098 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.164 | 1.110 | +0.054 |
| 12 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.172 | 1.186 | -0.014 |
| 9 ★ | GPT-6.3 Astra Medium | $832.76 | 1.275 | 1.275 | +0.001 |
| 4 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.362 | 1.323 | +0.038 |
| 6 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.370 | 1.350 | +0.019 |
| 7 ★ | Claude Opus 5.6 High | $1,560.01 | 1.417 | 1.402 | +0.015 |
| 14 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.439 | 1.461 | -0.023 |
| 13 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.514 | 1.535 | -0.022 |
| 8 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.550 | 1.547 | +0.004 |

## All 51 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.2 Sol Medium | $324.08 | 1.084 | 0.986 | +0.098 |
| 2 ★ | GPT-6.2 Sol Low | $150.11 | 0.786 | 0.705 | +0.081 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.164 | 1.110 | +0.054 |
| 4 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.362 | 1.323 | +0.038 |
| 5 ★ | GPT-6.1 Terra Low | $62.58 | 0.463 | 0.430 | +0.033 |
| 6 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.370 | 1.350 | +0.019 |
| 7 ★ | Claude Opus 5.6 High | $1,560.01 | 1.417 | 1.402 | +0.015 |
| 8 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.550 | 1.547 | +0.004 |
| 9 ★ | GPT-6.3 Astra Medium | $832.76 | 1.275 | 1.275 | +0.001 |
| 10 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.124 | -0.003 |
| 11 ★ | GPT-6.1 Terra Medium | $148.52 | 0.691 | 0.701 | -0.010 |
| 12 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.172 | 1.186 | -0.014 |
| 13 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.514 | 1.535 | -0.022 |
| 14 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.439 | 1.461 | -0.023 |
| 15 ★ | GPT-6 Luna Medium | $35.11 | 0.278 | 0.304 | -0.026 |
| 16 | Claude Sonnet 5.6 Medium | $510.10 | 1.104 | 1.138 | -0.035 |
| 17 | GPT-6.3 Astra High | $1,688.99 | 1.372 | 1.414 | -0.042 |
| 18 | Claude Sonnet 5.6 Low | $390.71 | 1.006 | 1.051 | -0.045 |
| 19 | GPT-6.3 Astra xHigh | $2,491.69 | 1.407 | 1.465 | -0.058 |
| 20 ★ | GPT-6.1 Terra High | $228.91 | 0.797 | 0.859 | -0.063 |
| 21 | Claude Sonnet 5.6 High | $964.77 | 1.246 | 1.309 | -0.064 |
| 22 | GPT-6.2 Sol Max | $1,014.37 | 1.250 | 1.320 | -0.070 |
| 23 | Claude Fable 5.2 Max | $23,286.55 | 1.490 | 1.574 | -0.084 |
| 24 | Claude Sonnet 5.6 xHigh | $1,862.22 | 1.339 | 1.428 | -0.090 |
| 25 | GPT-6 Luna High | $68.09 | 0.344 | 0.453 | -0.109 |
| 26 | Claude Fable 5.2 xHigh | $12,391.71 | 1.431 | 1.562 | -0.131 |
| 27 | GPT-6.1 Terra xHigh | $356.49 | 0.882 | 1.020 | -0.138 |
| 28 | Claude Sonnet 5.6 Max | $4,953.67 | 1.377 | 1.523 | -0.146 |
| 29 | Claude Fable 5.2 High | $7,220.02 | 1.379 | 1.543 | -0.164 |
| 30 ★ | GPT-6.3 Astra Low | $320.62 | 0.801 | 0.982 | -0.181 |
| 31 | GPT-6 Luna xHigh | $102.56 | 0.377 | 0.575 | -0.198 |
| 32 | Gemini 4 Neon xHigh | $7,688.97 | 1.346 | 1.546 | -0.200 |
| 33 | Claude Fable 5.2 Medium | $3,035.61 | 1.280 | 1.486 | -0.206 |
| 34 | Gemini 4 Neon High | $3,604.17 | 1.270 | 1.501 | -0.230 |
| 35 | GPT-6.1 Terra Max | $932.54 | 1.056 | 1.302 | -0.245 |
| 36 | Claude Fable 5.2 Low | $2,470.15 | 1.171 | 1.464 | -0.294 |
| 37 | Gemini Helium xHigh | $4,271.66 | 1.216 | 1.514 | -0.298 |
| 38 | GPT-6 Luna Max | $180.51 | 0.466 | 0.772 | -0.306 |
| 39 | Claude Haiku 5.5 Low | $111.50 | 0.285 | 0.602 | -0.317 |
| 40 | Gemini Helium Low | $168.62 | 0.403 | 0.747 | -0.344 |
| 41 | Gemini 4 Neon Medium | $1,710.99 | 1.066 | 1.416 | -0.350 |
| 42 | Gemini 4 Carbon Medium | $5,582.57 | 1.166 | 1.530 | -0.364 |
| 43 | Gemini 4 Carbon High | $7,869.06 | 1.178 | 1.547 | -0.368 |
| 44 | Gemini Helium High | $1,699.12 | 1.045 | 1.415 | -0.370 |
| 45 | Gemini Helium Medium | $660.51 | 0.774 | 1.214 | -0.441 |
| 46 | Gemini 4 Carbon Low | $5,763.61 | 1.056 | 1.532 | -0.476 |
| 47 | Gemini 4 Neon Low | $767.50 | 0.750 | 1.254 | -0.504 |
| 48 | Claude Haiku 5.5 Medium | $273.45 | 0.395 | 0.925 | -0.530 |
| 49 | Claude Haiku 5.5 High | $500.97 | 0.488 | 1.133 | -0.645 |
| 50 | Claude Haiku 5.5 xHigh | $814.24 | 0.609 | 1.269 | -0.661 |
| 51 | Claude Haiku 5.5 Max | $1,440.90 | 0.695 | 1.388 | -0.694 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| OpenAI | 20 | -0.061 | -0.034 | +0.098 |
| Anthropic | 20 | -0.203 | -0.110 | +0.038 |
| Google | 11 | -0.359 | -0.364 | -0.200 |

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Score.** Each raw score is divided by that benchmark’s average across the 51 settings. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
2. **Cost.** A setting’s cost is the sum of its nine run costs.
3. **Ranking.** We find the efficient settings at full precision and fit one [Akaike-weighted curve](frontier.py) to their costs and scores. We evaluate that curve at every setting’s own cost and rank the resulting differences from highest to lowest.

| Benchmark | Weight | Average score | Average cost |
| --- | ---: | ---: | ---: |
| FrontierCode-AA 2.0 | 20.0% | 36.8 | $509.60 |
| AA-Briefcase v1.1 | 18.4% | 1,483.9 | $470.44 |
| Terminal-Bench-Science 0.1 | 18.1% | 46.9 | $461.37 |
| FrontierPhysics | 14.1% | 15.6 | $360.16 |
| HLE-Diamond | 10.8% | 51.5 | $275.38 |
| Terminal-Bench 4.1 | 9.5% | 46.9 | $241.98 |
| AA-Omniscience v1.1 | 4.2% | 38.5 | $107.96 |
| AutomationBench-AA v1.5 | 3.3% | 65.8 | $84.38 |
| GDP.pdf v1.1 | 1.6% | 39.0 | $41.07 |

AA-Briefcase is an Elo rating. AA-Omniscience can be negative, and is for every GPT-6 Luna setting. Scores are relative to the average setting, so adding or removing a setting changes every score.

### Curve fit

Scores level off at both ends of the price range, so the average includes an S-curve with a floor and a ceiling. It carries nearly all of the weight. Predicting each efficient setting from the others gives a typical error of 0.071, compared with 0.135 for a semi-log curve.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 17$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **S-Curve ($0.091 + 1.497 / (1 + (217.1/C)^{0.988})$)** | **4** | **Yes** | **0.9806** | **0.9761** | **0.0599** | **0.0402** | **-80.3** | **99.9%** | **0.0711** |
| **Semi-Log ($-0.362 + 0.229\ln C$)** | **2** | **Yes** | **0.9294** | **0.9247** | **0.1142** | **0.1055** | **-65.9** | **0.1%** | **0.1354** |
| **Shifted Log ($-0.471 + 0.245\ln(C + 4.592)$)** | **3** | **Yes** | **0.9343** | **0.9249** | **0.1101** | **0.0999** | **-63.7** | **0.0%** | **0.1409** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9298 | 0.9197 | 0.1139 | 0.1055 | -62.5 | — | — |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.9294** | **0.9193** | **0.1142** | **0.1055** | **-62.4** | **0.0%** | **0.1385** |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.3835 | 0.3424 | 0.3374 | 0.2902 | -29.1 | — | — |

</details>

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds both workbooks, three figures and `docs/index.html`. To update the results, replace the source workbook and run it again. The tests check the build against the workbook’s own `Scores Scaled`, `Final` and `Pareto` sheets.

Earlier versions ranked models by Arena score. The Arena and Briefcase files in `data/`, the `arena_*` files in `outputs/` and the code in `research/` are left over from then and are not part of the build.
