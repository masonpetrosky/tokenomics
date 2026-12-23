# Subscription value by effort and monthly tier

This applies subscription prices to the same **54 settings** and scores as the [API analysis](README.md). Scores combine nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks recorded through **December 22, 2026**, and 1.0 is the average setting.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Opus 5.6 Low** leads all three tiers, at +0.198 for `$20`, +0.116 for `$100` and +0.119 for `$200`. **Claude Opus 5.6 Medium** is second at every tier. Third place goes to **Claude Sonnet 5.6 Low** at `$20` and **GPT-6.3 Astra Medium** at the other two. All of these rely on plan allowances measured on other models, as explained below.

## Top three settings per tier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Tier | Rank | Setting | Effective cost | Score | Value |
| --- | ---: | --- | ---: | ---: | ---: |
| $20/mo | 1 ★ | Claude Opus 5.6 Low | $17.47 | 1.386 | +0.198 |
| $20/mo | 2 ★ | Claude Opus 5.6 Medium | $19.90 | 1.394 | +0.151 |
| $20/mo | 3 ★ | Claude Sonnet 5.6 Low | $9.32 | 1.023 | +0.122 |
| $100/mo | 1 ★ | Claude Opus 5.6 Low | $17.96 | 1.386 | +0.116 |
| $100/mo | 2 ★ | Claude Opus 5.6 Medium | $20.46 | 1.394 | +0.083 |
| $100/mo | 3 ★ | GPT-6.3 Astra Medium | $15.77 | 1.298 | +0.072 |
| $200/mo | 1 ★ | Claude Opus 5.6 Low | $17.56 | 1.386 | +0.119 |
| $200/mo | 2 ★ | Claude Opus 5.6 Medium | $20.01 | 1.394 | +0.085 |
| $200/mo | 3 ★ | GPT-6.3 Astra Medium | $15.68 | 1.298 | +0.069 |

![Top ten settings by monthly plan](outputs/subscription_tier_comparison.png)

These ranks compare all models at each tier. If you’ve already picked a model, its [best effort](README.md#which-effort-is-best-for-each-model) is the same at every tier.

## How to interpret prices

Effective cost is the API cost of running all nine benchmarks divided by the plan’s subsidy multiple. This assumes full use of the allowance at the SemiAnalysis workload mix. Using less of the plan raises the effective cost. The calculation applies each subsidy once.

Each tier uses the API scores unchanged and fits its own curve to the efficient settings at the new prices. The curve starts at zero and levels off at a ceiling, because scores stop rising much at high prices. It has only two parameters, like the line used for API pricing, so it can’t bend to follow individual settings. The README [compares it with the alternatives](README.md#curve-fit). There are 13 efficient settings at `$20`, 14 at `$100` and 14 at `$200`. Changing a subsidy in the [explorer](https://masonpetrosky.github.io/tokenomics/) recalculates prices, Pareto membership and value ranks.

### SemiAnalysis subsidy multiples

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.6` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra, measured on Opus 5.5 |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.6` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra, measured on Sonnet 5.5 |
| **Anthropic** | `Claude Haiku 5.5` | **46.7×** (`$934`) | **38.4×** (`$3.8K`) | **38.4×** | Pro / Max, with Max also used for Ultra |
| **Google AI** | `Gemini 4 Neon` & `Gemini Helium` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | **22.5×** (`$450`) | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Plus Work/Codex / Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.2 Sol`, `GPT-6.1 Terra` & `GPT-6 Luna` | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200, measured on Sol |
| **Muse Code** | `Muse Ember 1.1` | **8.1×** (`$121`) | **10.1×** (`$504`) | **10.1×** | High (`$15`) / Power (`$50`) / Maximum (`$200`, scaled from Power) |

- **Opus 5.6 and Sonnet 5.6** use the multiples measured on the 5.5 versions, which assumes the new models draw down the allowance at the same rate.
- **Fable 5.2** uses API pricing at the `$20` tier because Claude Pro doesn’t include it.
- **Gemini Helium** uses the Gemini 4 Neon multiples. SemiAnalysis’s December 18 estimates for Helium, [reported by FourWeekMBA](https://fourweekmba.com/ai-semianalysis-200-buys-72b-gemini-helium-tokens-5-5x-astra/), give almost the same values.
- **GPT-6.3 Astra** assumes three times the GPT-6.2 Astra allowance. For Astra on Plus in Work/Codex, the `$20` estimate scales Pro 100 by the GPT-6.2 Sol ratio (9.3 / 21.8) and applies the same increase.
- **Muse Ember 1.1** uses the Muse Wonder multiples, which date from before Ember 1.1 was released. The `$20` tier uses the Muse Code High plan at `$15` per month, and the `$100` tier uses the Power plan at `$50`. The `$200` tier uses the Maximum plan. [Meta’s limits](https://dev.meta.ai/products/muse-code) give it four times Power’s usage at four times the price, so it gets the same multiple.

## Results at $100 per month

![Subscription scores, effective prices and value ranking](outputs/subscription_score_vs_cost_ranking.png)

| Provider | Settings | Mean API value | Mean plan value | Median plan value | Best plan value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Muse | 3 | +0.072 | -0.116 | -0.116 | -0.069 |
| OpenAI | 20 | -0.108 | -0.166 | -0.122 | +0.072 |
| Anthropic | 20 | -0.224 | -0.238 | -0.207 | +0.116 |
| Google | 11 | -0.394 | -0.490 | -0.501 | -0.308 |

## Full ranking at $100 per month

Δ is the number of places gained relative to API pricing. Value is the score minus the fitted score at the effective cost. ★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Δ | API cost | Subsidy | Setting | Effective cost | Score | Fitted score | Value |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | +0 | $1,028.85 | 57.3× | Claude Opus 5.6 Low | $17.96 | 1.386 | 1.270 | +0.116 |
| 2 ★ | +0 | $1,172.34 | 57.3× | Claude Opus 5.6 Medium | $20.46 | 1.394 | 1.311 | +0.083 |
| 3 ★ | +3 | $832.76 | 52.8× | GPT-6.3 Astra Medium | $15.77 | 1.298 | 1.226 | +0.072 |
| 4 ★ | +7 | $4.70 | 21.8× | GPT-6 Luna Low | $0.22 | 0.121 | 0.057 | +0.064 |
| 5 ★ | +0 | $1,560.01 | 57.3× | Claude Opus 5.6 High | $27.23 | 1.442 | 1.392 | +0.050 |
| 6 ★ | +12 | $390.71 | 42.1× | Claude Sonnet 5.6 Low | $9.28 | 1.023 | 1.022 | +0.001 |
| 7 ★ | +9 | $510.10 | 42.1× | Claude Sonnet 5.6 Medium | $12.12 | 1.122 | 1.129 | -0.007 |
| 8 ★ | +6 | $2,408.55 | 57.3× | Claude Opus 5.6 xHigh | $42.03 | 1.464 | 1.491 | -0.026 |
| 9 ★ | +20 | $320.62 | 52.8× | GPT-6.3 Astra Low | $6.07 | 0.814 | 0.843 | -0.029 |
| 10 | +2 | $1,688.99 | 52.8× | GPT-6.3 Astra High | $31.99 | 1.397 | 1.432 | -0.035 |
| 11 ★ | +11 | $7,842.85 | 57.3× | Claude Opus 5.6 Max | $136.87 | 1.579 | 1.638 | -0.059 |
| 12 ★ | -4 | $48.86 | 10.1× | Muse Ember 1.1 High | $4.84 | 0.677 | 0.746 | -0.069 |
| 13 ★ | +14 | $62.58 | 21.8× | GPT-6.1 Terra Low | $2.87 | 0.469 | 0.538 | -0.069 |
| 14 ★ | +18 | $35.11 | 21.8× | GPT-6 Luna Medium | $1.61 | 0.280 | 0.350 | -0.070 |
| 15 | -2 | $964.77 | 42.1× | Claude Sonnet 5.6 High | $22.92 | 1.267 | 1.345 | -0.078 |
| 16 | +1 | $2,491.69 | 52.8× | GPT-6.3 Astra xHigh | $47.19 | 1.433 | 1.512 | -0.080 |
| 17 ★ | +4 | $6,134.96 | 52.8× | GPT-6.3 Astra Max | $116.19 | 1.542 | 1.625 | -0.084 |
| 18 | +2 | $150.11 | 21.8× | GPT-6.2 Sol Low | $6.89 | 0.798 | 0.896 | -0.099 |
| 19 | -15 | $324.08 | 21.8× | GPT-6.2 Sol Medium | $14.87 | 1.102 | 1.205 | -0.103 |
| 20 | -13 | $61.38 | 10.1× | Muse Ember 1.1 xHigh | $6.08 | 0.727 | 0.843 | -0.116 |
| 21 | -2 | $1,862.22 | 42.1× | Claude Sonnet 5.6 xHigh | $44.23 | 1.362 | 1.500 | -0.138 |
| 22 | -19 | $466.83 | 21.8× | GPT-6.2 Sol High | $21.41 | 1.183 | 1.325 | -0.142 |
| 23 | -14 | $73.64 | 10.1× | Muse Ember 1.1 Max | $7.29 | 0.758 | 0.921 | -0.163 |
| 24 | +20 | $23,286.55 | 12.3× | Claude Fable 5.2 Max | $1,893.22 | 1.518 | 1.708 | -0.190 |
| 25 | +0 | $148.52 | 21.8× | GPT-6.1 Terra Medium | $6.81 | 0.701 | 0.892 | -0.191 |
| 26 | -16 | $598.10 | 21.8× | GPT-6.2 Sol xHigh | $27.44 | 1.191 | 1.394 | -0.203 |
| 27 | +10 | $68.09 | 21.8× | GPT-6 Luna High | $3.12 | 0.346 | 0.569 | -0.223 |
| 28 | +2 | $4,953.67 | 42.1× | Claude Sonnet 5.6 Max | $117.66 | 1.402 | 1.626 | -0.225 |
| 29 | -14 | $1,014.37 | 21.8× | GPT-6.2 Sol Max | $46.53 | 1.272 | 1.510 | -0.238 |
| 30 | +10 | $12,391.71 | 12.3× | Claude Fable 5.2 xHigh | $1,007.46 | 1.457 | 1.703 | -0.245 |
| 31 | +17 | $111.50 | 38.4× | Claude Haiku 5.5 Low | $2.90 | 0.287 | 0.542 | -0.255 |
| 32 | -9 | $228.91 | 21.8× | GPT-6.1 Terra High | $10.50 | 0.808 | 1.072 | -0.264 |
| 33 | +1 | $7,220.02 | 12.3× | Claude Fable 5.2 High | $586.99 | 1.404 | 1.695 | -0.291 |
| 34 | +4 | $7,688.97 | 26.1× | Gemini 4 Neon xHigh | $294.60 | 1.370 | 1.677 | -0.308 |
| 35 | -11 | $356.49 | 21.8× | GPT-6.1 Terra xHigh | $16.35 | 0.895 | 1.238 | -0.343 |
| 36 | -5 | $3,604.17 | 26.1× | Gemini 4 Neon High | $138.09 | 1.292 | 1.639 | -0.347 |
| 37 | +5 | $102.56 | 21.8× | GPT-6 Luna xHigh | $4.70 | 0.380 | 0.734 | -0.354 |
| 38 | -10 | $3,035.61 | 12.3× | Claude Fable 5.2 Medium | $246.80 | 1.303 | 1.671 | -0.367 |
| 39 | +0 | $4,271.66 | 26.1× | Gemini Helium xHigh | $163.67 | 1.236 | 1.650 | -0.414 |
| 40 | -14 | $932.54 | 21.8× | GPT-6.1 Terra Max | $42.78 | 1.073 | 1.494 | -0.421 |
| 41 | +6 | $168.62 | 26.1× | Gemini Helium Low | $6.46 | 0.408 | 0.869 | -0.461 |
| 42 | -9 | $2,470.15 | 12.3× | Claude Fable 5.2 Low | $200.83 | 1.192 | 1.661 | -0.470 |
| 43 | -8 | $1,710.99 | 26.1× | Gemini 4 Neon Medium | $65.56 | 1.083 | 1.564 | -0.480 |
| 44 | -8 | $1,699.12 | 26.1× | Gemini Helium High | $65.10 | 1.062 | 1.563 | -0.501 |
| 45 | +4 | $7,869.06 | 8.7× | Gemini 4 Carbon High | $904.49 | 1.198 | 1.701 | -0.504 |
| 46 | -3 | $180.51 | 21.8× | GPT-6 Luna Max | $8.28 | 0.470 | 0.975 | -0.504 |
| 47 | -1 | $5,582.57 | 8.7× | Gemini 4 Carbon Medium | $641.67 | 1.185 | 1.697 | -0.511 |
| 48 | +3 | $273.45 | 38.4× | Claude Haiku 5.5 Medium | $7.12 | 0.398 | 0.911 | -0.513 |
| 49 | -8 | $660.51 | 26.1× | Gemini Helium Medium | $25.31 | 0.785 | 1.373 | -0.588 |
| 50 | +0 | $5,763.61 | 8.7× | Gemini 4 Carbon Low | $662.48 | 1.073 | 1.697 | -0.624 |
| 51 | -6 | $767.50 | 26.1× | Gemini 4 Neon Low | $29.41 | 0.762 | 1.412 | -0.650 |
| 52 | +1 | $500.97 | 38.4× | Claude Haiku 5.5 High | $13.05 | 0.493 | 1.157 | -0.664 |
| 53 | -1 | $814.24 | 38.4× | Claude Haiku 5.5 xHigh | $21.20 | 0.615 | 1.322 | -0.707 |
| 54 | +0 | $1,440.90 | 38.4× | Claude Haiku 5.5 Max | $37.52 | 0.703 | 1.468 | -0.765 |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) contains full rankings for all three tiers, a comparison sheet and the underlying multipliers. The `Ranking` tab shows `$100` per month. `Ranking 20` and `Ranking 200` show the other plans.

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
