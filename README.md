# Tokenomics · Benchmark quality and API cost

This compares **49 settings across 11 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded through **December 23, 2026**. A setting is one model at one effort level, and only [models less than three months old](#inputs-and-method) on that date are included. **Claude Opus 5.6 Max** scores highest at **1.478**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Opus 5.6 Low** leads. It scores 1.291 for `$1,028.85`, which is 0.108 above the fitted line. **Claude Opus 5.6 Medium** is second, scoring 1.298 for `$1,172.34`. Opus 5.6 Max adds 0.187 to the Low score at 7.6 times the cost.

For less money, **GPT-6.2 Sol High** ranks fourth, scoring 1.103 for `$466.83`. Under `$100`, Meta’s **Muse Ember 1.1** is the best value. Its three settings rank 10th, 11th and 12th, scoring 0.642 to 0.720 for `$50.24` to `$76.03`. Muse Ember 1.1 Max scores higher than GPT-6.1 Terra Medium for about half the cost. If cost matters about 15% more to you than [the line assumes](#curve-fit), Muse Ember 1.1 High becomes the best value overall.

Claude Fable 5.2 Max costs the most at `$23,311.85` and scores 1.419. Opus 5.6 Max scores higher for about a third of that. The 16 settings on the API Pareto frontier are from OpenAI (8), Anthropic (5, all Opus 5.6) and Muse (3, all Muse Ember 1.1).

![API scores, costs, Pareto settings and value ranking](outputs/aa_score_vs_cost_ranking.png)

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
| 12 ★ | Muse Ember 1.1 High | $50.24 | 0.642 | 0.620 | +0.022 |
| 11 ★ | Muse Ember 1.1 xHigh | $64.46 | 0.689 | 0.666 | +0.023 |
| 10 ★ | Muse Ember 1.1 Max | $76.03 | 0.720 | 0.697 | +0.023 |
| 19 ★ | GPT-6.2 Sol Low | $150.11 | 0.746 | 0.824 | -0.078 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.757 | 0.902 | -0.145 |
| 28 ★ | GPT-6.3 Astra Low | $320.62 | 0.759 | 0.965 | -0.206 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 1.028 | 0.967 | +0.061 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.103 | 1.035 | +0.068 |
| 7 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.111 | 1.081 | +0.030 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.208 | 1.143 | +0.066 |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.291 | 1.182 | +0.108 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.298 | 1.206 | +0.092 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.343 | 1.260 | +0.083 |
| 9 ★ | Claude Opus 5.6 xHigh | $2,408.29 | 1.365 | 1.341 | +0.024 |
| 21 ★ | GPT-6.3 Astra Max | $6,440.87 | 1.435 | 1.524 | -0.089 |
| 20 ★ | Claude Opus 5.6 Max | $7,832.92 | 1.478 | 1.560 | -0.082 |

## All 49 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.291 | 1.182 | +0.108 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.298 | 1.206 | +0.092 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.343 | 1.260 | +0.083 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.103 | 1.035 | +0.068 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.208 | 1.143 | +0.066 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 1.028 | 0.967 | +0.061 |
| 7 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.111 | 1.081 | +0.030 |
| 8 | GPT-6.3 Astra High | $1,689.81 | 1.300 | 1.275 | +0.026 |
| 9 ★ | Claude Opus 5.6 xHigh | $2,408.29 | 1.365 | 1.341 | +0.024 |
| 10 ★ | Muse Ember 1.1 Max | $76.03 | 0.720 | 0.697 | +0.023 |
| 11 ★ | Muse Ember 1.1 xHigh | $64.46 | 0.689 | 0.666 | +0.023 |
| 12 ★ | Muse Ember 1.1 High | $50.24 | 0.642 | 0.620 | +0.022 |
| 13 | Claude Sonnet 5.6 High | $964.77 | 1.182 | 1.170 | +0.012 |
| 14 | GPT-6.2 Sol Max | $1,014.37 | 1.186 | 1.179 | +0.006 |
| 15 | Claude Sonnet 5.6 Medium | $510.10 | 1.047 | 1.051 | -0.004 |
| 16 | GPT-6.3 Astra xHigh | $2,495.83 | 1.334 | 1.347 | -0.014 |
| 17 | Claude Sonnet 5.6 xHigh | $1,868.15 | 1.269 | 1.293 | -0.024 |
| 18 | Claude Sonnet 5.6 Low | $390.71 | 0.955 | 1.002 | -0.047 |
| 19 ★ | GPT-6.2 Sol Low | $150.11 | 0.746 | 0.824 | -0.078 |
| 20 ★ | Claude Opus 5.6 Max | $7,832.92 | 1.478 | 1.560 | -0.082 |
| 21 ★ | GPT-6.3 Astra Max | $6,440.87 | 1.435 | 1.524 | -0.089 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.757 | 0.902 | -0.145 |
| 23 | GPT-6.1 Terra xHigh | $356.49 | 0.837 | 0.985 | -0.147 |
| 24 | GPT-6.1 Terra Max | $930.05 | 1.003 | 1.163 | -0.160 |
| 25 | Claude Sonnet 5.6 Max | $4,988.97 | 1.316 | 1.476 | -0.161 |
| 26 | GPT-6.1 Terra Medium | $148.52 | 0.658 | 0.822 | -0.164 |
| 27 | Claude Fable 5.2 Medium | $3,021.42 | 1.215 | 1.383 | -0.168 |
| 28 ★ | GPT-6.3 Astra Low | $320.62 | 0.759 | 0.965 | -0.206 |
| 29 | Gemini 4 Neon High | $3,592.51 | 1.204 | 1.415 | -0.211 |
| 30 | GPT-6.1 Terra Low | $62.58 | 0.442 | 0.661 | -0.218 |
| 31 | Claude Fable 5.2 Low | $2,470.15 | 1.110 | 1.345 | -0.236 |
| 32 | Claude Fable 5.2 High | $7,220.02 | 1.307 | 1.545 | -0.238 |
| 33 | Gemini 4 Neon Medium | $1,710.99 | 1.011 | 1.277 | -0.266 |
| 34 | Gemini 4 Neon xHigh | $7,699.75 | 1.283 | 1.557 | -0.274 |
| 35 | Gemini Helium High | $1,685.03 | 0.998 | 1.274 | -0.276 |
| 36 | Gemini Helium xHigh | $4,270.77 | 1.166 | 1.447 | -0.281 |
| 37 | Claude Fable 5.2 xHigh | $12,374.37 | 1.357 | 1.645 | -0.288 |
| 38 | Claude Fable 5.2 Max | $23,311.85 | 1.419 | 1.763 | -0.345 |
| 39 | Gemini Helium Medium | $660.51 | 0.735 | 1.100 | -0.364 |
| 40 | Gemini 4 Carbon Medium | $5,544.52 | 1.107 | 1.496 | -0.389 |
| 41 | Gemini 4 Neon Low | $767.50 | 0.713 | 1.128 | -0.414 |
| 42 | Gemini 4 Carbon High | $7,843.67 | 1.121 | 1.561 | -0.439 |
| 43 | Gemini Helium Low | $168.62 | 0.386 | 0.845 | -0.460 |
| 44 | Claude Haiku 5.5 Low | $111.50 | 0.274 | 0.768 | -0.494 |
| 45 | Gemini 4 Carbon Low | $5,782.72 | 1.003 | 1.504 | -0.501 |
| 46 | Claude Haiku 5.5 Medium | $273.45 | 0.379 | 0.935 | -0.557 |
| 47 | Claude Haiku 5.5 xHigh | $814.24 | 0.581 | 1.139 | -0.557 |
| 48 | Claude Haiku 5.5 Max | $1,437.25 | 0.664 | 1.244 | -0.580 |
| 49 | Claude Haiku 5.5 High | $500.97 | 0.467 | 1.048 | -0.581 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.023 | +0.023 | +0.023 |
| OpenAI | 15 | -0.064 | -0.078 | +0.068 |
| Anthropic | 20 | -0.202 | -0.164 | +0.108 |
| Google | 11 | -0.352 | -0.364 | -0.211 |

## Which effort is best for each model?

The rankings above compare every setting with every other. If you’ve already picked a model, this table compares only that model’s efforts. It fits a separate line to each model and shows how far each setting scores above or below it. The best effort is in bold.

| Model | Best effort | Low | Medium | High | xHigh | Max | Doubling cost adds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | High | -0.001 | -0.006 | **+0.013** | -0.005 | -0.000 | 0.063 |
| GPT-6.2 Sol | Medium | -0.051 | **+0.055** | +0.047 | -0.002 | -0.048 | 0.158 |
| GPT-6.3 Astra | Medium | -0.120 | **+0.125** | +0.066 | +0.015 | -0.087 | 0.149 |
| Muse Ember 1.1 | xHigh | — | — | -0.000 | **+0.000** | -0.000 | 0.131 |
| Claude Sonnet 5.6 | High | -0.052 | +0.003 | **+0.049** | +0.045 | -0.045 | 0.096 |
| GPT-6.1 Terra | High | -0.024 | +0.013 | **+0.022** | +0.011 | -0.022 | 0.144 |
| Claude Fable 5.2 | Medium | -0.044 | **+0.036** | +0.020 | +0.003 | -0.015 | 0.086 |
| Gemini 4 Neon | High | -0.050 | +0.048 | **+0.057** | -0.055 | — | 0.173 |
| Gemini Helium | High | -0.011 | +0.003 | **+0.035** | -0.026 | — | 0.170 |
| Gemini 4 Carbon | Medium | -0.059 | **+0.052** | +0.007 | — | — | 0.117 |
| Claude Haiku 5.5 | Low | **+0.018** | -0.018 | -0.024 | +0.015 | +0.009 | 0.108 |

- **Claude Opus 5.6** is best at High, but its efforts are almost equally good value. All five are within 0.013 of the line, so choose by budget. Low leads the overall ranking because doubling the cost of Opus adds only 0.063, compared with 0.129 on the line for all models.
- **GPT-6.3 Astra** has the clearest winner. Medium scores 1.208 and Low scores 0.759, for 2.6 times the cost.
- **Six models are close calls**, with first and second within 0.01 of each other: Muse Ember 1.1 (xHigh, then High), Claude Haiku 5.5 (Low, then xHigh), Claude Sonnet 5.6 (High, then xHigh), GPT-6.2 Sol (Medium, then High), Gemini 4 Neon (High, then Medium) and GPT-6.1 Terra (High, then Medium).

Compare values within a row, not between models. They are the same at every [subscription price](SUBSCRIPTIONS.md), because a plan’s subsidy applies to all of a model’s efforts equally.

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Age limit.** A model must be less than three months old on the date of the newest results, going by [Artificial Analysis release dates](data/model_releases.csv). GPT-6 Luna, released on September 22, is the only model in the workbook that this leaves out.
2. **Score.** Each raw score is divided by that benchmark’s average across the 49 settings. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
3. **Cost.** A setting’s cost is the sum of its nine run costs.
4. **Ranking.** We find the efficient settings at full precision and fit a [semi-log line](frontier.py) to their costs and scores. We evaluate that line at every setting’s own cost and rank the resulting differences from highest to lowest.
5. **Best effort.** We fit another semi-log line to each model’s settings alone and rank its efforts the same way. These lines use every setting, not only the efficient ones, because each model has only three to five. When a model’s scores level off as cost rises, its line favors the middle efforts.

| Benchmark | Weight | Average score | Average cost |
| --- | ---: | ---: | ---: |
| FrontierCode-AA 2.0 | 19.9% | 38.4 | $529.44 |
| AA-Briefcase v1.1 | 18.4% | 1,521.4 | $489.37 |
| Terminal-Bench-Science 0.1 | 18.2% | 50.5 | $483.84 |
| FrontierPhysics | 14.1% | 16.5 | $373.84 |
| HLE-Diamond | 10.8% | 53.7 | $286.90 |
| Terminal-Bench 4.1 | 9.5% | 51.2 | $251.81 |
| AA-Omniscience v1.1 | 4.2% | 41.9 | $112.33 |
| AutomationBench-AA v1.5 | 3.3% | 68.5 | $87.70 |
| GDP.pdf v1.1 | 1.6% | 40.4 | $42.69 |

AA-Briefcase is an Elo rating. AA-Omniscience can be negative, but isn’t for any of these settings. Scores are relative to the average setting, so adding or removing a setting changes every score.

### Curve fit

Every price uses a semi-log line, which is straight on the charts. It charges a fixed amount of score for each doubling of cost, and value is whatever a setting scores beyond that.

The line has two parameters, because each is fitted to only 11 to 16 efficient settings from four or five models. We compared it with curves that can bend. For each one, we removed one model at a time, refitted to the rest, and measured how far off the fit was on the missing model’s efficient settings. Each cell shows the typical miss on the settings used for the fit, then on unseen models.

| Typical miss, fitted → unseen | API | `$20` | `$100` | `$200` |
| --- | ---: | ---: | ---: | ---: |
| Semi-log line (used) | 0.089 → 0.114 | 0.173 → 0.252 | 0.131 → 0.148 | 0.132 → 0.147 |
| Two-parameter curve that levels off | 0.121 → 0.176 | 0.128 → 0.186 | 0.059 → 0.076 | 0.060 → 0.077 |
| Four-parameter S-curve | 0.056 → 0.126 | 0.063 → 0.143 | 0.025 → 0.066 | 0.025 → 0.065 |

- **At API prices**, the line predicts unseen models best. The S-curve is overfit, so its miss more than doubles on models it hasn’t seen.
- **At subscription prices**, scores level off sooner and the curves that bend predict better. We still use the line, because a flat curve stops charging for cost. At `$20`, the two-parameter curve charges 0.25 for going from `$3` to `$6`, but only 0.01 for going from `$1,000` to `$2,000`. It would rank Claude Fable 5.2 Max 23rd at an effective `$23,312`, although Claude Opus 5.6 Max scores higher for `$133`. The line ranks it last.

**The leader doesn’t depend on the line.** This table uses no fitted curve. It shows how much each doubling of cost can be charged with Claude Opus 5.6 Low still the best value.

| Price | The line charges | Opus 5.6 Low leads from | To | Best value above that |
| --- | ---: | ---: | ---: | --- |
| API | 0.129 | 0.087 | 0.149 | Muse Ember 1.1 High |
| `$20` | 0.243 | 0.087 | 0.354 | Claude Haiku 5.5 Low |
| `$100` | 0.180 | 0.087 | 0.321 | GPT-6.1 Terra Low |
| `$200` | 0.180 | 0.087 | 0.320 | GPT-6.1 Terra Low |

Below 0.087 the best value is Opus 5.6 High, and below 0.058 it is Opus 5.6 Max. The line charges more than that, which is why Max ranks only 20th at API prices despite having the highest score.

Subscription tiers used curves that bend until December 23, 2026.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 16$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | LOO-CV RMSE | Unseen-model RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($-0.110 + 0.186\ln C$)** | **2** | **Yes** | **0.9047** | **0.8979** | **0.0891** | **0.0751** | **-69.4** | **0.0997** | **0.1141** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9106 | 0.8968 | 0.0864 | 0.0697 | -66.7 | — | — |
| S-Curve ($0.656 + 0.786 / (1 + (493.5/C)^{1.815})$) | 4 | Yes | 0.9624 | 0.9530 | 0.0560 | 0.0384 | -76.3 | 0.0739 | 0.1256 |
| Shifted Log ($-0.110 + 0.186\ln(C + 0.005)$) | 3 | Yes | 0.9047 | 0.8901 | 0.0891 | 0.0751 | -65.7 | 0.1024 | 0.1165 |
| Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$) | 3 | Yes | 0.9047 | 0.8901 | 0.0891 | 0.0751 | -65.7 | 0.0997 | 0.1141 |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.4885 | 0.4520 | 0.2066 | 0.1958 | -42.5 | — | — |
| Saturating ($1.388 \cdot C / (C + 106.5)$) | 2 | Yes | 0.8244 | 0.8119 | 0.1210 | 0.0932 | -59.6 | 0.1436 | 0.1763 |
| Average of the semi-log, Box-Cox, shifted log and S-curve fits *(not used)* | — | Yes | 0.9627 | — | 0.0558 | 0.0375 | — | 0.0737 | 0.1320 |

The S-curve fits these 16 settings more closely than the line, including when one setting is left out. When a whole model is left out, the line does better (0.114 against 0.126). The S-curve would also rank GPT-6.2 Sol Medium first, although no fixed charge for cost makes it the best value.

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
