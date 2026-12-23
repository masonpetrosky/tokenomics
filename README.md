# Tokenomics · Benchmark quality and API cost

This compares **49 settings across 11 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded through **December 22, 2026**. A setting is one model at one effort level, and only [models less than three months old](#inputs-and-method) on that date are included. **Claude Opus 5.6 Max** scores highest at **1.471**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Opus 5.6 Low** leads. It scores 1.293 for `$1,028.85`, which is 0.109 above the fitted line. **Claude Opus 5.6 Medium** is second, scoring 1.301 for `$1,172.34`. Opus 5.6 Max adds 0.178 to the Low score at 7.6 times the cost.

For less money, **GPT-6.2 Sol High** ranks fourth, scoring 1.105 for `$466.83`. Under `$100`, Meta’s **Muse Ember 1.1** is the best value. Its three settings rank ninth, 11th and 12th, scoring 0.638 to 0.714 for `$48.86` to `$73.64`. Muse Ember 1.1 Max scores higher than GPT-6.1 Terra Medium for about half the cost. If cost matters about 15% more to you than [the line assumes](#curve-fit), Muse Ember 1.1 High becomes the best value overall.

Claude Fable 5.2 Max costs the most at `$23,286.55` and scores 1.415. Opus 5.6 Max scores higher for about a third of that. The 16 settings on the API Pareto frontier are from OpenAI (8), Anthropic (5, all Opus 5.6) and Muse (3, all Muse Ember 1.1).

![API scores, costs, Pareto settings and value ranking](outputs/aa_score_vs_cost_ranking.png)

## Which effort is best for each model?

The ranking above compares every setting with every other. If you’ve already picked a model, this table compares only that model’s efforts. It fits a separate line to each model and shows how far each setting scores above or below it. The best effort is in bold.

| Model | Best effort | Low | Medium | High | xHigh | Max | Doubling cost adds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | High | -0.003 | -0.006 | **+0.013** | -0.004 | -0.001 | 0.060 |
| GPT-6.2 Sol | Medium | -0.051 | **+0.055** | +0.047 | -0.002 | -0.049 | 0.159 |
| GPT-6.3 Astra | Medium | -0.116 | **+0.126** | +0.063 | +0.011 | -0.084 | 0.151 |
| Muse Ember 1.1 | xHigh | — | — | -0.001 | **+0.002** | -0.001 | 0.130 |
| Claude Sonnet 5.6 | High | -0.053 | +0.002 | **+0.051** | +0.048 | -0.048 | 0.094 |
| GPT-6.1 Terra | High | -0.025 | +0.013 | **+0.023** | +0.012 | -0.022 | 0.143 |
| Claude Fable 5.2 | Medium | -0.044 | **+0.034** | +0.022 | +0.005 | -0.017 | 0.085 |
| Gemini 4 Neon | High | -0.051 | +0.049 | **+0.059** | -0.056 | — | 0.171 |
| Gemini Helium | High | -0.013 | +0.006 | **+0.034** | -0.027 | — | 0.168 |
| Gemini 4 Carbon | Medium | -0.058 | **+0.052** | +0.005 | — | — | 0.118 |
| Claude Haiku 5.5 | Low | **+0.018** | -0.017 | -0.023 | +0.015 | +0.008 | 0.108 |

- **Claude Opus 5.6** is best at High, but its efforts are almost equally good value. All five are within 0.014 of the line, so choose by budget. Low leads the overall ranking because doubling the cost of Opus adds only 0.060, compared with 0.129 on the line for all models.
- **GPT-6.3 Astra** has the clearest winner. Medium scores 1.210 and Low scores 0.760, for 2.6 times the cost.
- **Six models are close calls**, with first and second within 0.01 of each other: Claude Sonnet 5.6 (High, then xHigh), Claude Haiku 5.5 (Low, then xHigh), Muse Ember 1.1 (xHigh, then High), GPT-6.2 Sol (Medium, then High), Gemini 4 Neon (High, then Medium) and GPT-6.1 Terra (High, then Medium).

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
| 12 ★ | Muse Ember 1.1 High | $48.86 | 0.638 | 0.616 | +0.022 |
| 9 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.684 | 0.659 | +0.025 |
| 11 ★ | Muse Ember 1.1 Max | $73.64 | 0.714 | 0.693 | +0.022 |
| 19 ★ | GPT-6.2 Sol Low | $150.11 | 0.747 | 0.825 | -0.078 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.758 | 0.904 | -0.146 |
| 28 ★ | GPT-6.3 Astra Low | $320.62 | 0.760 | 0.967 | -0.207 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 1.030 | 0.969 | +0.061 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.105 | 1.037 | +0.068 |
| 7 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.113 | 1.083 | +0.030 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.210 | 1.145 | +0.066 |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.293 | 1.184 | +0.109 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.301 | 1.208 | +0.092 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.345 | 1.262 | +0.083 |
| 10 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.366 | 1.342 | +0.023 |
| 20 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.437 | 1.517 | -0.080 |
| 21 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.471 | 1.562 | -0.092 |

## All 49 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.293 | 1.184 | +0.109 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.301 | 1.208 | +0.092 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.345 | 1.262 | +0.083 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.105 | 1.037 | +0.068 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.210 | 1.145 | +0.066 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 1.030 | 0.969 | +0.061 |
| 7 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.113 | 1.083 | +0.030 |
| 8 | GPT-6.3 Astra High | $1,688.99 | 1.303 | 1.276 | +0.026 |
| 9 ★ | Muse Ember 1.1 xHigh | $61.38 | 0.684 | 0.659 | +0.025 |
| 10 ★ | Claude Opus 5.6 xHigh | $2,408.55 | 1.366 | 1.342 | +0.023 |
| 11 ★ | Muse Ember 1.1 Max | $73.64 | 0.714 | 0.693 | +0.022 |
| 12 ★ | Muse Ember 1.1 High | $48.86 | 0.638 | 0.616 | +0.022 |
| 13 | Claude Sonnet 5.6 High | $964.77 | 1.184 | 1.172 | +0.012 |
| 14 | GPT-6.2 Sol Max | $1,014.37 | 1.188 | 1.181 | +0.006 |
| 15 | Claude Sonnet 5.6 Medium | $510.10 | 1.049 | 1.053 | -0.004 |
| 16 | GPT-6.3 Astra xHigh | $2,491.69 | 1.336 | 1.349 | -0.013 |
| 17 | Claude Sonnet 5.6 xHigh | $1,862.22 | 1.271 | 1.295 | -0.023 |
| 18 | Claude Sonnet 5.6 Low | $390.71 | 0.957 | 1.004 | -0.047 |
| 19 ★ | GPT-6.2 Sol Low | $150.11 | 0.747 | 0.825 | -0.078 |
| 20 ★ | GPT-6.3 Astra Max | $6,134.96 | 1.437 | 1.517 | -0.080 |
| 21 ★ | Claude Opus 5.6 Max | $7,842.85 | 1.471 | 1.562 | -0.092 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.758 | 0.904 | -0.146 |
| 23 | GPT-6.1 Terra xHigh | $356.49 | 0.839 | 0.987 | -0.148 |
| 24 | GPT-6.1 Terra Max | $932.54 | 1.003 | 1.166 | -0.163 |
| 25 | GPT-6.1 Terra Medium | $148.52 | 0.659 | 0.823 | -0.165 |
| 26 | Claude Sonnet 5.6 Max | $4,953.67 | 1.308 | 1.477 | -0.169 |
| 27 | Claude Fable 5.2 Medium | $3,035.61 | 1.215 | 1.386 | -0.170 |
| 28 ★ | GPT-6.3 Astra Low | $320.62 | 0.760 | 0.967 | -0.207 |
| 29 | Gemini 4 Neon High | $3,604.17 | 1.206 | 1.418 | -0.212 |
| 30 | GPT-6.1 Terra Low | $62.58 | 0.443 | 0.662 | -0.219 |
| 31 | Claude Fable 5.2 Low | $2,470.15 | 1.112 | 1.347 | -0.236 |
| 32 | Claude Fable 5.2 High | $7,220.02 | 1.310 | 1.547 | -0.237 |
| 33 | Gemini 4 Neon Medium | $1,710.99 | 1.013 | 1.279 | -0.266 |
| 34 | Gemini 4 Neon xHigh | $7,688.97 | 1.278 | 1.559 | -0.281 |
| 35 | Gemini Helium High | $1,699.12 | 0.994 | 1.277 | -0.284 |
| 36 | Claude Fable 5.2 xHigh | $12,391.71 | 1.359 | 1.648 | -0.289 |
| 37 | Gemini Helium xHigh | $4,271.66 | 1.155 | 1.449 | -0.294 |
| 38 | Claude Fable 5.2 Max | $23,286.55 | 1.415 | 1.765 | -0.350 |
| 39 | Gemini Helium Medium | $660.51 | 0.737 | 1.101 | -0.365 |
| 40 | Gemini 4 Carbon Medium | $5,582.57 | 1.107 | 1.499 | -0.392 |
| 41 | Gemini 4 Neon Low | $767.50 | 0.715 | 1.129 | -0.415 |
| 42 | Gemini 4 Carbon High | $7,869.06 | 1.119 | 1.563 | -0.444 |
| 43 | Gemini Helium Low | $168.62 | 0.387 | 0.847 | -0.460 |
| 44 | Claude Haiku 5.5 Low | $111.50 | 0.274 | 0.770 | -0.496 |
| 45 | Gemini 4 Carbon Low | $5,763.61 | 1.002 | 1.505 | -0.503 |
| 46 | Claude Haiku 5.5 Medium | $273.45 | 0.379 | 0.937 | -0.558 |
| 47 | Claude Haiku 5.5 xHigh | $814.24 | 0.582 | 1.140 | -0.558 |
| 48 | Claude Haiku 5.5 High | $500.97 | 0.468 | 1.050 | -0.582 |
| 49 | Claude Haiku 5.5 Max | $1,440.90 | 0.664 | 1.247 | -0.583 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.023 | +0.022 | +0.025 |
| OpenAI | 15 | -0.064 | -0.078 | +0.068 |
| Anthropic | 20 | -0.204 | -0.170 | +0.109 |
| Google | 11 | -0.356 | -0.365 | -0.212 |

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Age limit.** A model must be less than three months old on the date of the newest results, going by [Artificial Analysis release dates](data/model_releases.csv). GPT-6 Luna, released on September 22, is the only model in the workbook that this leaves out.
2. **Score.** Each raw score is divided by that benchmark’s average across the 49 settings. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
3. **Cost.** A setting’s cost is the sum of its nine run costs.
4. **Ranking.** We find the efficient settings at full precision and fit a [semi-log line](frontier.py) to their costs and scores. We evaluate that line at every setting’s own cost and rank the resulting differences from highest to lowest.
5. **Best effort.** We fit another semi-log line to each model’s settings alone and rank its efforts the same way. These lines use every setting, not only the efficient ones, because each model has only three to five. When a model’s scores level off as cost rises, its line favors the middle efforts.

| Benchmark | Weight | Average score | Average cost |
| --- | ---: | ---: | ---: |
| FrontierCode-AA 2.0 | 20.0% | 38.4 | $529.44 |
| AA-Briefcase v1.1 | 18.5% | 1,521.4 | $489.37 |
| Terminal-Bench-Science 0.1 | 18.0% | 50.1 | $478.70 |
| FrontierPhysics | 14.1% | 16.5 | $373.84 |
| HLE-Diamond | 10.8% | 53.7 | $286.90 |
| Terminal-Bench 4.1 | 9.5% | 51.1 | $251.31 |
| AA-Omniscience v1.1 | 4.2% | 41.9 | $112.33 |
| AutomationBench-AA v1.5 | 3.3% | 68.5 | $87.70 |
| GDP.pdf v1.1 | 1.6% | 40.4 | $42.69 |

AA-Briefcase is an Elo rating. AA-Omniscience can be negative, but isn’t for any of these settings. Scores are relative to the average setting, so adding or removing a setting changes every score.

### Curve fit

Every price uses a semi-log line, which is straight on the charts. It charges a fixed amount of score for each doubling of cost, and value is whatever a setting scores beyond that.

The line has two parameters, because each is fitted to only 12 to 16 efficient settings from four or five models. We compared it with curves that can bend. For each one, we removed one model at a time, refitted to the rest, and measured how far off the fit was on the missing model’s efficient settings. Each cell shows the typical miss on the settings used for the fit, then on unseen models.

| Typical miss, fitted → unseen | API | `$20` | `$100` | `$200` |
| --- | ---: | ---: | ---: | ---: |
| Semi-log line (used) | 0.089 → 0.114 | 0.170 → 0.233 | 0.131 → 0.146 | 0.132 → 0.144 |
| Two-parameter curve that levels off | 0.122 → 0.178 | 0.128 → 0.176 | 0.059 → 0.074 | 0.060 → 0.075 |
| Four-parameter S-curve | 0.056 → 0.125 | 0.070 → 0.161 | 0.024 → 0.064 | 0.024 → 0.064 |

- **At API prices**, the line predicts unseen models best. The S-curve is overfit, so its miss more than doubles on models it hasn’t seen.
- **At subscription prices**, scores level off sooner and the curves that bend predict better. We still use the line, because a flat curve stops charging for cost. At `$20`, the two-parameter curve charges 0.25 for going from `$3` to `$6`, but only 0.01 for going from `$1,000` to `$2,000`. It would rank Claude Fable 5.2 Max 23rd at an effective `$23,287`, although Claude Opus 5.6 Max scores higher for `$133`. The line ranks it last.

**The leader doesn’t depend on the line.** This table uses no fitted curve. It shows how much each doubling of cost can be charged with Claude Opus 5.6 Low still the best value.

| Price | The line charges | Opus 5.6 Low leads from | To | Best value above that |
| --- | ---: | ---: | ---: | --- |
| API | 0.129 | 0.087 | 0.149 | Muse Ember 1.1 High |
| `$20` | 0.245 | 0.087 | 0.355 | Claude Haiku 5.5 Low |
| `$100` | 0.181 | 0.087 | 0.321 | GPT-6.1 Terra Low |
| `$200` | 0.181 | 0.087 | 0.320 | GPT-6.1 Terra Low |

Below 0.087 the best value is Opus 5.6 High, and below 0.054 it is Opus 5.6 Max. The line charges more than that, which is why Max ranks only 21st at API prices despite having the highest score.

Subscription tiers used curves that bend until December 23, 2026.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 16$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | LOO-CV RMSE | Unseen-model RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($-0.108 + 0.186\ln C$)** | **2** | **Yes** | **0.9049** | **0.8981** | **0.0894** | **0.0752** | **-69.3** | **0.1000** | **0.1141** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9103 | 0.8965 | 0.0868 | 0.0702 | -66.6 | — | — |
| S-Curve ($0.654 + 0.787 / (1 + (486.7/C)^{1.826})$) | 4 | Yes | 0.9633 | 0.9541 | 0.0556 | 0.0381 | -76.5 | 0.0733 | 0.1250 |
| Shifted Log ($-0.112 + 0.187\ln(C + 0.720)$) | 3 | Yes | 0.9049 | 0.8903 | 0.0894 | 0.0752 | -65.6 | 0.1031 | 0.1169 |
| Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$) | 3 | Yes | 0.9049 | 0.8903 | 0.0894 | 0.0752 | -65.6 | 0.1000 | 0.1142 |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.4845 | 0.4476 | 0.2081 | 0.1966 | -42.2 | — | — |
| Saturating ($1.386 \cdot C / (C + 104.5)$) | 2 | Yes | 0.8222 | 0.8095 | 0.1222 | 0.0947 | -59.3 | 0.1452 | 0.1781 |
| Average of the semi-log, Box-Cox, shifted log and S-curve fits *(not used)* | — | Yes | 0.9635 | — | 0.0554 | 0.0370 | — | 0.0729 | 0.1315 |

The S-curve fits these 16 settings more closely than the line, including when one setting is left out. When a whole model is left out, the line does better (0.114 against 0.125). The S-curve would also rank GPT-6.2 Sol Medium first, although no fixed charge for cost makes it the best value.

</details>

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds both workbooks, three figures and `docs/index.html`. To update the results, replace the source workbook, set `RESULTS_DATE` in `analyze.py` and add any new models to `data/model_releases.csv`, then run it again. The tests check the scoring against the workbook’s own `Scores Scaled`, `Final` and `Pareto` sheets, which include models past the age limit.

Earlier versions ranked models by Arena score. The Arena and Briefcase files in `data/`, the `arena_*` files in `outputs/` and the code in `research/` are left over from then and are not part of the build.
