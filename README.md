# Tokenomics · Benchmark quality and API cost

This compares **54 settings across 12 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded through **December 22, 2026**. A setting is one model at one effort level. **Claude Opus 5.6 Max** scores highest at **1.579**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Opus 5.6 Low** leads. It scores 1.386 for `$1,028.85`, which is 0.113 above the fitted curve. **Claude Opus 5.6 Medium** is second, scoring 1.394 for `$1,172.34`. Opus 5.6 Max adds 0.193 to the Low score at 7.6 times the cost.

For less money, **GPT-6.2 Sol High** ranks third, scoring 1.183 for `$466.83`. Under `$100`, Meta’s **Muse Ember 1.1 High** is the best value. It ranks fifth overall, scoring 0.677 for `$48.86`. Muse Ember 1.1 Max scores higher than GPT-6.1 Terra Medium for about half the cost.

Claude Fable 5.2 Max costs the most at `$23,286.55` and scores 1.518. Opus 5.6 Max scores higher for about a third of that. The 18 settings on the API Pareto frontier are from OpenAI (10), Anthropic (5, all Opus 5.6) and Muse (3, all Muse Ember 1.1).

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
| 11 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.100 | +0.021 |
| 31 ★ | GPT-6 Luna Medium | $35.11 | 0.280 | 0.521 | -0.241 |
| 5 ★ | Muse Ember 1.1 High | $48.86 | 0.677 | 0.594 | +0.083 |
| 6 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.727 | 0.644 | +0.082 |
| 8 ★ | Muse Ember 1.1 Max | $73.64 | 0.758 | 0.685 | +0.073 |
| 20 ★ | GPT-6.2 Sol Low | $150.11 | 0.798 | 0.845 | -0.047 |
| 23 ★ | GPT-6.1 Terra High | $228.91 | 0.808 | 0.940 | -0.132 |
| 30 ★ | GPT-6.3 Astra Low | $320.62 | 0.814 | 1.016 | -0.202 |
| 4 ★ | GPT-6.2 Sol Medium | $324.08 | 1.102 | 1.018 | +0.084 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.183 | 1.100 | +0.084 |
| 10 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.191 | 1.154 | +0.037 |
| 9 ★ | GPT-6.3 Astra Medium | $832.76 | 1.298 | 1.227 | +0.072 |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.386 | 1.272 | +0.113 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.394 | 1.300 | +0.094 |
| 7 ★ | Claude Opus 5.6 High | $1,560.01 | 1.442 | 1.361 | +0.081 |
| 13 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.464 | 1.452 | +0.012 |
| 21 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.542 | 1.642 | -0.101 |
| 22 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.579 | 1.691 | -0.113 |

## All 54 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.386 | 1.272 | +0.113 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.394 | 1.300 | +0.094 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.183 | 1.100 | +0.084 |
| 4 ★ | GPT-6.2 Sol Medium | $324.08 | 1.102 | 1.018 | +0.084 |
| 5 ★ | Muse Ember 1.1 High | $48.86 | 0.677 | 0.594 | +0.083 |
| 6 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.727 | 0.644 | +0.082 |
| 7 ★ | Claude Opus 5.6 High | $1,560.01 | 1.442 | 1.361 | +0.081 |
| 8 ★ | Muse Ember 1.1 Max | $73.64 | 0.758 | 0.685 | +0.073 |
| 9 ★ | GPT-6.3 Astra Medium | $832.76 | 1.298 | 1.227 | +0.072 |
| 10 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.191 | 1.154 | +0.037 |
| 11 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.100 | +0.021 |
| 12 | GPT-6.3 Astra High | $1,688.99 | 1.397 | 1.378 | +0.019 |
| 13 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.464 | 1.452 | +0.012 |
| 14 | Claude Sonnet 5.6 High | $964.77 | 1.267 | 1.258 | +0.009 |
| 15 | Claude Sonnet 5.6 Medium | $510.10 | 1.122 | 1.119 | +0.003 |
| 16 | GPT-6.2 Sol Max | $1,014.37 | 1.272 | 1.269 | +0.003 |
| 17 | GPT-6.3 Astra xHigh | $2,491.69 | 1.433 | 1.459 | -0.026 |
| 18 | Claude Sonnet 5.6 xHigh | $1,862.22 | 1.362 | 1.398 | -0.036 |
| 19 | Claude Sonnet 5.6 Low | $390.71 | 1.023 | 1.060 | -0.037 |
| 20 ★ | GPT-6.2 Sol Low | $150.11 | 0.798 | 0.845 | -0.047 |
| 21 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.542 | 1.642 | -0.101 |
| 22 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.579 | 1.691 | -0.113 |
| 23 ★ | GPT-6.1 Terra High | $228.91 | 0.808 | 0.940 | -0.132 |
| 24 | GPT-6.1 Terra Medium | $148.52 | 0.701 | 0.843 | -0.142 |
| 25 | GPT-6.1 Terra xHigh | $356.49 | 0.895 | 1.040 | -0.144 |
| 26 | GPT-6.1 Terra Max | $932.54 | 1.073 | 1.251 | -0.178 |
| 27 | GPT-6.1 Terra Low | $62.58 | 0.469 | 0.649 | -0.180 |
| 28 | Claude Fable 5.2 Medium | $3,035.61 | 1.303 | 1.500 | -0.197 |
| 29 | Claude Sonnet 5.6 Max | $4,953.67 | 1.402 | 1.600 | -0.198 |
| 30 ★ | GPT-6.3 Astra Low | $320.62 | 0.814 | 1.016 | -0.202 |
| 31 ★ | GPT-6 Luna Medium | $35.11 | 0.280 | 0.521 | -0.241 |
| 32 | Gemini 4 Neon High | $3,604.17 | 1.292 | 1.535 | -0.243 |
| 33 | Claude Fable 5.2 Low | $2,470.15 | 1.192 | 1.457 | -0.266 |
| 34 | Claude Fable 5.2 High | $7,220.02 | 1.404 | 1.675 | -0.271 |
| 35 | Gemini 4 Neon Medium | $1,710.99 | 1.083 | 1.381 | -0.297 |
| 36 | Gemini Helium High | $1,699.12 | 1.062 | 1.379 | -0.317 |
| 37 | Gemini 4 Neon xHigh | $7,688.97 | 1.370 | 1.687 | -0.318 |
| 38 | GPT-6 Luna High | $68.09 | 0.346 | 0.667 | -0.321 |
| 39 | Claude Fable 5.2 xHigh | $12,391.71 | 1.457 | 1.781 | -0.324 |
| 40 | Gemini Helium xHigh | $4,271.66 | 1.236 | 1.570 | -0.334 |
| 41 | GPT-6 Luna xHigh | $102.56 | 0.380 | 0.759 | -0.379 |
| 42 | Claude Fable 5.2 Max | $23,286.55 | 1.518 | 1.904 | -0.386 |
| 43 | Gemini Helium Medium | $660.51 | 0.785 | 1.176 | -0.391 |
| 44 | GPT-6 Luna Max | $180.51 | 0.470 | 0.887 | -0.416 |
| 45 | Gemini 4 Carbon Medium | $5,582.57 | 1.185 | 1.624 | -0.438 |
| 46 | Gemini 4 Neon Low | $767.50 | 0.762 | 1.209 | -0.447 |
| 47 | Gemini Helium Low | $168.62 | 0.408 | 0.871 | -0.463 |
| 48 | Claude Haiku 5.5 Low | $111.50 | 0.287 | 0.778 | -0.491 |
| 49 | Gemini 4 Carbon High | $7,869.06 | 1.198 | 1.692 | -0.494 |
| 50 | Gemini 4 Carbon Low | $5,763.61 | 1.073 | 1.630 | -0.557 |
| 51 | Claude Haiku 5.5 Medium | $273.45 | 0.398 | 0.980 | -0.582 |
| 52 | Claude Haiku 5.5 xHigh | $814.24 | 0.615 | 1.222 | -0.606 |
| 53 | Claude Haiku 5.5 High | $500.97 | 0.493 | 1.115 | -0.623 |
| 54 | Claude Haiku 5.5 Max | $1,440.90 | 0.703 | 1.344 | -0.641 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.080 | +0.082 | +0.083 |
| OpenAI | 20 | -0.110 | -0.117 | +0.084 |
| Anthropic | 20 | -0.223 | -0.197 | +0.113 |
| Google | 11 | -0.391 | -0.391 | -0.243 |

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Score.** Each raw score is divided by that benchmark’s average across the 54 settings. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
2. **Cost.** A setting’s cost is the sum of its nine run costs.
3. **Ranking.** We find the efficient settings at full precision and fit one [Akaike-weighted curve](frontier.py) to their costs and scores. We evaluate that curve at every setting’s own cost and rank the resulting differences from highest to lowest.

| Benchmark | Weight | Average score | Average cost |
| --- | ---: | ---: | ---: |
| FrontierCode-AA 2.0 | 20.0% | 36.3 | $481.66 |
| AA-Briefcase v1.1 | 18.4% | 1,484.1 | $444.70 |
| Terminal-Bench-Science 0.1 | 18.1% | 45.8 | $436.47 |
| FrontierPhysics | 14.1% | 15.1 | $340.52 |
| HLE-Diamond | 10.8% | 50.3 | $260.83 |
| Terminal-Bench 4.1 | 9.5% | 46.9 | $228.99 |
| AA-Omniscience v1.1 | 4.2% | 36.8 | $102.17 |
| AutomationBench-AA v1.5 | 3.3% | 65.4 | $79.76 |
| GDP.pdf v1.1 | 1.6% | 39.3 | $38.85 |

AA-Briefcase is an Elo rating. AA-Omniscience can be negative, and is for every GPT-6 Luna setting. Scores are relative to the average setting, so adding or removing a setting changes every score.

### Curve fit

No single shape clearly fits best, so the average draws on all four. A semi-log curve carries 62% of the weight, and an S-curve with a floor and a ceiling carries 15%. Predicting each efficient setting from the others gives a typical error of 0.127, about the same as the semi-log curve alone (0.125).

The averaged curve keeps rising at high prices, but scores level off. At the cost of Claude Opus 5.6 Max, the curve expects 1.691 and the model scores 1.579. That is why the two most expensive efficient settings rank only 21st and 22nd.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 18$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($-0.243 + 0.217\ln C$)** | **2** | **Yes** | **0.9289** | **0.9245** | **0.1113** | **0.0963** | **-71.3** | **61.8%** | **0.1254** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9317 | 0.9226 | 0.1091 | 0.0935 | -68.7 | — | — |
| **S-Curve ($-0.089 + 1.868 / (1 + (154.1/C)^{0.580})$)** | **4** | **Yes** | **0.9446** | **0.9327** | **0.0983** | **0.0754** | **-68.5** | **15.1%** | **0.1347** |
| **Shifted Log ($-0.250 + 0.218\ln(C + 0.305)$)** | **3** | **Yes** | **0.9290** | **0.9195** | **0.1113** | **0.0962** | **-68.0** | **11.6%** | **0.1279** |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.9289** | **0.9195** | **0.1113** | **0.0963** | **-68.0** | **11.5%** | **0.1254** |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.3978 | 0.3602 | 0.3239 | 0.2726 | -32.9 | — | — |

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
