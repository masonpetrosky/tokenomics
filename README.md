# Tokenomics · Benchmark quality and API cost

This compares **37 settings across 9 models** on nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks, using results recorded through **December 23, 2026**. A setting is one model at one effort level. It is [left out](#inputs-and-method) if the model was three months old by that date, or if a cheaper setting beats it on every benchmark. **Claude Opus 5.6 Max** scores highest at **1.378**, where 1.0 is the average setting. Every score and cost is measured.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Opus 5.6 Low** leads. It scores 1.205 for `$1,028.85`, which is 0.089 above the fitted line. **Claude Opus 5.6 Medium** is second, scoring 1.213 for `$1,172.34`. Opus 5.6 Max adds 0.173 to the Low score at 7.6 times the cost.

For less money, **GPT-6.2 Sol High** ranks fourth, scoring 1.032 for `$466.83`. Under `$100`, Meta’s **Muse Ember 1.1** is the best value. Its three settings rank 10th, 11th and 12th, scoring 0.614 to 0.688 for `$50.24` to `$76.03`. Muse Ember 1.1 Max scores higher than GPT-6.1 Terra Medium for about half the cost. If cost matters about 17% more to you than [the line assumes](#curve-fit), Muse Ember 1.1 High becomes the best value overall.

Claude Fable 5.2 Max costs the most at `$23,311.85` and scores 1.324. Opus 5.6 Max scores higher for about a third of that. The 15 settings on the API Pareto frontier are from OpenAI (7), Anthropic (5, all Opus 5.6) and Muse (3, all Muse Ember 1.1).

![API scores, costs, Pareto settings and value ranking](outputs/aa_score_vs_cost_ranking.png)

## Reading the rankings

- **Score** combines the nine benchmarks. A score of 1.2 is 20% above the average setting. The weights are our own, so scores differ from the [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/methodology/intelligence-benchmarking), which uses the same benchmarks.
- **Cost** is the total in USD to run all nine benchmarks once with that setting.
- **Pareto efficiency** means no alternative costs less for equal or better quality, or scores higher at the same price.
- **Value** is the setting’s score minus the fitted score at its cost. The fitted line follows the efficient settings and smooths over individual price differences. An efficient setting can sit below it.
- Provider selections in the [explorer](https://masonpetrosky.github.io/tokenomics/) refit the frontier for the selected group. Search, sorting and the Pareto filter preserve the ranks within that group. Settings left out of the full ranking stay out of these views too.

## API Pareto frontier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 12 ★ | Muse Ember 1.1 High | $50.24 | 0.614 | 0.612 | +0.002 |
| 11 ★ | Muse Ember 1.1 xHigh | $64.46 | 0.657 | 0.653 | +0.004 |
| 10 ★ | Muse Ember 1.1 Max | $76.03 | 0.688 | 0.681 | +0.007 |
| 21 ★ | GPT-6.2 Sol Low | $150.11 | 0.703 | 0.795 | -0.091 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.715 | 0.865 | -0.151 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 0.963 | 0.923 | +0.040 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.032 | 0.984 | +0.048 |
| 8 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.040 | 1.026 | +0.014 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.127 | 1.081 | +0.046 |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.205 | 1.117 | +0.089 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.213 | 1.138 | +0.075 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.253 | 1.186 | +0.067 |
| 7 ★ | Claude Opus 5.6 xHigh | $2,408.29 | 1.274 | 1.259 | +0.015 |
| 20 ★ | GPT-6.3 Astra Max | $6,440.87 | 1.338 | 1.423 | -0.086 |
| 19 ★ | Claude Opus 5.6 Max | $7,832.92 | 1.378 | 1.456 | -0.078 |

## All 37 settings

| Rank | Setting | Cost | Score | Fitted score | Value |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $1,028.85 | 1.205 | 1.117 | +0.089 |
| 2 ★ | Claude Opus 5.6 Medium | $1,172.34 | 1.213 | 1.138 | +0.075 |
| 3 ★ | Claude Opus 5.6 High | $1,560.01 | 1.253 | 1.186 | +0.067 |
| 4 ★ | GPT-6.2 Sol High | $466.83 | 1.032 | 0.984 | +0.048 |
| 5 ★ | GPT-6.3 Astra Medium | $832.76 | 1.127 | 1.081 | +0.046 |
| 6 ★ | GPT-6.2 Sol Medium | $324.08 | 0.963 | 0.923 | +0.040 |
| 7 ★ | Claude Opus 5.6 xHigh | $2,408.29 | 1.274 | 1.259 | +0.015 |
| 8 ★ | GPT-6.2 Sol xHigh | $598.10 | 1.040 | 1.026 | +0.014 |
| 9 | GPT-6.3 Astra High | $1,689.81 | 1.214 | 1.200 | +0.014 |
| 10 ★ | Muse Ember 1.1 Max | $76.03 | 0.688 | 0.681 | +0.007 |
| 11 ★ | Muse Ember 1.1 xHigh | $64.46 | 0.657 | 0.653 | +0.004 |
| 12 ★ | Muse Ember 1.1 High | $50.24 | 0.614 | 0.612 | +0.002 |
| 13 | Claude Sonnet 5.6 High | $964.77 | 1.107 | 1.106 | +0.001 |
| 14 | GPT-6.2 Sol Max | $1,014.37 | 1.109 | 1.114 | -0.006 |
| 15 | Claude Sonnet 5.6 Medium | $510.10 | 0.984 | 0.999 | -0.016 |
| 16 | GPT-6.3 Astra xHigh | $2,495.83 | 1.244 | 1.265 | -0.020 |
| 17 | Claude Sonnet 5.6 xHigh | $1,868.15 | 1.187 | 1.216 | -0.030 |
| 18 | Claude Sonnet 5.6 Low | $390.71 | 0.898 | 0.955 | -0.056 |
| 19 ★ | Claude Opus 5.6 Max | $7,832.92 | 1.378 | 1.456 | -0.078 |
| 20 ★ | GPT-6.3 Astra Max | $6,440.87 | 1.338 | 1.423 | -0.086 |
| 21 ★ | GPT-6.2 Sol Low | $150.11 | 0.703 | 0.795 | -0.091 |
| 22 ★ | GPT-6.1 Terra High | $228.91 | 0.715 | 0.865 | -0.151 |
| 23 | Claude Sonnet 5.6 Max | $4,988.97 | 1.230 | 1.381 | -0.151 |
| 24 | Claude Fable 5.2 Medium | $3,021.42 | 1.136 | 1.297 | -0.160 |
| 25 | GPT-6.1 Terra Medium | $148.52 | 0.623 | 0.793 | -0.169 |
| 26 | Gemini 4 Neon High | $3,592.51 | 1.126 | 1.326 | -0.200 |
| 27 | GPT-6.3 Astra Low | $320.62 | 0.713 | 0.922 | -0.209 |
| 28 | Claude Fable 5.2 High | $7,220.02 | 1.221 | 1.442 | -0.222 |
| 29 | GPT-6.1 Terra Low | $62.58 | 0.425 | 0.648 | -0.223 |
| 30 | Gemini 4 Neon Medium | $1,710.99 | 0.948 | 1.202 | -0.254 |
| 31 | Gemini 4 Neon xHigh | $7,699.75 | 1.199 | 1.453 | -0.255 |
| 32 | Gemini Helium xHigh | $4,270.77 | 1.094 | 1.355 | -0.260 |
| 33 | Claude Fable 5.2 xHigh | $12,374.37 | 1.268 | 1.533 | -0.265 |
| 34 | Claude Fable 5.2 Max | $23,311.85 | 1.324 | 1.639 | -0.314 |
| 35 | Gemini Helium Medium | $660.51 | 0.700 | 1.042 | -0.343 |
| 36 | Gemini 4 Neon Low | $767.50 | 0.675 | 1.068 | -0.393 |
| 37 | Gemini Helium Low | $168.62 | 0.377 | 0.814 | -0.437 |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.004 | +0.004 | +0.007 |
| OpenAI | 13 | -0.061 | -0.020 | +0.048 |
| Anthropic | 14 | -0.075 | -0.043 | +0.089 |
| Google | 7 | -0.306 | -0.260 | -0.200 |

## Which effort is best for each model?

The rankings above compare every setting with every other. If you’ve already picked a model, this table compares only that model’s efforts. It fits a separate line to each model and shows how far each setting scores above or below it. The best effort is in bold. A dash marks an effort that wasn’t tested or that [a cheaper setting beats on every benchmark](#inputs-and-method). Gemini Helium High is missing, for example, because Claude Opus 5.6 High beats it on all nine for less.

| Model | Best effort | Low | Medium | High | xHigh | Max | Doubling cost adds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.6 | High | -0.002 | -0.005 | **+0.011** | -0.005 | +0.000 | 0.058 |
| GPT-6.2 Sol | Medium | -0.047 | **+0.051** | +0.043 | -0.002 | -0.044 | 0.146 |
| GPT-6.3 Astra | Medium | -0.110 | **+0.115** | +0.061 | +0.014 | -0.080 | 0.137 |
| Muse Ember 1.1 | Max | — | — | +0.000 | -0.001 | **+0.001** | 0.124 |
| Claude Sonnet 5.6 | High | -0.048 | +0.003 | **+0.045** | +0.041 | -0.041 | 0.088 |
| GPT-6.1 Terra | Medium | -0.001 | **+0.003** | -0.002 | — | — | 0.156 |
| Claude Fable 5.2 | High | — | -0.002 | **+0.003** | +0.000 | -0.001 | 0.064 |
| Gemini 4 Neon | High | -0.046 | +0.044 | **+0.052** | -0.050 | — | 0.159 |
| Gemini Helium | Medium | -0.008 | **+0.013** | — | -0.006 | — | 0.153 |

- **Claude Opus 5.6** is best at High, but its efforts are almost equally good value. All five are within 0.012 of the line, so choose by budget. Low leads the overall ranking because doubling the cost of Opus adds only 0.058, compared with 0.116 on the line for all models.
- **GPT-6.3 Astra** has the clearest winner. Medium scores 1.127 and Low scores 0.713, for 2.6 times the cost.
- **Six models are close calls**, with first and second within 0.01 of each other: Muse Ember 1.1 (Max, then High), Claude Fable 5.2 (High, then xHigh), Claude Sonnet 5.6 (High, then xHigh), GPT-6.1 Terra (Medium, then Low), Gemini 4 Neon (High, then Medium) and GPT-6.2 Sol (Medium, then High).

Compare values within a row, not between models. They are the same at every [subscription price](SUBSCRIPTIONS.md), because a plan’s subsidy applies to all of a model’s efforts equally.

## Inputs and method

The [source workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx) holds the raw score and total run cost of every setting on every benchmark. The build recalculates everything below from its `Score` and `Total Cost` sheets.

1. **Age limit.** A model must be less than three months old on the date of the newest results, going by [Artificial Analysis release dates](data/model_releases.csv). All nine models in the workbook pass.
2. **Dominated settings.** A setting is left out if a cheaper one scores at least as well on all nine benchmarks, because there is no reason to choose it. Leaving it out also keeps it from moving the averages and weights below. The check compares only raw scores and total API costs, so those weights have no say in it. On December 23, 2026, it dropped 12 of 49 settings: every Claude Haiku 5.5 and Gemini 4 Carbon setting, GPT-6.1 Terra xHigh and Max, Claude Fable 5.2 Low and Gemini Helium High. For example, Muse Ember 1.1 High beats Claude Haiku 5.5 Low on all nine for less than half the cost. The workbook no longer lists those 12, and none of the 37 it does list is dominated.
3. **Score.** Each raw score is divided by that benchmark’s average across the 37 settings that are left. The nine results are then averaged using the weights below. A benchmark’s weight is its share of the average cost to run all nine, so expensive benchmarks count for more.
4. **Cost.** A setting’s cost is the sum of its nine run costs.
5. **Ranking.** We find the efficient settings at full precision and fit a [semi-log line](frontier.py) to their costs and scores. We evaluate that line at every setting’s own cost and rank the resulting differences from highest to lowest.
6. **Best effort.** We fit another semi-log line to each model’s settings alone and rank its efforts the same way. These lines use every setting that is left, not only the efficient ones, because each model has only three to five. When a model’s scores level off as cost rises, its line favors the middle efforts.

| Benchmark | Weight | Average score | Average cost |
| --- | ---: | ---: | ---: |
| AA-Briefcase v1.1 | 20.0% | 1,535.8 | $554.93 |
| FrontierCode-AA 2.0 | 19.4% | 40.7 | $536.27 |
| Terminal-Bench-Science 0.1 | 17.3% | 54.6 | $479.06 |
| FrontierPhysics | 14.7% | 18.7 | $408.07 |
| HLE-Diamond | 10.1% | 57.1 | $279.04 |
| Terminal-Bench 4.1 | 9.2% | 53.8 | $255.10 |
| AA-Omniscience v1.1 | 4.3% | 46.3 | $119.37 |
| AutomationBench-AA v1.5 | 3.3% | 72.5 | $92.42 |
| GDP.pdf v1.1 | 1.6% | 42.1 | $45.68 |

AA-Briefcase is an Elo rating. AA-Omniscience can be negative, but isn’t for any of these settings. Scores are relative to the average setting, so adding or removing a setting changes every score.

### Curve fit

Every price uses a semi-log line, which is straight on the charts. It charges a fixed amount of score for each doubling of cost, and value is whatever a setting scores beyond that.

The line has two parameters, because each is fitted to only 9 to 15 efficient settings from three to five models. We compared it with curves that can bend. For each one, we removed one model at a time, refitted to the rest, and measured how far off the fit was on the missing model’s efficient settings. Each cell shows the typical miss on the settings used for the fit, then on unseen models.

| Typical miss, fitted → unseen | API | `$20` | `$100` | `$200` |
| --- | ---: | ---: | ---: | ---: |
| Semi-log line (used) | 0.068 → 0.087 | 0.130 → 0.168 | 0.120 → 0.150 | 0.121 → 0.140 |
| Two-parameter curve that levels off | 0.094 → 0.151 | 0.084 → 0.131 | 0.053 → 0.071 | 0.053 → 0.071 |
| Four-parameter S-curve | 0.037 → 0.113 | 0.042 → 0.183 | 0.022 → 0.077 | 0.022 → 0.069 |

- **At API prices**, the line predicts unseen models best. The S-curve is overfit, so its miss about triples on models it hasn’t seen.
- **At subscription prices**, scores level off sooner and the two-parameter curve predicts better. We still use the line, because a flat curve stops charging for cost. At `$20`, the two-parameter curve charges 0.26 for going from `$6` to `$12`, but only 0.01 for going from `$1,000` to `$2,000`. It would rank Claude Fable 5.2 Max 17th at an effective `$23,312`, although Claude Opus 5.6 Max scores higher for `$133`. The line ranks it last.

**The leader doesn’t depend on the line.** This table uses no fitted curve. It shows how much each doubling of cost can be charged with Claude Opus 5.6 Low still the best value.

| Price | The line charges | Opus 5.6 Low leads from | To | Best value above that |
| --- | ---: | ---: | ---: | --- |
| API | 0.116 | 0.080 | 0.136 | Muse Ember 1.1 High |
| `$20` | 0.177 | 0.080 | 0.339 | Claude Sonnet 5.6 Low |
| `$100` | 0.166 | 0.080 | 0.295 | GPT-6.1 Terra Low |
| `$200` | 0.166 | 0.080 | 0.294 | GPT-6.1 Terra Low |

Below 0.080 the best value is Opus 5.6 High, and below 0.054 it is Opus 5.6 Max. The line charges more than that, which is why Max ranks only 19th at API prices despite having the highest score.

Subscription tiers used curves that bend until December 23, 2026.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Pareto Frontier, $n = 15$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE | MAE | $\text{AIC}_c$ | LOO-CV RMSE | Unseen-model RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($-0.043 + 0.167\ln C$)** | **2** | **Yes** | **0.9335** | **0.9284** | **0.0677** | **0.0541** | **-72.6** | **0.0779** | **0.0873** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9466 | 0.9377 | 0.0607 | 0.0460 | -72.1 | — | — |
| S-Curve ($0.605 + 0.750 / (1 + (447.1/C)^{1.531})$) | 4 | Yes | 0.9806 | 0.9753 | 0.0366 | 0.0280 | -82.6 | 0.0517 | 0.1133 |
| Shifted Log ($-0.043 + 0.167\ln(C + 0.005)$) | 3 | Yes | 0.9335 | 0.9224 | 0.0677 | 0.0541 | -68.8 | 0.0779 | 0.0873 |
| Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$) | 3 | Yes | 0.9335 | 0.9224 | 0.0677 | 0.0541 | -68.8 | 0.0779 | 0.0873 |
| Linear ($a + b \cdot C$) *(diag. only)* | 2 | Yes | 0.4856 | 0.4461 | 0.1883 | 0.1760 | -41.9 | — | — |
| Saturating ($1.291 \cdot C / (C + 90.02)$) | 2 | Yes | 0.8726 | 0.8628 | 0.0937 | 0.0773 | -62.8 | 0.1138 | 0.1515 |
| Average of the semi-log, Box-Cox, shifted log and S-curve fits *(not used)* | — | Yes | 0.9806 | — | 0.0365 | 0.0279 | — | 0.0515 | 0.1179 |

The S-curve fits these 15 settings more closely than the line, including when one setting is left out. When a whole model is left out, the line does better (0.087 against 0.113). The S-curve would also rank GPT-6.2 Sol Medium first, although no fixed charge for cost makes it the best value.

</details>

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds both workbooks, three figures and `docs/index.html`. To update the results, replace the source workbook, set `RESULTS_DATE` in `analyze.py` and add any new models to `data/model_releases.csv`, then run it again. The tests check the scoring against the workbook’s own `Scores Scaled`, `Final` and `Pareto` sheets.

Earlier versions ranked models by Arena score. The Arena and Briefcase files in `data/`, the `arena_*` files in `outputs/` and the code in `research/` are left over from then and are not part of the build.
