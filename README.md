# Tokenomics · Benchmark quality and API cost

This compares **54 settings across 12 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded through **December 22, 2026**. A setting is one model at one effort level. **Claude Opus 5.6 Max** scores highest at **1.579**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Opus 5.6 Low** leads. It scores 1.386 for `$1,028.85`, which is 0.121 above the fitted line. **Claude Opus 5.6 Medium** is second, scoring 1.394 for `$1,172.34`. Opus 5.6 Max adds 0.193 to the Low score at 7.6 times the cost.

For less money, **GPT-6.2 Sol High** ranks third, scoring 1.183 for `$466.83`. Under `$100`, Meta’s **Muse Ember 1.1** is the best value. Its three settings rank seventh to ninth, scoring 0.677 to 0.758 for `$48.86` to `$73.64`. Muse Ember 1.1 Max scores higher than GPT-6.1 Terra Medium for about half the cost.

Claude Fable 5.2 Max costs the most at `$23,286.55` and scores 1.518. Opus 5.6 Max scores higher for about a third of that. The 18 settings on the API Pareto frontier are from OpenAI (10), Anthropic (5, all Opus 5.6) and Muse (3, all Muse Ember 1.1).

![API scores, costs, Pareto settings and value ranking](outputs/aa_score_vs_cost_ranking.png)

## Which effort is best for each model?

The ranking above compares every setting with every other. If you’ve already picked a model, this table compares only that model’s efforts. It fits a separate line to each model and shows how far each setting scores above or below it. The best effort is in bold.

| Model | Best effort | Low | Medium | High | xHigh | Max | Doubling cost adds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | High | -0.003 | -0.007 | **+0.014** | -0.004 | -0.001 | 0.065 |
| GPT-6.2 Sol | Medium | -0.055 | **+0.059** | +0.051 | -0.002 | -0.052 | 0.171 |
| GPT-6.3 Astra | Medium | -0.125 | **+0.135** | +0.068 | +0.012 | -0.090 | 0.163 |
| Muse Ember 1.1 | xHigh | — | — | -0.001 | **+0.003** | -0.002 | 0.138 |
| GPT-6 Luna | Max | +0.011 | -0.015 | -0.009 | -0.013 | **+0.026** | 0.064 |
| Claude Sonnet 5.6 | High | -0.057 | +0.003 | **+0.054** | +0.052 | -0.052 | 0.102 |
| GPT-6.1 Terra | High | -0.026 | +0.013 | **+0.024** | +0.013 | -0.024 | 0.155 |
| Claude Fable 5.2 | Medium | -0.047 | **+0.037** | +0.023 | +0.005 | -0.018 | 0.092 |
| Gemini 4 Neon | High | -0.055 | +0.053 | **+0.063** | -0.061 | — | 0.185 |
| Gemini Helium | High | -0.014 | +0.007 | **+0.037** | -0.029 | — | 0.181 |
| Gemini 4 Carbon | Medium | -0.062 | **+0.056** | +0.006 | — | — | 0.127 |
| Claude Haiku 5.5 | Low | **+0.019** | -0.019 | -0.026 | +0.016 | +0.009 | 0.115 |

- **Claude Opus 5.6** is best at High, but its efforts are almost equally good value. All five are within 0.015 of the line, so choose by budget. Low leads the overall ranking because doubling the cost of Opus adds only 0.065, compared with 0.151 on the line for all models.
- **GPT-6.3 Astra** has the clearest winner. Medium scores 1.298 and Low scores 0.814, for 2.6 times the cost.
- **Four models are close calls**, with less than 0.01 between first and second: Claude Sonnet 5.6 (High, then xHigh), Claude Haiku 5.5 (Low, then xHigh), Muse Ember 1.1 (xHigh, then High) and GPT-6.2 Sol (Medium, then High).

Compare values within a row, not between models. They are the same at every [subscription price](SUBSCRIPTIONS.md), because a plan’s subsidy applies to all of a model’s efforts equally.

## Reading the rankings

- **Score** combines the nine benchmarks. A score of 1.2 is 20% above the average setting. The weights are our own, so scores differ from the [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/methodology/intelligence-benchmarking), which uses the same benchmarks.
- **Cost** is the total in USD to run all nine benchmarks once with that setting.
- **Pareto efficiency** means no alternative costs less for equal or better quality, or scores higher at the same price.
- **Value** is the setting’s score minus the fitted score at its cost. The fitted line follows the efficient settings and smooths over individual price differences. An efficient setting can sit below it.
- Provider selections in the [explorer](https://masonpetrosky.github.io/tokenomics/) refit the frontier for the selected group. Search, sorting and the Pareto filter preserve the ranks within that group.

## API Pareto frontier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 11 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.094 | +0.027 |
| 32 ★ | GPT-6 Luna Medium | $35.11 | 0.280 | 0.531 | -0.251 |
| 8 ★ | Muse Ember 1.1 High | $48.86 | 0.677 | 0.603 | +0.074 |
| 7 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.727 | 0.652 | +0.074 |
| 9 ★ | Muse Ember 1.1 Max | $73.64 | 0.758 | 0.692 | +0.066 |
| 20 ★ | GPT-6.2 Sol Low | $150.11 | 0.798 | 0.847 | -0.049 |
| 23 ★ | GPT-6.1 Terra High | $228.91 | 0.808 | 0.938 | -0.130 |
| 29 ★ | GPT-6.3 Astra Low | $320.62 | 0.814 | 1.012 | -0.198 |
| 4 ★ | GPT-6.2 Sol Medium | $324.08 | 1.102 | 1.014 | +0.088 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.183 | 1.093 | +0.090 |
| 10 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.191 | 1.147 | +0.044 |
| 6 ★ | GPT-6.3 Astra Medium | $832.76 | 1.298 | 1.219 | +0.079 |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.386 | 1.265 | +0.121 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.394 | 1.293 | +0.101 |
| 5 ★ | Claude Opus 5.6 High | $1,560.01 | 1.442 | 1.355 | +0.087 |
| 14 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.464 | 1.450 | +0.015 |
| 21 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.542 | 1.653 | -0.111 |
| 22 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.579 | 1.706 | -0.127 |

## All 54 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.386 | 1.265 | +0.121 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.394 | 1.293 | +0.101 |
| 3 ★ | GPT-6.2 Sol High | $466.83 | 1.183 | 1.093 | +0.090 |
| 4 ★ | GPT-6.2 Sol Medium | $324.08 | 1.102 | 1.014 | +0.088 |
| 5 ★ | Claude Opus 5.6 High | $1,560.01 | 1.442 | 1.355 | +0.087 |
| 6 ★ | GPT-6.3 Astra Medium | $832.76 | 1.298 | 1.219 | +0.079 |
| 7 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.727 | 0.652 | +0.074 |
| 8 ★ | Muse Ember 1.1 High | $48.86 | 0.677 | 0.603 | +0.074 |
| 9 ★ | Muse Ember 1.1 Max | $73.64 | 0.758 | 0.692 | +0.066 |
| 10 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.191 | 1.147 | +0.044 |
| 11 ★ | GPT-6 Luna Low | $4.70 | 0.121 | 0.094 | +0.027 |
| 12 | GPT-6.3 Astra High | $1,688.99 | 1.397 | 1.373 | +0.024 |
| 13 | Claude Sonnet 5.6 High | $964.77 | 1.267 | 1.251 | +0.016 |
| 14 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.464 | 1.450 | +0.015 |
| 15 | GPT-6.2 Sol Max | $1,014.37 | 1.272 | 1.262 | +0.010 |
| 16 | Claude Sonnet 5.6 Medium | $510.10 | 1.122 | 1.112 | +0.010 |
| 17 | GPT-6.3 Astra xHigh | $2,491.69 | 1.433 | 1.457 | -0.024 |
| 18 | Claude Sonnet 5.6 Low | $390.71 | 1.023 | 1.054 | -0.032 |
| 19 | Claude Sonnet 5.6 xHigh | $1,862.22 | 1.362 | 1.394 | -0.032 |
| 20 ★ | GPT-6.2 Sol Low | $150.11 | 0.798 | 0.847 | -0.049 |
| 21 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.542 | 1.653 | -0.111 |
| 22 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.579 | 1.706 | -0.127 |
| 23 ★ | GPT-6.1 Terra High | $228.91 | 0.808 | 0.938 | -0.130 |
| 24 | GPT-6.1 Terra xHigh | $356.49 | 0.895 | 1.035 | -0.139 |
| 25 | GPT-6.1 Terra Medium | $148.52 | 0.701 | 0.844 | -0.143 |
| 26 | GPT-6.1 Terra Max | $932.54 | 1.073 | 1.244 | -0.170 |
| 27 | GPT-6.1 Terra Low | $62.58 | 0.469 | 0.656 | -0.188 |
| 28 | Claude Fable 5.2 Medium | $3,035.61 | 1.303 | 1.500 | -0.197 |
| 29 ★ | GPT-6.3 Astra Low | $320.62 | 0.814 | 1.012 | -0.198 |
| 30 | Claude Sonnet 5.6 Max | $4,953.67 | 1.402 | 1.606 | -0.205 |
| 31 | Gemini 4 Neon High | $3,604.17 | 1.292 | 1.537 | -0.245 |
| 32 ★ | GPT-6 Luna Medium | $35.11 | 0.280 | 0.531 | -0.251 |
| 33 | Claude Fable 5.2 Low | $2,470.15 | 1.192 | 1.455 | -0.264 |
| 34 | Claude Fable 5.2 High | $7,220.02 | 1.404 | 1.688 | -0.284 |
| 35 | Gemini 4 Neon Medium | $1,710.99 | 1.083 | 1.375 | -0.292 |
| 36 | Gemini Helium High | $1,699.12 | 1.062 | 1.374 | -0.312 |
| 37 | GPT-6 Luna High | $68.09 | 0.346 | 0.675 | -0.329 |
| 38 | Gemini 4 Neon xHigh | $7,688.97 | 1.370 | 1.702 | -0.332 |
| 39 | Gemini Helium xHigh | $4,271.66 | 1.236 | 1.574 | -0.338 |
| 40 | Claude Fable 5.2 xHigh | $12,391.71 | 1.457 | 1.806 | -0.348 |
| 41 | Gemini Helium Medium | $660.51 | 0.785 | 1.169 | -0.383 |
| 42 | GPT-6 Luna xHigh | $102.56 | 0.380 | 0.764 | -0.384 |
| 43 | GPT-6 Luna Max | $180.51 | 0.470 | 0.887 | -0.416 |
| 44 | Claude Fable 5.2 Max | $23,286.55 | 1.518 | 1.943 | -0.425 |
| 45 | Gemini 4 Neon Low | $767.50 | 0.762 | 1.201 | -0.439 |
| 46 | Gemini 4 Carbon Medium | $5,582.57 | 1.185 | 1.632 | -0.447 |
| 47 | Gemini Helium Low | $168.62 | 0.408 | 0.872 | -0.464 |
| 48 | Claude Haiku 5.5 Low | $111.50 | 0.287 | 0.782 | -0.495 |
| 49 | Gemini 4 Carbon High | $7,869.06 | 1.198 | 1.707 | -0.509 |
| 50 | Gemini 4 Carbon Low | $5,763.61 | 1.073 | 1.639 | -0.567 |
| 51 | Claude Haiku 5.5 Medium | $273.45 | 0.398 | 0.977 | -0.579 |
| 52 | Claude Haiku 5.5 xHigh | $814.24 | 0.615 | 1.214 | -0.599 |
| 53 | Claude Haiku 5.5 High | $500.97 | 0.493 | 1.109 | -0.616 |
| 54 | Claude Haiku 5.5 Max | $1,440.90 | 0.703 | 1.338 | -0.635 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.072 | +0.074 | +0.074 |
| OpenAI | 20 | -0.108 | -0.121 | +0.090 |
| Anthropic | 20 | -0.224 | -0.201 | +0.121 |
| Google | 11 | -0.394 | -0.383 | -0.245 |

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Score.** Each raw score is divided by that benchmark’s average across the 54 settings. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
2. **Cost.** A setting’s cost is the sum of its nine run costs.
3. **Ranking.** We find the efficient settings at full precision and fit a [semi-log line](frontier.py) to their costs and scores. We evaluate that line at every setting’s own cost and rank the resulting differences from highest to lowest.
4. **Best effort.** We fit another semi-log line to each model’s settings alone and rank its efforts the same way. These lines use every setting, not only the efficient ones, because each model has only three to five. When a model’s scores level off as cost rises, its line favors the middle efforts.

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

API prices use a semi-log line, which is straight on the chart above. Each doubling of cost adds 0.151 to the fitted score. [Subscription tiers](SUBSCRIPTIONS.md) use a curve that starts at zero and levels off, $L \cdot C / (C + h)$. At `$100` per month its ceiling $L$ is 1.713, and it passes half of that at an effective cost of `$6.27`.

Both have two parameters, because each is fitted to only 13 to 18 efficient settings. We chose them by how well they predict models they haven’t seen. We removed one model at a time, refitted to the rest, and measured how far off the fit was on the missing model’s efficient settings. Each cell shows the typical miss on the settings used for the fit, then on unseen models. The curve we use is in bold.

| Typical miss, fitted → unseen | API | `$20` | `$100` | `$200` |
| --- | ---: | ---: | ---: | ---: |
| Semi-log line | **0.111 → 0.135** | 0.190 → 0.252 | 0.152 → 0.157 | 0.152 → 0.159 |
| Two-parameter curve that levels off | 0.125 → 0.175 | **0.134 → 0.177** | **0.065 → 0.078** | **0.065 → 0.080** |
| Average of four curves | 0.108 → 0.225 | 0.077 → 0.148 | 0.027 → 0.077 | 0.029 → 0.078 |

Subscription tiers used the average until December 23, 2026. It was overfit. Nearly all its weight went to a four-parameter S-curve that followed its own points closely, so its miss grew 1.9 to 2.8 times on unseen models. The two-parameter curve’s miss grows 1.2 to 1.3 times, and it predicts about as well at `$100` and `$200`. The average still predicts better at `$20`, but that rests on five models, and small changes to the plan multiples kept changing its leader.

The API line keeps rising at high prices, but scores level off. At the cost of Claude Opus 5.6 Max, it expects 1.706 and the model scores 1.579. That is why the two most expensive efficient settings rank only 21st and 22nd.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 18$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | LOO-CV RMSE | Unseen-model RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($-0.243 + 0.217\ln C$)** | **2** | **Yes** | **0.9289** | **0.9245** | **0.1113** | **0.0963** | **-71.3** | **0.1254** | **0.1346** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9317 | 0.9226 | 0.1091 | 0.0935 | -68.7 | — | — |
| S-Curve ($-0.089 + 1.868 / (1 + (154.1/C)^{0.580})$) | 4 | Yes | 0.9446 | 0.9327 | 0.0983 | 0.0754 | -68.5 | 0.1347 | 0.2230 |
| Shifted Log ($-0.250 + 0.218\ln(C + 0.305)$) | 3 | Yes | 0.9290 | 0.9195 | 0.1113 | 0.0962 | -68.0 | 0.1279 | 0.1400 |
| Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$) | 3 | Yes | 0.9289 | 0.9195 | 0.1113 | 0.0963 | -68.0 | 0.1254 | 0.1346 |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.3978 | 0.3602 | 0.3239 | 0.2726 | -32.9 | — | — |
| Saturating ($1.497 \cdot C / (C + 112.1)$) *(form used for subscriptions)* | 2 | Yes | 0.9102 | 0.9046 | 0.1251 | 0.0953 | -67.1 | 0.1452 | 0.1749 |
| Average of the semi-log, Box-Cox, shifted log and S-curve fits *(not used)* | — | Yes | 0.9330 | — | 0.1080 | 0.0929 | — | 0.1271 | 0.2246 |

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
